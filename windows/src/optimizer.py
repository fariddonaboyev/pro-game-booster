"""PC va Gameloop optimizatsiya: temp tozalash, priority, power plan, process boshqaruvi."""
import os
import shutil
import subprocess
import tempfile

GAMELOOP_PROCS = ["AndroidEmulatorEx.exe", "AndroidEmulatorEn.exe", "AndroidEmulator.exe",
                  "TBoxHeadless.exe", "AppMarket.exe", "QMEmulatorService.exe"]


def temp_cleaner(status_cb=print):
    """Vaqtinchalik fayllarni tozalash"""
    cleaned = 0

    def clear_dir(directory):
        nonlocal cleaned
        try:
            for root, dirs, files in os.walk(directory):
                for name in files:
                    try:
                        os.remove(os.path.join(root, name))
                        cleaned += 1
                    except Exception:
                        pass
        except Exception:
            pass

    tmp = tempfile.gettempdir()
    meipass = getattr(os.sys, '_MEIPASS', None)
    try:
        for item in os.listdir(tmp):
            path = os.path.join(tmp, item)
            if meipass and os.path.abspath(path) == os.path.abspath(meipass):
                continue
            try:
                if os.path.isdir(path):
                    shutil.rmtree(path, ignore_errors=True)
                    cleaned += 1
                else:
                    os.remove(path)
                    cleaned += 1
            except Exception:
                pass
    except Exception:
        pass

    clear_dir(r"C:\Windows\Temp")

    # Gameloop shader cache
    try:
        from .registry_ops import get_install_path
        ui_path = get_install_path('UI')
        if ui_path:
            clear_dir(os.path.join(ui_path, 'ShaderCache'))
    except Exception:
        pass

    status_cb(f"{cleaned} ta temp element tozalandi")
    return cleaned


def kill_gameloop(status_cb=print):
    """Gameloop jarayonlarini to'xtatish"""
    killed = 0
    for proc in GAMELOOP_PROCS:
        try:
            r = subprocess.run(["taskkill", "/F", "/IM", proc], capture_output=True)
            if r.returncode == 0:
                killed += 1
        except Exception:
            pass
    status_cb(f"Gameloop jarayonlari to'xtatildi" if killed else "Gameloop jarayonlari topilmadi")
    return killed > 0


def is_gameloop_running():
    try:
        out = subprocess.check_output(["tasklist"], stderr=subprocess.DEVNULL)
        return any(p.encode() in out for p in GAMELOOP_PROCS[:3])
    except Exception:
        return False


def boost_for_game(status_cb=print):
    """O'yin oldidan tizimni tayyorlash: power plan + keraksiz jarayonlar"""
    results = []

    # High performance power plan
    try:
        subprocess.run(["powercfg", "/setactive", "8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c"],
                       capture_output=True)
        results.append("Power plan: High performance")
    except Exception:
        pass

    # Gameloop jarayonlariga yuqori priority
    try:
        import psutil
        count = 0
        for proc in psutil.process_iter(['name']):
            try:
                if proc.info['name'] in GAMELOOP_PROCS[:3]:
                    proc.nice(psutil.HIGH_PRIORITY_CLASS)
                    count += 1
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        if count:
            results.append(f"{count} ta emulator jarayoniga yuqori priority")
    except ImportError:
        pass

    for r in results:
        status_cb(r)
    return results


def change_dns(provider="cloudflare", status_cb=print):
    """DNS ni o'zgartirish (administrator huquqi kerak)"""
    servers = {
        "cloudflare": ("1.1.1.1", "1.0.0.1"),
        "google": ("8.8.8.8", "8.8.4.4"),
    }
    primary, secondary = servers.get(provider, servers["cloudflare"])
    try:
        # Faol interfeysni topish
        out = subprocess.check_output(
            ["netsh", "interface", "show", "interface"], stderr=subprocess.DEVNULL
        ).decode('utf-8', errors='replace')
        iface = None
        for line in out.splitlines():
            if 'Connected' in line and 'Loopback' not in line:
                iface = line.split()[-1] if len(line.split()) == 4 else line[40:].strip()
                # netsh chiqishi mahalliy tilga bog'liq — umumiy usul:
                parts = line.split()
                if len(parts) >= 4:
                    iface = ' '.join(parts[3:])
                break
        if not iface:
            status_cb("Faol tarmoq interfeysi topilmadi")
            return False
        subprocess.run(["netsh", "interface", "ip", "set", "dns", iface, "static", primary],
                       capture_output=True)
        subprocess.run(["netsh", "interface", "ip", "add", "dns", iface, secondary, "index=2"],
                       capture_output=True)
        status_cb(f"DNS o'zgartirildi: {primary} ({iface})")
        return True
    except Exception as e:
        status_cb(f"DNS xatosi: {e} — administrator huquqi kerak")
        return False
