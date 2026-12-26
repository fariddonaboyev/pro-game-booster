package uz.protizim.gamebooster.boost

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Context
import android.content.Intent
import android.os.IBinder
import uz.protizim.gamebooster.MainActivity

/** Boost bajarilganda qisqa foreground xizmat — tizim jarayonni o'ldirmasligi uchun */
class BoostService : Service() {

    companion object {
        const val CHANNEL_ID = "boost"
        const val ACTION_BOOST = "uz.protizim.gamebooster.BOOST_NOW"

        fun start(context: Context) {
            val intent = Intent(context, BoostService::class.java).apply { action = ACTION_BOOST }
            context.startForegroundService(intent)
        }
    }

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        startForeground(1, buildNotification())
        if (intent?.action == ACTION_BOOST) {
            Thread {
                BoosterManager.boost(applicationContext)
                stopSelf()
            }.start()
        } else {
            stopSelf()
        }
        return START_NOT_STICKY
    }

    private fun buildNotification(): Notification {
        val nm = getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        if (nm.getNotificationChannel(CHANNEL_ID) == null) {
            nm.createNotificationChannel(
                NotificationChannel(CHANNEL_ID, "Boost", NotificationManager.IMPORTANCE_LOW)
            )
        }
        val pi = PendingIntent.getActivity(
            this, 0, Intent(this, MainActivity::class.java),
            PendingIntent.FLAG_IMMUTABLE
        )
        return Notification.Builder(this, CHANNEL_ID)
            .setContentTitle("PRO Game Booster")
            .setContentText("Boost bajarilmoqda...")
            .setContentIntent(pi)
            .setSmallIcon(android.R.drawable.ic_menu_compass)
            .build()
    }
}
