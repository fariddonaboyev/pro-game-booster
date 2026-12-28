"""Gameloop registry operatsiyalari (faqat Windows da ishlaydi)."""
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


def get_install_path(subkey='UI'):
    try:
        with winreg.OpenKey(
                winreg.HKEY_LOCAL_MACHINE,
                rf'SOFTWARE\WOW6432Node\Tencent\MobileGamePC\{subkey}') as key:
            value, _ = winreg.QueryValueEx(key, 'InstallPath')
            return value
    except OSError:
        return None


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
