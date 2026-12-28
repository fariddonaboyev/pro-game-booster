# PRO Game Booster — Windows (Gameloop) versiyasi rejasi

## Maqsad
Gameloop emulatorida PUBG Mobile o'ynaydigan foydalanuvchi uchun bitta Windows dastur:
iPad view, FPS/g grafika sozlash, emulator + PC optimizatsiya, ping pasaytirish — barchasi bir paneldan.

## Texnologiya tanlovi

**Python 3.12 + CustomTkinter (GUI) + PyInstaller (exe) + Inno Setup (installer)**

Asoslar:
- jarvis-assistant da shu stack allaqachon ishlaydi (build pipeline tayyor, tajriba bor)
- Fayl/registry/process operatsiyalari uchun Python qulay
- MK-PUBG-Mobile-Tool ham Python da yozilgan — ishlaydigan yechimlarini o'rganish mumkin
- Inno Setup orqali sizning odatiy `.exe` installer chiqadi

Alternativa (C# WPF) — chiroyliroq UI, lekin yangi build pipeline kerak bo'lardi.

## Funksiyalar (modullar)

### 1. iPad View (asosiy funksiya)
Ikki usul, ixtiyoriy tanlov:
- **Xavfsiz usul** — Gameloop `TVM_100.xml` rezolyutsiyasini 4:3 nisbatga o'zgartirish
  (code-fanatic usuli). O'yin fayllariga tegmaydi, ban xavfi minimal.
  DPI + rezolyutsiya kombinatsiyasi bilan keymapping moslanishi saqlanadi.
- **To'liq usul** — emulator ichki Android'dagi UserCustom.ini ni tahrirlash
  (Android ilovadagi kabi CVar shifrlash/decodificatsiya Python da).
  Kengroq nazorat, lekin ban xavfi yuqoriroq.

Ilovada: bitta tugma "iPad View ON/OFF" + orqaga qaytarish (backup/restore).

### 2. GFX — grafika va FPS
- Grafika: Smooth / Balanced / HD / HDR / Ultra HD
- FPS: 60 (Extreme) / 90 (Extreme+) / 120 (Ultra Extreme)
- Ko'rish masofasi (view distance) slayderi — Android ilovadagi kabi
- 144/240 FPS "xavfli rejim" — alohida ogohlantirish bilan (keyingi bosqich)

### 3. Gameloop + PC Optimizer
- Temp fayllar tozalash (Windows temp, Gameloop cache)
- Gameloop jarayonlariga yuqori priority berish
- Ortadagi keraksiz jarayonlarni to'xtatish (o'yin oldidan "Boost" tugmasi)
- Windows power plan ni High performance ga o'tkazish
- Gameloop smart settings: CPU core/RAM allocation tavsiyalari

### 4. Ping Booster
- Server regionlarga ping o'lchash (Android ilovadagi kabi)
- DNS changer (1.1.1.1 / 8.8.8.8) — ba'zan pingni yaxshilaydi
- WireGuard VPN tunnel (Windows uchun WireGuard rasmiysi bilan integratsiya —
  o'z VPS orqali, keyingi bosqich)

### 5. Keymapping moslashuvi
- iPad view yoqilganda Gameloop keymapping profilini avtomatik almashtirish
  (code-fanatic keymapping fayllari asosida) — aks holda boshqaruv buziladi

## Xavflar va cheklovlar
- PUBG/Gameloop yangilanishi bilan XML/INI joylashuvi o'zgarishi mumkin —
  versiya tekshiruvi va yangilanish mexanizmi kerak
- Ban xavfi: xavfsiz usul (rezolyutsiya) minimal, INI tahrirlash yuqori —
  foydalanuvchiga aniq ko'rsatiladi
- Gameloop versiyalari (32/64 bit, 4.x/5.x) farq qiladi — aniqlash logikasi kerak

## Bosqichlar

**1-bosqich (asosiy):** GUI + Gameloop aniqlash + xavfsiz iPad view + backup/restore + booster
**2-bosqich:** GFX INI tahrirlash + FPS unlock + view distance + keymapping
**3-bosqich:** Optimizer (temp cleaner, priority, power plan) + ping monitor + DNS
**4-bosqich (ixtiyoriy):** WireGuard VPN + 144/240 FPS xavfli rejim

## Yetkazish
- GitHub: `fariddonaboyev/pro-game-booster-pc` (yangi repo) yoki mavjud repoda `windows/` papka
- Inno Setup installer → GoFile orqali yetkazish (odatiy tartib)
- GitHub Actions orqali avtomatik build (jarvis-assistant dagi kabi)
