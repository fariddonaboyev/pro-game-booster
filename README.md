# PRO Game Booster

PUBG Mobile uchun Android yordamchi ilova (shaxsiy foydalanish).

## Funksiyalar

### 1. Game Booster
- Fon ilovalarni to'xtatib RAM bo'shatadi
- Qurilma haroratini ko'rsatadi (throttling nazorati)
- Bir tugma bilan boost + PUBG ni ochish

### 2. GFX — iPad View
- UserCustom.ini ni tahrirlab iPad view (keng ko'rish maydoni)
- FPS unlock: 60 / 90 / 120 (Ultra Extreme)
- Grafik daraja: Smooth / Balanced / HD
- Ko'rish masofasi (view distance) slayderi — 0.5x dan 3.0x gacha, ilova ichidan boshqariladi
- PUBG versiyalari: Global, KR, VN, TW, BGMI

### 3. Ping Booster VPN
- WireGuard orqali o'z VPS serveringizga tunnel — ping pasayadi
- .conf konfiguratsiyani ilovaga joylashtiriladi

### 4. Ping Monitor
- Europe / Asia / Middle East / North America serverlariga ping o'lchaydi
- Eng yaxshi serverni tavsiya qiladi
- Overlay: o'yin ustida ping + harorat + RAM real vaqtda

## O'rnatish va ishlatish

1. APK ni telefonga o'rnating ("noma'lum manbalar" ruxsatini yoqing)
2. **GFX (iPad view) uchun:**
   - Avval PUBG ni oching, grafikani Smooth qilib saqlang, yoping
   - Ilovoda GFX bo'limiga kiring, PUBG versiyangizni tanlang
   - "Papkaga ruxsat berish" — ochilgan oynada `Android/data/<pubg-paket>` papkasini tanlang
   - Sozlamalarni belgilab "Qo'llash" bosing
   - PUBG ni qayta oching
3. **VPN uchun:** VPS serverda WireGuard o'rnating (masalan `wireguard-install.sh` skripti bilan), mijoz .conf faylini VPN bo'limiga joylang
4. **Overlay uchun:** ilova overlay ruxsatini so'raydi — ruxsat bering

## OGOHLANTIRISH

- GFX (iPad view, FPS unlock) o'yin fayllarini o'zgartiradi — PUBG qoidalariga zid, **account ban xavfi bor**. Xavf o'z zimmingizda.
- VPN va booster funksiyalari xavfsiz — ban xavfi yo'q.

## Qurish (build)

```
gradle assembleDebug
```
APK: `app/build/outputs/apk/debug/app-debug.apk`

Android SDK va JDK 17 kerak.
