package uz.protizim.gamebooster.overlay

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.Service
import android.content.Context
import android.content.Intent
import android.graphics.PixelFormat
import android.os.Build
import android.os.IBinder
import android.provider.Settings
import android.view.Gravity
import android.view.WindowManager
import android.widget.TextView
import uz.protizim.gamebooster.boost.BoosterManager
import uz.protizim.gamebooster.monitor.PingMonitor

/** O'yin ustida ping va harorat ko'rsatuvchi overlay */
class OverlayService : Service() {

    companion object {
        const val CHANNEL_ID = "overlay"
        var running = false
            private set

        fun start(context: Context) {
            context.startForegroundService(Intent(context, OverlayService::class.java))
        }

        fun stop(context: Context) {
            context.stopService(Intent(context, OverlayService::class.java))
        }

        fun canDraw(context: Context) = Settings.canDrawOverlays(context)
    }

    private var overlayView: TextView? = null
    private var monitorThread: Thread? = null
    @Volatile private var active = false

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        startForeground(2, buildNotification())
        if (!canDraw(this)) { stopSelf(); return START_NOT_STICKY }
        showOverlay()
        startMonitoring()
        running = true
        return START_STICKY
    }

    private fun showOverlay() {
        if (overlayView != null) return
        val wm = getSystemService(Context.WINDOW_SERVICE) as WindowManager
        val view = TextView(this).apply {
            text = "..."
            textSize = 12f
            setTextColor(0xFF00FF00.toInt())
            setBackgroundColor(0x80000000.toInt())
            setPadding(16, 8, 16, 8)
        }
        val type = if (Build.VERSION.SDK_INT >= 26)
            WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY
        else
            @Suppress("DEPRECATION") WindowManager.LayoutParams.TYPE_PHONE

        val params = WindowManager.LayoutParams(
            WindowManager.LayoutParams.WRAP_CONTENT,
            WindowManager.LayoutParams.WRAP_CONTENT,
            type,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or
                WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE or
                WindowManager.LayoutParams.FLAG_NOT_TOUCH_MODAL,
            PixelFormat.TRANSLUCENT
        ).apply {
            gravity = Gravity.TOP or Gravity.START
            x = 20
            y = 20
        }
        wm.addView(view, params)
        overlayView = view
    }

    private fun startMonitoring() {
        active = true
        monitorThread = Thread {
            while (active) {
                val ping = PingMonitor.tcpPing("euw1.pubgmobile.com")
                val temp = BoosterManager.thermalStatus()
                val (_, avail) = BoosterManager.memoryInfo(this)
                val text = "Ping: ${if (ping >= 0) "${ping}ms" else "---"} | $temp | RAM: ${avail}MB"
                overlayView?.post { overlayView?.text = text }
                try { Thread.sleep(3000) } catch (_: InterruptedException) { break }
            }
        }.apply { isDaemon = true; start() }
    }

    override fun onDestroy() {
        active = false
        overlayView?.let {
            (getSystemService(Context.WINDOW_SERVICE) as WindowManager).removeView(it)
        }
        overlayView = null
        running = false
        super.onDestroy()
    }

    private fun buildNotification(): Notification {
        val nm = getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        if (nm.getNotificationChannel(CHANNEL_ID) == null) {
            nm.createNotificationChannel(
                NotificationChannel(CHANNEL_ID, "Overlay", NotificationManager.IMPORTANCE_LOW)
            )
        }
        return Notification.Builder(this, CHANNEL_ID)
            .setContentTitle("PRO Game Booster")
            .setContentText("Overlay faol")
            .setSmallIcon(android.R.drawable.ic_menu_info_details)
            .build()
    }
}
