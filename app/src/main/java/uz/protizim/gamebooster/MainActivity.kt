package uz.protizim.gamebooster

import android.content.Intent
import android.net.Uri
import android.net.VpnService
import android.os.Bundle
import android.provider.Settings
import androidx.activity.ComponentActivity
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import uz.protizim.gamebooster.boost.BoosterManager
import uz.protizim.gamebooster.gfx.GfxManager
import uz.protizim.gamebooster.monitor.PingMonitor
import uz.protizim.gamebooster.overlay.OverlayService
import uz.protizim.gamebooster.vpn.VpnController

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            MaterialTheme(colorScheme = darkColorScheme()) {
                Surface(modifier = Modifier.fillMaxSize()) {
                    AppRoot()
                }
            }
        }
    }
}

@Composable
fun AppRoot() {
    var tab by remember { mutableStateOf(0) }
    val items = listOf("Boost", "GFX", "VPN", "Ping")
    val icons = listOf(Icons.Default.Bolt, Icons.Default.Tune, Icons.Default.VpnKey, Icons.Default.NetworkPing)

    Scaffold(
        bottomBar = {
            NavigationBar {
                items.forEachIndexed { i, label ->
                    NavigationBarItem(
                        selected = tab == i,
                        onClick = { tab = i },
                        icon = { Icon(icons[i], contentDescription = label) },
                        label = { Text(label) }
                    )
                }
            }
        }
    ) { padding ->
        Box(Modifier.padding(padding)) {
            when (tab) {
                0 -> BoostTab()
                1 -> GfxTab()
                2 -> VpnTab()
                3 -> PingTab()
            }
        }
    }
}

@Composable
fun BoostTab() {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    var report by remember { mutableStateOf<BoosterManager.BoostReport?>(null) }
    var working by remember { mutableStateOf(false) }
    val (total, avail) = remember { BoosterManager.memoryInfo(context) }
    var temp by remember { mutableStateOf("...") }

    LaunchedEffect(Unit) {
        temp = withContext(Dispatchers.IO) { BoosterManager.thermalStatus() }
    }

    Column(
        Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(20.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp)
    ) {
        Text("Game Booster", style = MaterialTheme.typography.headlineMedium)

        Card(Modifier.fillMaxWidth()) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                Text("RAM: ${avail}MB bo'sh / ${total}MB")
                Text("Harorat: $temp")
                Text("PUBG: " + (BoosterManager.installedPubgVariants(context)
                    .joinToString { GfxManager.PUBG_PACKAGES[it] ?: it }
                    .ifEmpty { "topilmadi" }))
            }
        }

        Button(
            onClick = {
                working = true
                scope.launch {
                    report = withContext(Dispatchers.IO) { BoosterManager.boost(context) }
                    working = false
                }
            },
            enabled = !working,
            modifier = Modifier.fillMaxWidth()
        ) {
            Icon(Icons.Default.Bolt, null)
            Spacer(Modifier.width(8.dp))
            Text(if (working) "Bostilmoqda..." else "BOOST + O'yinni ochish")
        }

        OutlinedButton(
            onClick = {
                if (OverlayService.canDraw(context)) {
                    if (OverlayService.running) OverlayService.stop(context) else OverlayService.start(context)
                } else {
                    context.startActivity(Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION,
                        Uri.parse("package:${context.packageName}")))
                }
            },
            modifier = Modifier.fillMaxWidth()
        ) {
            Text(if (OverlayService.running) "Overlayni o'chirish" else "Overlayni yoqish (ruxsat kerak)")
        }

        report?.let { r ->
            Card(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    Text("Boost natijasi", style = MaterialTheme.typography.titleMedium)
                    Text("To'xtatilgan ilovalar: ${r.killedApps.size}")
                    if (r.killedApps.isNotEmpty()) {
                        Text(r.killedApps.take(10).joinToString(", ") +
                            if (r.killedApps.size > 10) "..." else "",
                            style = MaterialTheme.typography.bodySmall)
                    }
                    Text("Bo'sh RAM: ${r.availRamMb}MB")
                }
            }
        }

        if (report != null) {
            Button(onClick = { BoosterManager.launchPubg(context) }, modifier = Modifier.fillMaxWidth()) {
                Text("PUBG ni ochish")
            }
        }
    }
}

@Composable
fun GfxTab() {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    var treeUri by remember { mutableStateOf<Uri?>(null) }
    var status by remember { mutableStateOf("") }
    var ipadView by remember { mutableStateOf(true) }
    var selectedGraphics by remember { mutableStateOf(GfxManager.Graphics.SMOOTH) }
    var selectedFps by remember { mutableStateOf(GfxManager.Fps.ULTRA_EXTREME) }
    var viewDistance by remember { mutableStateOf(2.0f) }

    val picker = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocumentTree()) { uri ->
        if (uri != null) {
            context.contentResolver.takePersistableUriPermission(
                uri, Intent.FLAG_GRANT_READ_URI_PERMISSION or Intent.FLAG_GRANT_WRITE_URI_PERMISSION
            )
            treeUri = uri
            status = "Papka ulandi"
        }
    }

    Column(
        Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(20.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp)
    ) {
        Text("GFX — iPad View", style = MaterialTheme.typography.headlineMedium)

        Card(
            Modifier.fillMaxWidth(),
            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.errorContainer)
        ) {
            Text(
                "OGOHLANTIRISH: o'yin fayllarini o'zgartirish PUBG qoidalariga zid. " +
                    "Account ban xavfi mavjud. Xavf o'z zimmingizda!",
                Modifier.padding(12.dp),
                color = MaterialTheme.colorScheme.onErrorContainer
            )
        }

        if (treeUri == null) {
            Text("1-qadam: PUBG paketini tanlang va Android/data papkasiga ruxsat bering")
            var expanded by remember { mutableStateOf(false) }
            var pkg by remember { mutableStateOf("com.tencent.ig") }
            Box {
                OutlinedButton(onClick = { expanded = true }) {
                    Text(GfxManager.PUBG_PACKAGES[pkg] ?: pkg)
                }
                DropdownMenu(expanded = expanded, onDismissRequest = { expanded = false }) {
                    GfxManager.PUBG_PACKAGES.forEach { (p, name) ->
                        DropdownMenuItem(text = { Text(name) }, onClick = { pkg = p; expanded = false })
                    }
                }
            }
            Button(onClick = { picker.launch(GfxManager.accessUri(pkg)) }, modifier = Modifier.fillMaxWidth()) {
                Text("Papkaga ruxsat berish")
            }
        } else {
            Text("2-qadam: Sozlamalarni tanlang")

            Text("Grafika: ${selectedGraphics.label}")
            Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                GfxManager.Graphics.entries.take(3).forEach { g ->
                    FilterChip(selected = selectedGraphics == g, onClick = { selectedGraphics = g }, label = { Text(g.label) })
                }
            }
            Text("FPS: ${selectedFps.label}")
            Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                listOf(GfxManager.Fps.EXTREME, GfxManager.Fps.EXTREME_PLUS, GfxManager.Fps.ULTRA_EXTREME).forEach { f ->
                    FilterChip(selected = selectedFps == f, onClick = { selectedFps = f }, label = { Text(f.label.substringBefore(" (")) })
                }
            }

            Row(verticalAlignment = Alignment.CenterVertically) {
                Checkbox(checked = ipadView, onCheckedChange = { ipadView = it })
                Text("iPad View (keng ko'rish maydoni)")
            }

            Text("Ko'rish masofasi: ${"%.1f".format(viewDistance)}x")
            Slider(value = viewDistance, onValueChange = { viewDistance = it }, valueRange = 0.5f..3.0f, steps = 9)

            Button(
                onClick = {
                    scope.launch {
                        status = withContext(Dispatchers.IO) {
                            val file = GfxManager.findUserCustomIni(context, treeUri!!)
                                ?: return@withContext "UserCustom.ini topilmadi. Avval PUBG ni bir marta ochib, grafikani Smooth qilib saqlang."
                            val ini = GfxManager.readIni(context, file)
                            if (ini.isEmpty()) return@withContext "INI fayl bo'sh yoki o'qilmadi"
                            val custom = mapOf("r.ViewDistanceScale" to "%.1f".format(viewDistance))
                            val newIni = GfxManager.applySettings(ini, selectedGraphics, selectedFps, ipadView, custom)
                            if (GfxManager.writeIni(context, file, newIni)) {
                                "Saqlandi! PUBG ni qayta oching."
                            } else "Yozishda xatolik"
                        }
                    }
                },
                modifier = Modifier.fillMaxWidth()
            ) {
                Text("Qo'llash")
            }
        }

        if (status.isNotEmpty()) {
            Card(Modifier.fillMaxWidth()) {
                Text(status, Modifier.padding(12.dp))
            }
        }
    }
}

@Composable
fun VpnTab() {
    val context = LocalContext.current
    var confText by remember { mutableStateOf("") }
    var status by remember { mutableStateOf("") }
    var connected by remember { mutableStateOf(VpnController.state == com.wireguard.android.backend.Tunnel.State.UP) }

    val vpnPrepare = rememberLauncherForActivityResult(ActivityResultContracts.StartActivityForResult()) { result ->
        if (result.resultCode == android.app.Activity.RESULT_OK) {
            val r = VpnController.connect(context)
            status = if (r.isSuccess) "VPN ulandi" else "Xatolik: ${r.exceptionOrNull()?.message}"
            connected = r.isSuccess
        } else {
            status = "VPN ruxsati berilmadi"
        }
    }

    Column(
        Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(20.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp)
    ) {
        Text("Ping Booster VPN", style = MaterialTheme.typography.headlineMedium)

        Card(Modifier.fillMaxWidth()) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                Text("VPS serverda WireGuard o'rnatilgan bo'lishi kerak (masalan, Frankfurt — oyiga ~$5).", style = MaterialTheme.typography.bodyMedium)
                Text("Serverdagi mijoz .conf faylini shu yerga joylang:", style = MaterialTheme.typography.bodyMedium)
            }
        }

        OutlinedTextField(
            value = confText,
            onValueChange = { confText = it },
            modifier = Modifier.fillMaxWidth().height(180.dp),
            placeholder = { Text(VpnController.CONFIG_TEMPLATE, style = MaterialTheme.typography.bodySmall) },
            textStyle = MaterialTheme.typography.bodySmall
        )

        Button(
            onClick = {
                val r = VpnController.saveConfig(context, confText)
                status = if (r.isSuccess) "Konfiguratsiya saqlandi" else "Xatolik: ${r.exceptionOrNull()?.message}"
            },
            enabled = confText.isNotBlank(),
            modifier = Modifier.fillMaxWidth()
        ) {
            Text("Konfiguratsiyani saqlash")
        }

        if (!connected) {
            Button(
                onClick = {
                    val intent = VpnService.prepare(context)
                    if (intent != null) {
                        vpnPrepare.launch(intent)
                    } else {
                        val r = VpnController.connect(context)
                        status = if (r.isSuccess) "VPN ulandi" else "Xatolik: ${r.exceptionOrNull()?.message}"
                        connected = r.isSuccess
                    }
                },
                enabled = VpnController.hasConfig(context),
                modifier = Modifier.fillMaxWidth()
            ) {
                Icon(Icons.Default.VpnKey, null)
                Spacer(Modifier.width(8.dp))
                Text("VPN ni yoqish")
            }
        } else {
            Button(
                onClick = {
                    VpnController.disconnect(context)
                    connected = false
                    status = "VPN o'chirildi"
                },
                colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.error),
                modifier = Modifier.fillMaxWidth()
            ) {
                Text("VPN ni o'chirish")
            }
        }

        if (status.isNotEmpty()) {
            Card(Modifier.fillMaxWidth()) { Text(status, Modifier.padding(12.dp)) }
        }
    }
}

@Composable
fun PingTab() {
    val scope = rememberCoroutineScope()
    var results by remember { mutableStateOf<Map<String, Long>?>(null) }
    var measuring by remember { mutableStateOf(false) }

    Column(
        Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(20.dp),
        verticalArrangement = Arrangement.spacedBy(14.dp)
    ) {
        Text("Ping Monitor", style = MaterialTheme.typography.headlineMedium)

        Button(
            onClick = {
                measuring = true
                scope.launch {
                    results = withContext(Dispatchers.IO) { PingMonitor.measureAll() }
                    measuring = false
                }
            },
            enabled = !measuring,
            modifier = Modifier.fillMaxWidth()
        ) {
            Text(if (measuring) "O'lchanmoqda..." else "Serverlarni tekshirish")
        }

        results?.forEach { (region, ping) ->
            Card(Modifier.fillMaxWidth()) {
                Row(
                    Modifier.fillMaxWidth().padding(16.dp),
                    horizontalArrangement = Arrangement.SpaceBetween
                ) {
                    Text(region)
                    Text(
                        if (ping >= 0) "${ping}ms — ${PingMonitor.qualityLabel(ping)}" else "Ulanmadi",
                        color = when {
                            ping < 0 -> MaterialTheme.colorScheme.error
                            ping < 70 -> MaterialTheme.colorScheme.primary
                            else -> MaterialTheme.colorScheme.tertiary
                        }
                    )
                }
            }
        }

        results?.let { r ->
            val best = r.filterValues { it >= 0 }.minByOrNull { it.value }
            best?.let {
                Card(
                    Modifier.fillMaxWidth(),
                    colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.primaryContainer)
                ) {
                    Text(
                        "Eng yaxshi server: ${it.key} (${it.value}ms)",
                        Modifier.padding(16.dp)
                    )
                }
            }
        }
    }
}
