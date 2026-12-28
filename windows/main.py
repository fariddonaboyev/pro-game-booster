"""PRO Game Booster — Windows (Gameloop) versiyasi.
Python 3.12 + CustomTkinter"""
import os
import sys
import threading

import customtkinter as ctk

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src import sav, cvars, ipad, optimizer, pingmon
from src.adb_ops import GameloopAdb, PUBG_PACKAGES
from src import registry_ops
from src import winfixes

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

WORK_DIR = os.path.join(os.getenv('APPDATA') or os.path.expanduser('~'), 'PROGameBooster')
os.makedirs(WORK_DIR, exist_ok=True)
SAV_LOCAL = os.path.join(WORK_DIR, 'Active.sav')
INI_LOCAL = os.path.join(WORK_DIR, 'UserCustom.ini')

MAXFPS_NOTE = "120 dan yuqori qiymatlar anti-cheat xavfi tug'diradi!"


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("PRO Game Booster — Gameloop")
        self.geometry("860x640")
        self.adb = GameloopAdb()
        self.connected = False

        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(fill="both", expand=True, padx=10, pady=10)

        self.tab_conn = self.tabview.add("Ulanish")
        self.tab_gfx = self.tabview.add("GFX")
        self.tab_ipad = self.tabview.add("iPad View")
        self.tab_tweaks = self.tabview.add("Tweaks")
        self.tab_opt = self.tabview.add("Optimizer")
        self.tab_ping = self.tabview.add("Ping")

        self.build_connection_tab()
        self.build_gfx_tab()
        self.build_ipad_tab()
        self.build_tweaks_tab()
        self.build_optimizer_tab()
        self.build_ping_tab()

    # ---------- umumiy ----------
    def run_bg(self, fn):
        threading.Thread(target=fn, daemon=True).start()

    def log(self, widget, text):
        widget.configure(state="normal")
        widget.insert("end", text + "\n")
        widget.see("end")
        widget.configure(state="disabled")

    # ---------- Ulanish ----------
    def build_connection_tab(self):
        f = self.tab_conn
        ctk.CTkLabel(f, text="Gameloop ulanishi", font=("Arial", 20, "bold")).pack(pady=12)
        ctk.CTkLabel(
            f,
            text="1. Gameloop ni oching va to'liq yuklanishini kuting\n"
                 "2. Quyidagi tugmani bosing — dastur ADB orqali emulatorga ulanadi",
            justify="left").pack(pady=6)
        self.conn_btn = ctk.CTkButton(f, text="Gameloop ga ulanish", command=self.on_connect)
        self.conn_btn.pack(pady=8)
        self.conn_status = ctk.CTkLabel(f, text="Ulanmagan", text_color="gray")
        self.conn_status.pack(pady=4)

        self.pkg_var = ctk.StringVar(value="")
        self.pkg_menu = ctk.CTkOptionMenu(f, variable=self.pkg_var, values=[], width=280)
        self.pkg_label = ctk.CTkLabel(f, text="PUBG versiyasi:")
        self.adb_note = ctk.CTkLabel(
            f, text="Eslatma: GFX/Tweaks funksiyalari emulator ishlayotgan payt ishlaydi.\n"
                    "iPad View esa Gameloop YOPIQ payt qo'llanadi.",
            text_color="#888", justify="left")
        self.adb_note.pack(pady=16, side="bottom")

    def on_connect(self):
        self.conn_btn.configure(state="disabled", text="Ulanmoqda...")

        def work():
            registry_ops.enable_adb()
            ok, msg = self.adb.connect()
            if ok:
                found = self.adb.find_pubg()
                self.connected = True
                names = [PUBG_PACKAGES[p] for p in found]
                self.after(0, lambda: self._on_connected(names, found))
            else:
                self.after(0, lambda: self._on_connect_fail(msg))

        self.run_bg(work)

    def _on_connected(self, names, pkgs):
        self.conn_btn.configure(state="normal", text="Gameloop ga ulanish")
        if not pkgs:
            self.conn_status.configure(text="Ulandi, lekin PUBG topilmadi", text_color="orange")
            return
        self.conn_status.configure(text=f"Ulandi — {len(pkgs)} ta PUBG versiyasi topildi",
                                   text_color="#4CAF50")
        self.pkg_var.set(names[0])
        self.pkg_menu.configure(values=names)
        self.pkg_label.pack(pady=(14, 0))
        self.pkg_menu.pack(pady=4)

    def _on_connect_fail(self, msg):
        self.conn_btn.configure(state="normal", text="Gameloop ga ulanish")
        self.conn_status.configure(text=msg, text_color="#F44336")

    def selected_pkg(self):
        name = self.pkg_var.get()
        for pkg, n in PUBG_PACKAGES.items():
            if n == name:
                return pkg
        return None

    # ---------- GFX ----------
    def build_gfx_tab(self):
        f = self.tab_gfx
        ctk.CTkLabel(f, text="Grafika va FPS (Active.sav)", font=("Arial", 20, "bold")).pack(pady=10)

        row = ctk.CTkFrame(f)
        row.pack(pady=6, fill="x", padx=20)
        ctk.CTkLabel(row, text="Grafika:").grid(row=0, column=0, padx=8, pady=8, sticky="w")
        self.gfx_var = ctk.StringVar(value="Smooth")
        ctk.CTkOptionMenu(row, variable=self.gfx_var,
                          values=list(sav.GRAPHICS_MAP.keys())).grid(row=0, column=1, padx=8)

        ctk.CTkLabel(row, text="FPS:").grid(row=1, column=0, padx=8, pady=8, sticky="w")
        self.fps_var = ctk.StringVar(value="Ultra Extreme (120)")
        ctk.CTkOptionMenu(row, variable=self.fps_var,
                          values=list(sav.FPS_MAP.keys())).grid(row=1, column=1, padx=8)

        ctk.CTkLabel(row, text="Stil:").grid(row=2, column=0, padx=8, pady=8, sticky="w")
        self.style_var = ctk.StringVar(value="Classic")
        ctk.CTkOptionMenu(row, variable=self.style_var,
                          values=list(sav.STYLE_MAP.keys())).grid(row=2, column=1, padx=8)

        ctk.CTkButton(f, text="Qo'llash (GFX yozish)", command=self.apply_gfx).pack(pady=10)
        self.gfx_log = ctk.CTkTextbox(f, height=180, state="disabled")
        self.gfx_log.pack(fill="x", padx=20, pady=6)

        ctk.CTkLabel(f, text="Ultra HD + yuqori FPS kombinatsiyasini o'yin cheklashi mumkin —\n"
                             "120 FPS odatda Smooth/Balanced da to'liq ishlaydi.",
                     text_color="#888").pack(pady=4)

    def apply_gfx(self):
        if not self.connected:
            self.log(self.gfx_log, "Avval Gameloop ga ulaning!")
            return
        pkg = self.selected_pkg()
        if not pkg:
            self.log(self.gfx_log, "PUBG versiyasini tanlang")
            return

        def work():
            try:
                self.log(self.gfx_log, "Active.sav yuklanmoqda...")
                if not self.adb.pull_sav(pkg, SAV_LOCAL):
                    self.log(self.gfx_log, "Active.sav topilmadi — avval PUBG ni bir marta oching")
                    return
                content = open(SAV_LOCAL, 'rb').read()
                backup = SAV_LOCAL + '.probackup'
                if not os.path.isfile(backup):
                    open(backup, 'wb').write(content)
                    self.log(self.gfx_log, "Backup yaratildi")

                content = sav.set_graphics(content, self.gfx_var.get())
                content = sav.set_fps(content, self.fps_var.get())
                content = sav.set_style(content, self.style_var.get())
                open(SAV_LOCAL, 'wb').write(content)

                self.adb.force_stop(pkg)
                if self.adb.push_sav(pkg, SAV_LOCAL):
                    self.log(self.gfx_log,
                             f"Yozildi: {self.gfx_var.get()} + {self.fps_var.get()} + {self.style_var.get()}")
                    self.adb.start_game(pkg)
                    self.log(self.gfx_log, "PUBG qayta ishga tushirildi")
                else:
                    self.log(self.gfx_log, "Push xatosi — qayta urinib ko'ring")
            except Exception as e:
                self.log(self.gfx_log, f"Xatolik: {e}")

        self.run_bg(work)

    # ---------- iPad view ----------
    def build_ipad_tab(self):
        f = self.tab_ipad
        ctk.CTkLabel(f, text="iPad View", font=("Arial", 20, "bold")).pack(pady=10)

        warn = ctk.CTkLabel(
            f, text="Gameloop ni TO'LIQ YOPING, keyin qo'llang.\n"
                    "Rezolyutsiya usuli o'yin fayllariga tegmaydi (ban xavfi minimal).\n"
                    "Tasvir xira bo'lsa: yuqoriroq rezolyutsiya tanlang (1920x1440)\n"
                    "va Optimizer bo'limidan 'Silliqlik tuzatish' ni bosing.",
            text_color="#FF9800", justify="left")
        warn.pack(pady=4)

        self.ipad_res_var = ctk.StringVar(value="1600x1200 (4:3, tavsiya)")
        ctk.CTkOptionMenu(f, variable=self.ipad_res_var,
                          values=list(ipad.RESOLUTIONS.keys()), width=280).pack(pady=8)

        row = ctk.CTkFrame(f, fg_color="transparent")
        row.pack(pady=6)
        ctk.CTkButton(row, text="iPad View YOQISH",
                      command=lambda: self.run_bg(self._ipad_on)).grid(row=0, column=0, padx=8)
        ctk.CTkButton(row, text="O'CHIRISH (qaytarish)", fg_color="#B71C1C",
                      command=lambda: self.run_bg(self._ipad_off)).grid(row=0, column=1, padx=8)

        self.ipad_log = ctk.CTkTextbox(f, height=180, state="disabled")
        self.ipad_log.pack(fill="x", padx=20, pady=8)

    def _ipad_on(self):
        ipad.apply_ipad_view(self.ipad_res_var.get(),
                             status_cb=lambda t: self.after(0, lambda: self.log(self.ipad_log, t)))

    def _ipad_off(self):
        ipad.remove_ipad_view(status_cb=lambda t: self.after(0, lambda: self.log(self.ipad_log, t)))

    # ---------- Tweaks ----------
    def build_tweaks_tab(self):
        f = self.tab_tweaks
        ctk.CTkLabel(f, text="Qo'shimcha sozlamalar (UserCustom.ini)", font=("Arial", 20, "bold")).pack(pady=10)
        ctk.CTkLabel(f, text="O'yin fayllariga yoziladi — ban xavfi bor. Xavf o'z zimmingizda!",
                     text_color="#F44336").pack()

        grid = ctk.CTkFrame(f)
        grid.pack(pady=8, padx=20, fill="x")
        self.tweak_shadow = ctk.BooleanVar(value=True)
        self.tweak_bloom = ctk.BooleanVar(value=True)
        self.tweak_aa = ctk.BooleanVar(value=False)
        self.tweak_grass = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(grid, text="Soyalarni o'chirish (ko'proq FPS + aniq ko'rinish)",
                        variable=self.tweak_shadow).grid(row=0, column=0, sticky="w", padx=10, pady=4)
        ctk.CTkCheckBox(grid, text="Bloom / Motion blur o'chirish",
                        variable=self.tweak_bloom).grid(row=1, column=0, sticky="w", padx=10, pady=4)
        ctk.CTkCheckBox(grid, text="Anti-aliasing o'chirish",
                        variable=self.tweak_aa).grid(row=2, column=0, sticky="w", padx=10, pady=4)
        ctk.CTkCheckBox(grid, text="O't (grass) sifatini minimal qilish",
                        variable=self.tweak_grass).grid(row=3, column=0, sticky="w", padx=10, pady=4)

        vd = ctk.CTkFrame(f, fg_color="transparent")
        vd.pack(pady=4)
        ctk.CTkLabel(vd, text="Ko'rish masofasi:").pack(side="left", padx=6)
        self.vd_var = ctk.DoubleVar(value=1.0)
        self.vd_label = ctk.CTkLabel(vd, text="1.0x")
        self.vd_label.pack(side="right", padx=6)
        ctk.CTkSlider(f, from_=0.5, to=3.0, variable=self.vd_var,
                      command=lambda v: self.vd_label.configure(text=f"{v:.1f}x"),
                      width=400).pack(pady=2)

        ctk.CTkButton(f, text="Tweaklarni qo'llash", command=self.apply_tweaks).pack(pady=8)
        self.tweak_log = ctk.CTkTextbox(f, height=140, state="disabled")
        self.tweak_log.pack(fill="x", padx=20, pady=6)

    def apply_tweaks(self):
        if not self.connected:
            self.log(self.tweak_log, "Avval Gameloop ga ulaning!")
            return
        pkg = self.selected_pkg()
        if not pkg:
            self.log(self.tweak_log, "PUBG versiyasini tanlang")
            return

        def work():
            try:
                self.log(self.tweak_log, "UserCustom.ini yuklanmoqda...")
                if not self.adb.pull_ini(pkg, INI_LOCAL):
                    self.log(self.tweak_log, "INI topilmadi — avval PUBG ni bir marta oching")
                    return
                ini = open(INI_LOCAL, encoding='utf-8', errors='replace').read()
                backup = INI_LOCAL + '.probackup'
                if not os.path.isfile(backup):
                    open(backup, 'w', encoding='utf-8').write(ini)
                    self.log(self.tweak_log, "Backup yaratildi")

                want = {"r.ViewDistanceScale": f"{self.vd_var.get():.1f}"}
                if self.tweak_shadow.get():
                    want.update({
                        "r.ShadowQuality": "0", "r.Shadow.DistanceScale": "0",
                        "r.UserShadowSwitch": "0", "r.Mobile.DynamicObjectShadow": "0",
                        "r.Shadow.MaxCSMResolution": "0", "r.Shadow.CSM.MaxMobileCascades": "0",
                    })
                if self.tweak_bloom.get():
                    want.update({"r.BloomQuality": "0", "r.MobileMSAA": "0",
                                 "r.MotionBlurQuality": "0"})
                if self.tweak_aa.get():
                    want["r.MobileMSAA"] = "0"
                    want["r.PostProcessAAQuality"] = "0"
                if self.tweak_grass.get():
                    want.update({"grass.MinFramesToKeepGrass": "0", "grass.DensityScale": "0",
                                 "r.DetailMode": "0", "foliage.DensityScale": "0"})

                new_ini = cvars.apply_cvars(ini, want)
                open(INI_LOCAL, 'w', encoding='utf-8').write(new_ini)
                self.adb.force_stop(pkg)
                if self.adb.push_ini(pkg, INI_LOCAL):
                    self.log(self.tweak_log, f"{len(want)} ta sozlama yozildi. PUBG qayta ochilmoqda.")
                    self.adb.start_game(pkg)
                else:
                    self.log(self.tweak_log, "Push xatosi")
            except Exception as e:
                self.log(self.tweak_log, f"Xatolik: {e}")

        self.run_bg(work)

    # ---------- Optimizer ----------
    def build_optimizer_tab(self):
        f = self.tab_opt
        ctk.CTkLabel(f, text="PC Optimizer", font=("Arial", 20, "bold")).pack(pady=10)

        grid = ctk.CTkFrame(f, fg_color="transparent")
        grid.pack(pady=8)
        ctk.CTkButton(grid, text="Temp tozalash",
                      command=lambda: self.run_bg(
                          lambda: optimizer.temp_cleaner(
                              lambda t: self.after(0, lambda: self.log(self.opt_log, t))))
                      ).grid(row=0, column=0, padx=6, pady=6)
        ctk.CTkButton(grid, text="Boost (power + priority)",
                      command=lambda: self.run_bg(
                          lambda: optimizer.boost_for_game(
                              lambda t: self.after(0, lambda: self.log(self.opt_log, t))))
                      ).grid(row=0, column=1, padx=6, pady=6)
        ctk.CTkButton(grid, text="Smart settings (CPU/RAM)",
                      command=self.smart_settings).grid(row=1, column=0, padx=6, pady=6)
        ctk.CTkButton(grid, text="DNS: Cloudflare",
                      command=lambda: self.run_bg(
                          lambda: optimizer.change_dns(
                              "cloudflare", lambda t: self.after(0, lambda: self.log(self.opt_log, t))))
                      ).grid(row=1, column=1, padx=6, pady=6)
        ctk.CTkButton(grid, text="Gameloop ni yopish", fg_color="#B71C1C",
                      command=lambda: self.run_bg(
                          lambda: optimizer.kill_gameloop(
                              lambda t: self.after(0, lambda: self.log(self.opt_log, t))))
                      ).grid(row=2, column=0, padx=6, pady=6)
        ctk.CTkButton(grid, text="Silliqlik tuzatish (xira/lag)",
                      command=lambda: self.run_bg(
                          lambda: winfixes.apply_smoothness_fixes(
                              lambda t: self.after(0, lambda: self.log(self.opt_log, t))))
                      ).grid(row=2, column=1, padx=6, pady=6)
        ctk.CTkButton(grid, text="Shader cache tozalash",
                      command=lambda: self.run_bg(
                          lambda: winfixes.clear_shader_caches(
                              lambda t: self.after(0, lambda: self.log(self.opt_log, t))))
                      ).grid(row=3, column=0, padx=6, pady=6)
        ctk.CTkButton(grid, text="Tuzatishlarni qaytarish",
                      command=lambda: self.run_bg(
                          lambda: winfixes.restore_all(
                              lambda t: self.after(0, lambda: self.log(self.opt_log, t))))
                      ).grid(row=3, column=1, padx=6, pady=6)

        self.opt_log = ctk.CTkTextbox(f, height=200, state="disabled")
        self.opt_log.pack(fill="both", expand=True, padx=20, pady=8)

    def smart_settings(self):
        def work():
            try:
                ram, cpu = registry_ops.smart_settings()
                self.after(0, lambda: self.log(
                    self.opt_log, f"Smart settings: {cpu} yadro, {ram}MB RAM ajratildi. Gameloop ni qayta oching."))
            except Exception as e:
                self.after(0, lambda: self.log(self.opt_log, f"Xatolik: {e}"))
        self.run_bg(work)

    # ---------- Ping ----------
    def build_ping_tab(self):
        f = self.tab_ping
        ctk.CTkLabel(f, text="Ping Monitor", font=("Arial", 20, "bold")).pack(pady=10)
        ctk.CTkButton(f, text="Serverlarni tekshirish",
                      command=self.measure_ping).pack(pady=8)
        self.ping_log = ctk.CTkTextbox(f, height=220, state="disabled")
        self.ping_log.pack(fill="x", padx=20, pady=8)

    def measure_ping(self):
        def work():
            results = pingmon.measure_all()
            best = min(((r, p) for r, p in results.items() if p >= 0), key=lambda x: x[1], default=None)
            def show():
                for region, ping in results.items():
                    txt = f"{region}: {ping}ms — {pingmon.quality(ping)}" if ping >= 0 else f"{region}: ulanmadi"
                    self.log(self.ping_log, txt)
                if best:
                    self.log(self.ping_log, f"\nEng yaxshi server: {best[0]} ({best[1]}ms)")
            self.after(0, show)
        self.run_bg(work)


if __name__ == '__main__':
    app = App()
    app.mainloop()
