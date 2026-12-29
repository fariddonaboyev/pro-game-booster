"""Gameloop registry operatsiyalari (faqat Windows da ishlaydi)."""
import os
import sys

if sys.platform == 'win32':
    import winreg

REG_PATH = r'SOFTWARE\Tencent\MobileGamePC'


def get_reg(name):
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_PATH, 0, winreg.KEY_READ) as key:
            value, _ = winreg.QueryValueEx(key, name)
            return value
    except (FileNotFoundError, OSError):
        return None


def set_dword(name, value):
    try:
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, REG_PATH) as key:
            winreg.SetValueEx(key, name, 0, winreg.REG_DWORD, int(value))
        return True
    except OSError:
        return False


def _read_install_paths(subkey=None):
    if sys.platform != 'win32':
        return []
    paths = []
    subkeys = (subkey,) if subkey else ('UI', 'AppMarket', '')
    key_paths = []
    for prefix in (r'SOFTWARE\Tencent\MobileGamePC', r'SOFTWARE\WOW6432Node\Tencent\MobileGamePC'):
        for sub in subkeys:
            key_paths.append(prefix + (('\\' + sub) if sub else ''))

    accesses = [winreg.KEY_READ]
    for flag in (getattr(winreg, 'KEY_WOW64_32KEY', 0), getattr(winreg, 'KEY_WOW64_64KEY', 0)):
        if flag:
            accesses.append(winreg.KEY_READ | flag)

    def add_path(value):
        if not value:
            return
        value = os.path.expandvars(str(value).strip().strip('"'))
        if ',' in value:
            head, tail = value.rsplit(',', 1)
            if tail.strip().lstrip('-').isdigit():
                value = head
        if value.lower().endswith('.exe'):
            value = os.path.dirname(value)
        value = os.path.normpath(value)
        if value not in paths:
            paths.append(value)

    for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
        for key_path in key_paths:
            for access in accesses:
                try:
                    with winreg.OpenKey(hive, key_path, 0, access) as key:
                        for value_name in ('InstallPath', 'InstallDir', 'Path'):
                            try:
                                value, _ = winreg.QueryValueEx(key, value_name)
                                add_path(value)
                            except OSError:
                                pass
                except OSError:
                    continue
    return paths


def get_install_paths():
    """Gameloop o'rnatish papkalari uchun barcha ma'lum registry manbalarini qaytaradi."""
    return _read_install_paths()


def get_install_path(subkey='UI'):
    paths = _read_install_paths(subkey)
    return paths[0] if paths else None


def enable_adb():
    """Gameloop ADB ni yoqish (AdbDisable=0)"""
    return set_dword("AdbDisable", 0)


def set_resolution(width, height):
    """iPad view uchun emulator rezolyutsiyasini o'zgartirish"""
    ok1 = set_dword("VMResWidth", width)
    ok2 = set_dword("VMResHeight", height)
    return ok1 and ok2


def smart_settings(cpu_cores=None, ram_mb=None):
    """Gameloop smart settings — CPU/RAM ajratish va render sifatini optimizatsiya."""
    import psutil
    pubg_packages = [
        "com.tencent.ig", "com.vng.pubgmobile", "com.rekoo.pubgm",
        "com.pubg.krmobile", "com.pubg.imobile"
    ]
    if ram_mb is None:
        ram_mb = round((75 * psutil.virtual_memory().total / (1024 ** 3)) / 100) * 1024
        ram_mb = min(ram_mb, 8 * 1024)
    if cpu_cores is None:
        cpu_cores = round((75 * psutil.cpu_count(logical=False)) / 100)
        cpu_cores = max(min(cpu_cores, 8), 1)

    set_dword("VMMemorySizeInMB", ram_mb)
    set_dword("VMCPUCount", cpu_cores)

    for pkg in pubg_packages:
        for suffix, val in (("_ContentScale", 1), ("_FPSLevel", 0), ("_RenderQuality", 2)):
            key = f"{pkg}{suffix}"
            if get_reg(key) is not None:
                set_dword(key, val)
    return ram_mb, cpu_cores
