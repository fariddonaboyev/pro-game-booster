package uz.protizim.gamebooster.gfx

import android.content.Context
import android.net.Uri
import androidx.documentfile.provider.DocumentFile
import java.io.BufferedReader
import java.io.InputStreamReader

/**
 * PUBG Mobile UserCustom.ini ni SAF (Storage Access Framework) orqali o'qish/yozish.
 * Android 11+ da Android/data papkasiga foydalanuvchi ruxsat bergach ishlaydi.
 */
object GfxManager {

    val PUBG_PACKAGES = mapOf(
        "com.tencent.ig" to "PUBG Mobile (Global)",
        "com.pubg.krmobile" to "PUBG Mobile KR",
        "com.vng.pubgmobile" to "PUBG Mobile VN",
        "com.rekoo.pubgm" to "PUBG Mobile TW",
        "com.pubg.imobile" to "BGMI (India)"
    )

    private const val INI_RELATIVE_PATH =
        "files/UE4Game/ShadowTrackerExtra/ShadowTrackerExtra/Saved/Config/Android/UserCustom.ini"

    /** Grafik sifat darajalari */
    enum class Graphics(val cvarValue: Int, val label: String) {
        SMOOTH(1, "Smooth"),
        BALANCED(2, "Balanced"),
        HD(3, "HD"),
        HDR(4, "HDR"),
        ULTRA_HD(5, "Ultra HD")
    }

    /** FPS darajalari */
    enum class Fps(val cvarValue: Int, val label: String) {
        LOW(1, "Low (20)"),
        MEDIUM(2, "Medium (25)"),
        HIGH(3, "High (30)"),
        ULTRA(4, "Ultra (40)"),
        EXTREME(5, "Extreme (60)"),
        EXTREME_PLUS(6, "Extreme+ (90)"),
        ULTRA_EXTREME(7, "Ultra Extreme (120)")
    }

    /** Android/data ichidagi PUBG paket papkasiga SAF orqali ruxsat olish uchun boshlang'ich URI */
    fun accessUri(pkg: String): Uri {
        return Uri.parse(
            "content://com.android.externalstorage.documents/tree/primary%3AAndroid%2Fdata%2F$pkg" +
                "/document/primary%3AAndroid%2Fdata%2F$pkg"
        )
    }

    /** UserCustom.ini faylini SAF daraxtidan topadi */
    fun findUserCustomIni(context: Context, treeUri: Uri): DocumentFile? {
        val root = DocumentFile.fromTreeUri(context, treeUri) ?: return null
        var dir = root
        for (part in INI_RELATIVE_PATH.split("/").dropLast(1)) {
            dir = dir.findFile(part) ?: return null
        }
        return dir.findFile("UserCustom.ini")
    }

    fun readIni(context: Context, file: DocumentFile): String {
        context.contentResolver.openInputStream(file.uri)?.use { input ->
            return input.bufferedReader().readText()
        }
        return ""
    }

    fun writeIni(context: Context, file: DocumentFile, content: String): Boolean {
        return try {
            context.contentResolver.openOutputStream(file.uri, "wt")?.use { out ->
                out.write(content.toByteArray())
            } != null
        } catch (e: Exception) {
            false
        }
    }

    /**
     * INI matnida [ScalabilityGroups] +CVars qatorlarini yangilaydi:
     * mavjud qatorlarni decode qilib, kerakli key'larni almashtiradi yoki qo'shadi.
     */
    fun applySettings(
        iniContent: String,
        graphics: Graphics?,
        fps: Fps?,
        ipadView: Boolean,
        customKeys: Map<String, String> = emptyMap()
    ): String {
        val want = mutableMapOf<String, String>()

        graphics?.let {
            want["r.PUBGQualityLevel"] = it.cvarValue.toString()
            want["r.PUBGLDR"] = if (it == Graphics.ULTRA_HD) "2" else "1"
        }
        fps?.let {
            want["r.PUBGDeviceFPSLevel"] = it.cvarValue.toString()
            want["r.PUBGDeviceFPSDef"] = it.cvarValue.toString()
        }
        if (ipadView) {
            // iPad view: ekran nisbatini 4:3 ga yaqinlashtiruvchi render rezolyutsiyasi.
            // Bu qiymatlar GFX-tool jamoasida keng tarqalgan; PUBG versiyasiga qarab
            // farq qilishi mumkin — ilovada qo'lda tahrirlash imkoniyati ham bor.
            want["r.MobileContentScaleFactor"] = "1.5"
            want["r.PUBGDeviceDistanceScale"] = "0.75"
            want["r.MobileHDRPI"] = "1"
        }
        want.putAll(customKeys)

        val lines = iniContent.lines().toMutableList()
        val handled = mutableSetOf<String>()
        val out = mutableListOf<String>()
        var inScalability = false
        var lastCvarsIndex = -1

        for (line in lines) {
            val trimmed = line.trim()
            if (trimmed.startsWith("[")) {
                inScalability = trimmed.equals("[ScalabilityGroups]", ignoreCase = true)
            }
            if (inScalability && trimmed.startsWith("+CVars=")) {
                val decoded = CvarCodec.decodeLine(trimmed)
                if (decoded != null && decoded.contains("=")) {
                    val key = decoded.substringBefore("=")
                    if (want.containsKey(key)) {
                        out.add(CvarCodec.encodeLine("$key=${want[key]}"))
                        handled.add(key)
                        lastCvarsIndex = out.size - 1
                        continue
                    }
                }
                lastCvarsIndex = out.size
            }
            out.add(line)
        }

        // Qolmagan kalitlarni qo'shish
        val missing = want.filterKeys { it !in handled }
        if (missing.isNotEmpty()) {
            val insertAt = if (lastCvarsIndex >= 0) lastCvarsIndex + 1 else out.size
            val newLines = missing.map { (k, v) -> CvarCodec.encodeLine("$k=$v") }
            if (out.none { it.trim() == "[ScalabilityGroups]" }) {
                out.add("[ScalabilityGroups]")
                out.addAll(newLines)
            } else {
                out.addAll(insertAt, newLines)
            }
        }

        return out.joinToString("\n")
    }

    /** INI ichidagi barcha decode qilingan CVars ni qaytaradi (tahrirlash UI uchun) */
    fun decodedCvars(iniContent: String): List<Pair<String, String>> {
        val result = mutableListOf<Pair<String, String>>()
        for (line in iniContent.lines()) {
            val t = line.trim()
            if (t.startsWith("+CVars=")) {
                val decoded = CvarCodec.decodeLine(t)
                if (decoded != null && decoded.contains("=")) {
                    result.add(decoded.substringBefore("=") to decoded.substringAfter("="))
                }
            }
        }
        return result
    }
}
