package uz.protizim.gamebooster.gfx

/**
 * PUBG Mobile UserCustom.ini +CVars encode/decode.
 * Oddiy belgi almashtirish shifri (hex juftliklar).
 * Manba: ochiq en/decoder loyihalari asosida.
 */
object CvarCodec {

    private val ENC: Map<Char, String> = mapOf(
        '1' to "48", '2' to "4B", '3' to "4A", '4' to "4D", '5' to "4C",
        '6' to "4F", '7' to "4E", '8' to "41", '9' to "40", '0' to "49",
        'A' to "38", 'B' to "3B", 'C' to "3A", 'D' to "3D", 'E' to "3C",
        'F' to "3F", 'G' to "3E", 'H' to "31", 'I' to "30", 'J' to "33",
        'K' to "32", 'L' to "35", 'M' to "34", 'N' to "37", 'O' to "36",
        'P' to "29", 'Q' to "28", 'R' to "2B", 'S' to "2A", 'T' to "2D",
        'U' to "2C", 'V' to "2F", 'W' to "2E", 'X' to "21", 'Y' to "20",
        'Z' to "23",
        'a' to "18", 'b' to "1B", 'c' to "1A", 'd' to "1D", 'e' to "1C",
        'f' to "1F", 'g' to "1E", 'h' to "11", 'i' to "10", 'j' to "13",
        'k' to "12", 'l' to "15", 'm' to "14", 'n' to "17", 'o' to "16",
        'p' to "09", 'q' to "08", 'r' to "0B", 's' to "0A", 't' to "0D",
        'u' to "0C", 'v' to "0F", 'w' to "0E", 'x' to "01", 'y' to "00",
        'z' to "03",
        '=' to "44", '.' to "57"
    )

    private val DEC: Map<String, Char> = ENC.entries.associate { it.value to it.key }

    /** "r.PUBGLDR=1" kabi oddiy qatorni shifrlangan hex ko'rinishga o'tkazadi */
    fun encode(plain: String): String {
        val sb = StringBuilder()
        for (c in plain) {
            sb.append(ENC[c] ?: throw IllegalArgumentException("Shifrlab bo'lmaydigan belgi: '$c'"))
        }
        return sb.toString()
    }

    /** Shifrlangan hex qatorni oddiy ko'rinishga qaytaradi */
    fun decode(encoded: String): String {
        val sb = StringBuilder()
        var i = 0
        while (i + 1 < encoded.length) {
            val pair = encoded.substring(i, i + 2)
            sb.append(DEC[pair] ?: '?')
            i += 2
        }
        return sb.toString()
    }

    /** "+CVars=<hex>" qatorini decode qiladi, bo'lmasa null */
    fun decodeLine(line: String): String? {
        val hex = line.removePrefix("+CVars=")
        if (hex == line) return null
        return try { decode(hex) } catch (e: Exception) { null }
    }

    /** oddiy "key=value" ni to'liq "+CVars=<hex>" qatorga aylantiradi */
    fun encodeLine(keyValue: String): String = "+CVars=" + encode(keyValue)
}
