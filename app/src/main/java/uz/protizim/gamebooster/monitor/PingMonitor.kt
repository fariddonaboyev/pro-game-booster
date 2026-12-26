package uz.protizim.gamebooster.monitor

import java.net.InetSocketAddress
import java.net.Socket
import kotlin.system.measureTimeMillis

object PingMonitor {

    /** PUBG server regionlarining taxminiy kirish nuqtalari (TCP 443 orqali o'lchanadi) */
    val SERVERS = mapOf(
        "Europe" to "euw1.pubgmobile.com",
        "Asia" to "asia.pubgmobile.com",
        "Middle East" to "me.pubgmobile.com",
        "North America" to "na.pubgmobile.com"
    )

    /** TCP handshake vaqti orqali ping o'lchash (ICMP ruxsatsiz ishlamaiganligi uchun) */
    fun tcpPing(host: String, port: Int = 443, timeoutMs: Int = 2000): Long {
        return try {
            measureTimeMillis {
                Socket().use { socket ->
                    socket.connect(InetSocketAddress(host, port), timeoutMs)
                }
            }
        } catch (e: Exception) {
            -1
        }
    }

    fun measureAll(): Map<String, Long> {
        return SERVERS.mapValues { (_, host) -> tcpPing(host) }
    }

    fun qualityLabel(pingMs: Long): String = when {
        pingMs < 0 -> "Ulanmadi"
        pingMs < 40 -> "A'lo"
        pingMs < 70 -> "Yaxshi"
        pingMs < 110 -> "O'rtacha"
        else -> "Yomon"
    }
}
