"""iPad view: rezolyutsiya + keymap almashtirish (backup/restore bilan)."""
import os
import shutil
import urllib.request

from . import registry_ops

KEYMAP_URL = "https://raw.githubusercontent.com/code-fanatic/Gameloop-iPad-view-Keymapping/main/TVM_100.xml"

RESOLUTIONS = {
    "1280x960 (4:3, yengil)": (1280, 960),
    "1600x1200 (4:3, tavsiya)": (1600, 1200),
    "1920x1440 (4:3, 2K)": (1920, 1440),
}


def keymap_paths():
    appdata = os.getenv('APPDATA') or os.path.expanduser(r"~\AppData\Roaming")
    folder = os.path.join(appdata, 'AndroidTbox')
    original = os.path.join(folder, 'TVM_100.xml')
    backup = os.path.join(folder, 'TVM_100.xml.probackup')
    return folder, original, backup


def state_file_path():
    folder, _, _ = keymap_paths()
    return os.path.join(folder, 'pro_game_booster_ipad.txt')


def apply_ipad_view(resolution_label, status_cb=print):
    """iPad view yoqish: rezolyutsiya + keymap. True/False."""
    width, height = RESOLUTIONS[resolution_label]
    folder, original, backup = keymap_paths()
    os.makedirs(folder, exist_ok=True)

    # Joriy rezolyutsiyani saqlash (restore uchun)
    cur_w = registry_ops.get_reg("VMResWidth")
    cur_h = registry_ops.get_reg("VMResHeight")
    if cur_w and cur_h:
        with open(state_file_path(), 'w') as f:
            f.write(f"{cur_w}x{cur_h}")

    # Keymap backup
    if os.path.isfile(original) and not os.path.isfile(backup):
        shutil.copy2(original, backup)
        status_cb("Keymap backup yaratildi")

    # Keymap ni yangilash (internetdan eng so'nggi versiya)
    try:
        status_cb("Keymap yuklanmoqda...")
        urllib.request.urlretrieve(KEYMAP_URL, original)
        status_cb("Keymap yangilandi")
    except Exception as e:
        # Internet bo'lmasa — lokal nusxa borligini tekshirish
        if os.path.isfile(original):
            status_cb(f"Yuklab bo'lmadi ({e}), mavjud keymap ishlatiladi")
        else:
            status_cb(f"Keymap yuklab bo'lmadi: {e}")
            return False

    # Rezolyutsiyani o'rnatish
    if not registry_ops.set_resolution(width, height):
        status_cb("Registry yozilmadi — dasturni administrator sifatida ishga tushiring")
        return False

    status_cb(f"iPad view yoqildi: {width}x{height}. Gameloop ni qayta oching.")
    return True


def remove_ipad_view(status_cb=print):
    """iPad view ni o'chirish: rezolyutsiya va keymap ni qaytarish."""
    folder, original, backup = keymap_paths()

    # Keymap restore
    if os.path.isfile(backup):
        shutil.copy2(backup, original)
        status_cb("Keymap qaytarildi")

    # Rezolyutsiya restore
    state_file = state_file_path()
    if os.path.isfile(state_file):
        with open(state_file) as f:
            dims = f.read().strip().split('x')
        if len(dims) == 2:
            registry_ops.set_resolution(int(dims[0]), int(dims[1]))
            status_cb(f"Rezolyutsiya qaytarildi: {dims[0]}x{dims[1]}")
        os.remove(state_file)
    status_cb("iPad view o'chirildi. Gameloop ni qayta oching.")
    return True


def is_applied():
    return os.path.isfile(state_file_path())
