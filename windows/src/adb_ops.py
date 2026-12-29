"""Gameloop emulatoriga ADB orqali ulanish va fayl operatsiyalari."""
import os
import subprocess
import sys
import time

PUBG_PACKAGES = {
    "com.tencent.ig": "PUBG Mobile Global",
    "com.vng.pubgmobile": "PUBG Mobile VN",
    "com.rekoo.pubgm": "PUBG Mobile TW",
    "com.pubg.krmobile": "PUBG Mobile KR",
    "com.pubg.imobile": "Battlegrounds Mobile India",
}

GAMELOOP_PROCESSES = [b"AndroidEmulatorEx.exe", b"AndroidEmulatorEn.exe", b"AndroidEmulator.exe"]

SAV_REMOTE = "/sdcard/Android/data/{pkg}/files/UE4Game/ShadowTrackerExtra/ShadowTrackerExtra/Saved/SaveGames/Active.sav"
INI_REMOTE = "/sdcard/Android/data/{pkg}/files/UE4Game/ShadowTrackerExtra/ShadowTrackerExtra/Saved/Config/Android/UserCustom.ini"


GAMELOOP_PROCESS_NAMES = {
    "androidemulatorex.exe", "androidemulatoren.exe", "androidemulator.exe",
    "aow_exe.exe", "appmarket.exe", "gameloop.exe", "tgb.exe",
    "txgameassistant.exe",
}

SCAN_SKIP_DIRS = {"vms", "vm", "cache", "caches", "temp", "tmp", "logs", "log"}


def _unique(paths):
    result = []
    seen = set()
    for path in paths:
        if not path:
            continue
        path = os.path.normpath(os.path.expandvars(os.path.expanduser(path.strip('"'))))
        key = path.lower()
        if key not in seen:
            seen.add(key)
            result.append(path)
    return result


def _direct_candidates(base):
    base = os.path.normpath(base)
    parent = os.path.dirname(base)
    candidates = []
    for root in _unique((base, parent)):
        candidates.append(os.path.join(root, 'adb.exe'))
        for sub in ('ui', 'UI', 'adb', 'ADB', 'AppMarket', 'appmarket', 'platform-tools'):
            candidates.append(os.path.join(root, sub, 'adb.exe'))
    return candidates


def _scan_roots_for(base):
    roots = [base]
    parent = os.path.dirname(base)
    parent_lower = parent.lower()
    if any(part in parent_lower for part in ('txgameassistant', 'gameloop', 'tencent')):
        roots.append(parent)
    return _unique(roots)


def _scan_tree_for_adb(root, max_depth=4):
    if not root or not os.path.isdir(root):
        return None
    try:
        for dirpath, dirnames, filenames in os.walk(root):
            rel = os.path.relpath(dirpath, root)
            depth = 0 if rel == '.' else len(rel.split(os.sep))
            if depth >= max_depth:
                dirnames[:] = []
            else:
                dirnames[:] = [d for d in dirnames if d.lower() not in SCAN_SKIP_DIRS]
            for filename in filenames:
                if filename.lower() == 'adb.exe':
                    return os.path.join(dirpath, filename)
    except (OSError, PermissionError):
        return None
    return None


def _running_gameloop_dirs():
    dirs = []
    try:
        import psutil
        for proc in psutil.process_iter(('name', 'exe')):
            try:
                name = (proc.info.get('name') or '').lower()
                exe = proc.info.get('exe') or ''
                if exe and (name in GAMELOOP_PROCESS_NAMES or 'gameloop' in name):
                    dirs.append(os.path.dirname(exe))
            except (psutil.Error, OSError):
                continue
    except Exception:
        pass
    return _unique(dirs)


def _registry_install_dirs():
    try:
        from .registry_ops import get_install_paths
        return _unique(get_install_paths())
    except Exception:
        return []


def _standard_install_roots():
    roots = []
    for env_name in ('ProgramFiles', 'ProgramFiles(x86)', 'ProgramW6432', 'LOCALAPPDATA'):
        base = os.environ.get(env_name)
        if base:
            roots.append(os.path.join(base, 'TxGameAssistant'))
            roots.append(os.path.join(base, 'Tencent', 'GameLoop'))
    roots += [
        r"C:\Program Files\TxGameAssistant",
        r"C:\Program Files (x86)\TxGameAssistant",
        r"C:\TxGameAssistant",
    ]
    return _unique(roots)


def find_adb():
    """adb.exe ni PATH, ishlayotgan Gameloop jarayoni, registry va odatiy papkalardan topish."""
    import shutil
    path = shutil.which('adb')
    if path:
        return path

    candidates = []
    if getattr(sys, 'frozen', False):
        app_dir = os.path.dirname(sys.executable)
        candidates += [os.path.join(app_dir, 'adb.exe'), os.path.join(app_dir, 'platform-tools', 'adb.exe')]

    install_dirs = _running_gameloop_dirs() + _registry_install_dirs() + _standard_install_roots()
    for base in install_dirs:
        candidates += _direct_candidates(base)

    for candidate in _unique(candidates):
        if os.path.isfile(candidate):
            return candidate

    scanned = set()
    for base in install_dirs:
        for root in _scan_roots_for(base):
            key = root.lower()
            if key in scanned or not os.path.isdir(root):
                continue
            scanned.add(key)
            found = _scan_tree_for_adb(root)
            if found:
                return found
    return None


class GameloopAdb:
    def __init__(self):
        self.adb_path = find_adb()
        self.serial = "emulator-5554"
        self.package = None

    def _run(self, args, timeout=15):
        cmd = [self.adb_path] + args
        return subprocess.run(cmd, capture_output=True, timeout=timeout)

    def _devices(self):
        out = self._run(['devices'])
        devices = []
        for line in out.stdout.decode('utf-8', errors='replace').splitlines()[1:]:
            parts = line.split()
            if len(parts) >= 2 and parts[1] == 'device':
                devices.append(parts[0])
        return devices

    def connect(self):
        """Gameloop ga ulanish. True/False qaytaradi."""
        if not self.adb_path:
            self.adb_path = find_adb()
        if not self.adb_path:
            return False, "adb.exe topilmadi. Gameloop o'rnatilganini tekshiring."
        try:
            self._run(['connect', '127.0.0.1:5555'])
            time.sleep(0.5)
            devices = self._devices()
            preferred = None
            for serial in devices:
                if serial == self.serial:
                    preferred = serial
                    break
            if preferred is None:
                for serial in devices:
                    if serial.startswith('emulator-'):
                        preferred = serial
                        break
            if preferred is None:
                for serial in devices:
                    if serial.startswith(('127.0.0.1:', 'localhost:')):
                        preferred = serial
                        break
            if preferred is None:
                return False, ("Gameloop ishlamayapti yoki ADB yoqilmagan. "
                               "Gameloop ni to'liq ochib, qayta urinib ko'ring.")
            self.serial = preferred
            self._run(['-s', self.serial, 'shell', 'getprop', 'dev.bootcomplete'], timeout=10)
            return True, "Ulandi"
        except Exception as e:
            return False, f"Ulanish xatosi: {e}"

    def shell(self, cmd, timeout=15):
        out = self._run(['-s', self.serial, 'shell', cmd], timeout=timeout)
        return out.stdout.decode('utf-8', errors='replace').strip()

    def find_pubg(self):
        """O'rnatilgan PUBG versiyalarini aniqlash"""
        found = []
        for pkg, name in PUBG_PACKAGES.items():
            if self.shell(f"pm list packages {pkg}"):
                found.append(pkg)
        return found

    def pull(self, remote, local):
        os.makedirs(os.path.dirname(local), exist_ok=True)
        out = self._run(['-s', self.serial, 'pull', remote, local], timeout=60)
        return out.returncode == 0 and os.path.isfile(local)

    def push(self, local, remote):
        out = self._run(['-s', self.serial, 'push', local, remote], timeout=60)
        return out.returncode == 0

    def force_stop(self, pkg):
        self.shell(f"am force-stop {pkg}")

    def start_game(self, pkg):
        self.shell(f"am start -n {pkg}/com.epicgames.ue4.SplashActivity")

    def pull_sav(self, pkg, local):
        return self.pull(SAV_REMOTE.format(pkg=pkg), local)

    def push_sav(self, pkg, local):
        return self.push(local, SAV_REMOTE.format(pkg=pkg))

    def pull_ini(self, pkg, local):
        return self.pull(INI_REMOTE.format(pkg=pkg), local)

    def push_ini(self, pkg, local):
        return self.push(local, INI_REMOTE.format(pkg=pkg))
