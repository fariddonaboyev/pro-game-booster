"""Gameloop emulatoriga ADB orqali ulanish va fayl operatsiyalari."""
import os
import subprocess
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


def find_adb():
    """adb.exe ni topish: PATH, Gameloop o'rnatish papkasi."""
    import shutil
    if shutil.which('adb'):
        return shutil.which('adb')
    candidates = []
    try:
        from .registry_ops import get_install_path
        for sub in ('UI', 'AppMarket'):
            base = get_install_path(sub)
            if base:
                candidates.append(os.path.join(os.path.dirname(base), 'adb.exe'))
                candidates.append(os.path.join(base, 'adb.exe'))
    except Exception:
        pass
    candidates += [
        r"C:\Program Files\TxGameAssistant\ui\adb.exe",
        r"C:\Program Files (x86)\TxGameAssistant\ui\adb.exe",
    ]
    for c in candidates:
        if os.path.isfile(c):
            return c
    return None


class GameloopAdb:
    def __init__(self):
        self.adb_path = find_adb()
        self.serial = "emulator-5554"
        self.package = None

    def _run(self, args, timeout=15):
        cmd = [self.adb_path] + args
        return subprocess.run(cmd, capture_output=True, timeout=timeout)

    def connect(self):
        """Gameloop ga ulanish. True/False qaytaradi."""
        if not self.adb_path:
            return False, "adb.exe topilmadi. Gameloop o'rnatilganini tekshiring."
        try:
            self._run(['connect', self.serial])
            time.sleep(0.5)
            out = self._run(['-s', self.serial, 'shell', 'getprop', 'dev.bootcomplete'], timeout=10)
            if out.returncode != 0 or b'1' not in out.stdout:
                # bootcomplete bo'sh bo'lishi mumkin — device borligini tekshiramiz
                devs = self._run(['devices'])
                if self.serial.encode() not in devs.stdout:
                    return False, "Gameloop ishlamayapti yoki emulator topilmadi. Gameloop ni oching."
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
