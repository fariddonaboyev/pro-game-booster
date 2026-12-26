package uz.protizim.gamebooster.boost

import android.app.ActivityManager
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import uz.protizim.gamebooster.gfx.GfxManager
import java.io.File

object BoosterManager {

    data class BoostReport(
        val killedApps: List<String>,
        val freedHintMb: Long,
        val totalRamMb: Long,
        val availRamMb: Long,
        val thermalStatus: String,
        val pubgInstalled: List<String>
    )

    fun memoryInfo(context: Context): Pair<Long, Long> {
        val am = context.getSystemService(Context.ACTIVITY_SERVICE) as ActivityManager
        val info = ActivityManager.MemoryInfo()
        am.getMemoryInfo(info)
        return (info.totalMem / 1048576) to (info.availMem / 1048576)
    }

    fun thermalStatus(): String {
        return try {
            // Ko'pgina qurilmalarda thermal zonalardan o'qish mumkin
            val dir = File("/sys/class/thermal")
            var maxTemp = 0.0
            dir.listFiles()?.filter { it.name.startsWith("thermal_zone") }?.forEach { zone ->
                try {
                    val temp = File(zone, "temp").readText().trim().toDouble() / 1000.0
                    if (temp in 10.0..120.0 && temp > maxTemp) maxTemp = temp
                } catch (_: Exception) {}
            }
            if (maxTemp > 0) "%.1f°C".format(maxTemp) else "Noma'lum"
        } catch (e: Exception) {
            "Noma'lum"
        }
    }

    fun installedPubgVariants(context: Context): List<String> {
        val pm = context.packageManager
        return GfxManager.PUBG_PACKAGES.keys.filter {
            try { pm.getPackageInfo(it, 0); true } catch (e: PackageManager.NameNotFoundException) { false }
        }
    }

    /** O'yin paketlaridan tashqari barcha fon ilovalarni to'xtatadi */
    fun boost(context: Context): BoostReport {
        val am = context.getSystemService(Context.ACTIVITY_SERVICE) as ActivityManager
        val before = memoryInfo(context)

        val pubg = installedPubgVariants(context).toSet()
        val skip = setOf(context.packageName) + pubg

        val pm = context.packageManager
        val killed = mutableListOf<String>()
        val processes = am.runningAppProcesses ?: emptyList()
        for (proc in processes) {
            for (pkg in proc.pkgList) {
                if (pkg in skip) continue
                if (pkg == "android" || pkg.startsWith("com.android.systemui")) continue
                try {
                    val appInfo = pm.getApplicationInfo(pkg, 0)
                    // Tizim ilovalarini o'ldirmaymiz
                    if (appInfo.flags and android.content.pm.ApplicationInfo.FLAG_SYSTEM != 0) continue
                    am.killBackgroundProcesses(pkg)
                    val label = pm.getApplicationLabel(appInfo).toString()
                    if (!killed.contains(label)) killed.add(label)
                } catch (_: Exception) {}
            }
        }

        val after = memoryInfo(context)
        return BoostReport(
            killedApps = killed,
            freedHintMb = after.second - before.second,
            totalRamMb = after.first,
            availRamMb = after.second,
            thermalStatus = thermalStatus(),
            pubgInstalled = installedPubgVariants(context).map { GfxManager.PUBG_PACKAGES[it] ?: it }
        )
    }

    /** PUBG ni ishga tushirish */
    fun launchPubg(context: Context): Boolean {
        val pm = context.packageManager
        for (pkg in installedPubgVariants(context)) {
            val intent = pm.getLaunchIntentForPackage(pkg)
            if (intent != null) {
                intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                context.startActivity(intent)
                return true
            }
        }
        return false
    }
}
