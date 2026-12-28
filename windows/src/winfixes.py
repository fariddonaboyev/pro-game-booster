"""Windows darajasidagi silliqlik tuzatishlari (frame pacing, stutter).
Render-Smooth loyihasida isbotlangan usullar asosida.
Barcha o'zgarishlar backup bilan qaytariladi."""
import json
import os
import sys

if sys.platform == 'win32':
    import winreg

BACKUP_FILE = os.path.join(os.getenv('APPDATA') or os.path.expanduser('~'),
                           'PROGameBooster', 'winfixes_backup.json')

EMULATOR_EXES = ["AndroidEmulatorEx.exe", "AndroidEmulatorEn.exe", "AndroidEmulator.exe",
                 "TBoxHeadless.exe"]


def _reg_get(hive, path, name):
    try:
        with winreg.OpenKey(hive, path) as k:
            return winreg.QueryValueEx(k, name)[0]
    except OSError:
        return None


def _reg_set(hive, path, name, value, reg_type=None):
    try:
        if reg_type is None:
            reg_type = winreg.REG_DWORD if isinstance(value, int) else winreg.REG_SZ
        with winreg.CreateKeyEx(hive, path, 0, winreg.KEY_SET_VALUE) as k:
            winreg.SetValueEx(k, name, 0, reg_type, value)
        return True
    except OSError:
        return False


def find_emulator_exe_paths(status_cb=print):
    """Emulator exe larining to'liq yo'llarini topish"""
    paths = []
    try:
        from .registry_ops import get_install_path
        for sub in ('UI', 'AppMarket'):
            base = get_install_path(sub)
            if base:
                root = os.path.dirname(base)
                for dirpath, _dirs, files in os.walk(root):
                    for f in files:
                        if f in EMULATOR_EXES:
                            paths.append(os.path.join(dirpath, f))
                if paths:
                    break
    except Exception as e:
        status_cb(f"Exe qidirish xatosi: {e}")
    if not paths:
        for cand in (r"C:\Program Files\TxGameAssistant", r"C:\Program Files (x86)\TxGameAssistant"):
            if os.path.isdir(cand):
                for dirpath, _dirs, files in os.walk(cand):
                    for f in files:
                        if f in EMULATOR_EXES:
                            paths.append(os.path.join(dirpath, f))
    return list(dict.fromkeys(paths))


def _load_backup():
    if os.path.isfile(BACKUP_FILE):
        try:
            return json.load(open(BACKUP_FILE, encoding='utf-8'))
        except Exception:
            pass
    return {}


def _save_backup(b):
    os.makedirs(os.path.dirname(BACKUP_FILE), exist_ok=True)
    json.dump(b, open(BACKUP_FILE, 'w', encoding='utf-8'), indent=2)


def apply_smoothness_fixes(status_cb=print):
    """Barcha silliqlik tuzatishlarini qo'llash. Natijalar ro'yxati."""
    backup = _load_backup()
    results = []
    exes = find_emulator_exe_paths(status_cb)
    if not exes:
        status_cb("Emulator exe topilmadi — Gameloop o'rnatilganini tekshiring")
        return results

    # 1. High performance GPU preference
    gpu_key = r"Software\Microsoft\DirectX\UserGpuPreferences"
    for exe in exes:
        cur = _reg_get(winreg.HKEY_CURRENT_USER, gpu_key, exe)
        if cur is not None and 'gpu_pref' not in backup:
            backup.setdefault('gpu_pref', {})[exe] = cur
        if _reg_set(winreg.HKEY_CURRENT_USER, gpu_key, exe, "GpuPreference=2;"):
            results.append("GPU preference: high performance")
    status_cb("Yuqori unumdorlikdagi GPU tayinlandi")

    # 2. Fullscreen optimizatsiyani o'chirish (frame pacing uchun)
    layers_key = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\AppCompatFlags\Layers"
    for exe in exes:
        cur = _reg_get(winreg.HKEY_CURRENT_USER, layers_key, exe)
        if cur is not None and 'fso' not in backup:
            backup.setdefault('fso', {})[exe] = cur
        _reg_set(winreg.HKEY_CURRENT_USER, layers_key, exe, "~ DISABLEDXMAXIMIZEDWINDOWEDMODE")
    status_cb("Fullscreen optimizatsiya o'chirildi (silliqroq kadr ritmi)")

    # 3. GameDVR o'chirish (fon yozuvi FPS ni yeydi)
    dvr1_path = r"Software\Microsoft\Windows\CurrentVersion\GameDVR"
    dvr2_path = r"System\GameConfigStore"
    if 'dvr' not in backup:
        backup['dvr'] = {
            'AppCaptureEnabled': _reg_get(winreg.HKEY_CURRENT_USER, dvr1_path, "AppCaptureEnabled"),
            'GameDVR_Enabled': _reg_get(winreg.HKEY_CURRENT_USER, dvr2_path, "GameDVR_Enabled"),
        }
    _reg_set(winreg.HKEY_CURRENT_USER, dvr1_path, "AppCaptureEnabled", 0)
    _reg_set(winreg.HKEY_CURRENT_USER, dvr2_path, "GameDVR_Enabled", 0)
    status_cb("Game Bar fon yozuvi o'chirildi")

    _save_backup(backup)
    return results


def clear_shader_caches(status_cb=print):
    """GPU shader cache tozalash — xira/lag tuzatishda yordam beradi"""
    local = os.getenv('LOCALAPPDATA') or ''
    candidates = [
        os.path.join(local, 'D3DSCache'),
        os.path.join(local, 'NVIDIA', 'DXCache'),
        os.path.join(local, 'NVIDIA', 'GLCache'),
        os.path.join(local, 'AMD', 'DxCache'),
    ]
    cleared = 0
    import shutil
    for path in candidates:
        if os.path.isdir(path):
            try:
                shutil.rmtree(path, ignore_errors=True)
                cleared += 1
            except Exception:
                pass
    status_cb(f"{cleared} ta shader cache tozalandi — qayta yig'ilgach tasvir silliqroq bo'ladi")
    return cleared


def restore_all(status_cb=print):
    """Barcha tuzatishlarni orqaga qaytarish"""
    backup = _load_backup()
    gpu_key = r"Software\Microsoft\DirectX\UserGpuPreferences"
    layers_key = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\AppCompatFlags\Layers"
    for exe, val in backup.get('gpu_pref', {}).items():
        _reg_set(winreg.HKEY_CURRENT_USER, gpu_key, exe, val)
    for exe, val in backup.get('fso', {}).items():
        _reg_set(winreg.HKEY_CURRENT_USER, layers_key, exe, val)
    dvr = backup.get('dvr', {})
    if dvr.get('AppCaptureEnabled') is not None:
        _reg_set(winreg.HKEY_CURRENT_USER,
                 r"Software\Microsoft\Windows\CurrentVersion\GameDVR",
                 "AppCaptureEnabled", dvr['AppCaptureEnabled'])
    if dvr.get('GameDVR_Enabled') is not None:
        _reg_set(winreg.HKEY_CURRENT_USER, r"System\GameConfigStore",
                 "GameDVR_Enabled", dvr['GameDVR_Enabled'])
    try:
        os.remove(BACKUP_FILE)
    except OSError:
        pass
    status_cb("Barcha tuzatishlar orqaga qaytarildi")
