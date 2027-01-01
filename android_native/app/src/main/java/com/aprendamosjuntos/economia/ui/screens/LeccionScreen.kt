package com.aprendamosjuntos.economia.ui.screens

import android.annotation.SuppressLint
import android.content.ActivityNotFoundException
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebView
import android.webkit.WebViewClient
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.KeyboardArrowLeft
import androidx.compose.material.icons.automirrored.filled.KeyboardArrowRight
import androidx.compose.material.icons.filled.Check
import androidx.compose.material3.Button
import androidx.compose.material3.FilledTonalButton
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.core.content.FileProvider
import androidx.webkit.WebViewAssetLoader
import com.aprendamosjuntos.economia.ui.AppViewModel
import com.aprendamosjuntos.economia.ui.UiState
import java.io.File

/** Dominio virtual con el que WebViewAssetLoader sirve los assets. */
private const val ORIGEN = "https://appassets.androidplatform.net"
private const val CURSO = "/assets/curso/"

/** Una página del curso en un WebView sin conexión, con navegación abajo. */
@Composable
fun LeccionScreen(state: UiState, vm: AppViewModel, paginaId: String) {
    val curso = state.contenido!!.curso
    val pagina = curso.pagina(paginaId) ?: return
    val semana = curso.semanaDe(paginaId)
    val (anterior, siguiente) = curso.vecinas(paginaId)
    val oscuro = isSystemInDarkTheme()
    val context = LocalContext.current
    val leida = state.leida(paginaId)

    val url = "$ORIGEN$CURSO${pagina.html}" + if (oscuro) "?tema=oscuro" else ""
    val alEnlace = rememberUpdatedState<(String) -> Unit> { ruta ->
        when {
            ruta.endsWith(".html") -> vm.abrirLeccion(ruta.removeSuffix(".html"))
            ruta.endsWith(".xlsx") -> abrirPlantilla(context, ruta.substringAfterLast('/')) { vm.mostrarMensaje(it) }
        }
    }

    Column(Modifier.fillMaxSize().statusBarsPadding()) {
        Encabezado(
            titulo = if (semana != null) "Semana ${semana.numero} · Sesión ${pagina.numero}" else pagina.titulo,
            subtitulo = semana?.titulo ?: "Nivel 5 · Certificación AMIB",
            onBack = { vm.atras() },
        )
        HorizontalDivider()

        AndroidView(
            modifier = Modifier.weight(1f).fillMaxWidth(),
            factory = { ctx -> crearWebView(ctx) { alEnlace.value(it) } },
            update = { web ->
                web.settings.textZoom = state.progreso.tamanoTexto
                if (web.tag != url) {
                    web.tag = url
                    web.loadUrl(url)
                }
            },
        )

        // Barra de navegación entre sesiones.
        Surface(tonalElevation = 3.dp) {
            Column(Modifier.navigationBarsPadding().padding(horizontal = 8.dp, vertical = 6.dp)) {
                FilaBotones {
                    IconButton(onClick = { anterior?.let { vm.abrirLeccion(it.id) } }, enabled = anterior != null) {
                        Icon(Icons.AutoMirrored.Filled.KeyboardArrowLeft, contentDescription = "Sesión anterior")
                    }
                    if (semana == null) {
                        Text(pagina.titulo, Modifier.weight(1f), style = MaterialTheme.typography.bodyMedium)
                    } else if (leida) {
                        OutlinedButton(onClick = { vm.marcarLeida(paginaId, false) }, modifier = Modifier.weight(1f)) {
                            Icon(Icons.Filled.Check, contentDescription = null)
                            Text(" Leída")
                        }
                    } else {
                        FilledTonalButton(onClick = { vm.marcarLeida(paginaId) }, modifier = Modifier.weight(1f)) {
                            Text("Marcar como leída")
                        }
                    }
                    // Al final de la semana, el paso natural son sus ejercicios.
                    if (semana != null && pagina.numero == semana.sesiones.size) {
                        Button(onClick = { vm.marcarLeida(paginaId); vm.practicarSemana(semana.numero) }, modifier = Modifier.weight(1f)) {
                            Text("Ejercicios")
                        }
                    }
                    IconButton(
                        onClick = { siguiente?.let { vm.marcarLeida(paginaId); vm.abrirLeccion(it.id) } },
                        enabled = siguiente != null && semana != null,
                    ) {
                        Icon(Icons.AutoMirrored.Filled.KeyboardArrowRight, contentDescription = "Sesión siguiente")
                    }
                }
            }
        }
    }
}

@SuppressLint("SetJavaScriptEnabled")
private fun crearWebView(context: Context, alEnlace: (String) -> Unit): WebView {
    val loader = WebViewAssetLoader.Builder()
        .addPathHandler("/assets/", WebViewAssetLoader.AssetsPathHandler(context))
        .build()
    return WebView(context).apply {
        settings.javaScriptEnabled = true // KaTeX, mermaid y el visor de figuras
        settings.allowFileAccess = false
        settings.allowContentAccess = false
        settings.domStorageEnabled = false
        webViewClient = object : WebViewClient() {
            override fun shouldInterceptRequest(view: WebView, request: WebResourceRequest): WebResourceResponse? =
                loader.shouldInterceptRequest(request.url)

            override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean {
                val uri = request.url
                val ruta = uri.path.orEmpty()
                return when {
                    // Anclas dentro de la misma página: que las resuelva el WebView.
                    view.url?.let { Uri.parse(it).path } == ruta -> false
                    uri.host == "appassets.androidplatform.net" && ruta.startsWith(CURSO) -> {
                        alEnlace(ruta.removePrefix(CURSO))
                        true
                    }
                    // Fuentes externas citadas en el curso: al navegador.
                    uri.scheme == "http" || uri.scheme == "https" -> {
                        try {
                            context.startActivity(Intent(Intent.ACTION_VIEW, uri))
                        } catch (_: ActivityNotFoundException) {
                        }
                        true
                    }
                    else -> true
                }
            }
        }
    }
}

/**
 * Copia la plantilla de assets a la caché y la abre con la app de hojas de
 * cálculo que haya. Si no hay ninguna, ofrece compartirla (Drive, correo…).
 */
private fun abrirPlantilla(context: Context, nombre: String, avisar: (String) -> Unit) {
    val carpeta = File(context.cacheDir, "plantillas").apply { mkdirs() }
    val archivo = File(carpeta, nombre)
    try {
        context.assets.open("curso/assets/plantillas/$nombre").use { entrada ->
            archivo.outputStream().use { entrada.copyTo(it) }
        }
    } catch (e: Exception) {
        avisar("No pude preparar $nombre.")
        return
    }
    val uri: Uri = FileProvider.getUriForFile(context, context.packageName + ".files", archivo)
    val tipo = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    val ver = Intent(Intent.ACTION_VIEW).setDataAndType(uri, tipo).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
    try {
        context.startActivity(ver)
    } catch (_: ActivityNotFoundException) {
        val compartir = Intent(Intent.ACTION_SEND).setType(tipo)
            .putExtra(Intent.EXTRA_STREAM, uri)
            .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
        try {
            context.startActivity(Intent.createChooser(compartir, "Guardar o compartir $nombre"))
        } catch (_: ActivityNotFoundException) {
            avisar("Instala una app de hojas de cálculo para abrir $nombre.")
        }
    }
}
