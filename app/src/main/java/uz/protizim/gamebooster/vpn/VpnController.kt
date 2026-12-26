package uz.protizim.gamebooster.vpn

import android.content.Context
import com.wireguard.android.backend.Backend
import com.wireguard.android.backend.GoBackend
import com.wireguard.android.backend.Tunnel
import com.wireguard.config.Config
import java.io.BufferedReader
import java.io.StringReader

/**
 * WireGuard tunnel boshqaruvi.
 * Foydalanuvchi o'z VPS serveridagi WireGuard konfiguratsiyasini (.conf) ilovaga kiritadi.
 * To'liq tunnel — barcha traefik VPS orqali o'tadi (ping pasayishi uchun).
 */
object VpnController {

    private var backend: Backend? = null
    private var config: Config? = null

    val tunnel = object : Tunnel {
        override fun getName(): String = "pro-game-booster"
        override fun onStateChange(newState: Tunnel.State) {
            state = newState
        }
    }

    @Volatile
    var state: Tunnel.State = Tunnel.State.DOWN
        private set

    /** WireGuard .conf matnini saqlaydi */
    fun saveConfig(context: Context, confText: String): Result<Unit> {
        return try {
            val parsed = Config.parse(BufferedReader(StringReader(confText)))
            config = parsed
            context.getSharedPreferences("vpn", Context.MODE_PRIVATE)
                .edit().putString("conf", confText).apply()
            Result.success(Unit)
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    fun loadConfig(context: Context) {
        if (config != null) return
        val text = context.getSharedPreferences("vpn", Context.MODE_PRIVATE)
            .getString("conf", null) ?: return
        try {
            config = Config.parse(BufferedReader(StringReader(text)))
        } catch (_: Exception) {}
    }

    fun hasConfig(context: Context): Boolean {
        loadConfig(context)
        return config != null
    }

    private fun backend(context: Context): Backend {
        return backend ?: GoBackend(context.applicationContext).also { backend = it }
    }

    /** VPN ni yoqish. Avval VpnService.prepare() ruxsati kerak (UI tomonda). */
    fun connect(context: Context): Result<Unit> {
        loadConfig(context)
        val cfg = config ?: return Result.failure(IllegalStateException("Konfiguratsiya kiritilmagan"))
        return try {
            backend(context).setState(tunnel, Tunnel.State.UP, cfg)
            state = Tunnel.State.UP
            Result.success(Unit)
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    fun disconnect(context: Context) {
        try {
            backend(context).setState(tunnel, Tunnel.State.DOWN, config)
        } catch (_: Exception) {}
        state = Tunnel.State.DOWN
    }

    /** Namuna konfiguratsiya shabloni — foydalanuvchi VPS ma'lumotlari bilan to'ldiradi */
    val CONFIG_TEMPLATE = """
[Interface]
PrivateKey = SIZNING_PRIVATE_KEY
Address = 10.0.0.2/32
DNS = 1.1.1.1

[Peer]
PublicKey = SERVER_PUBLIC_KEY
Endpoint = SERVER_IP:51820
AllowedIPs = 0.0.0.0/0
PersistentKeepalive = 25
    """.trimIndent()
}
