package com.aprendamosjuntos.economia.ui

import android.app.Activity
import androidx.activity.compose.BackHandler
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.DateRange
import androidx.compose.material.icons.filled.Edit
import androidx.compose.material.icons.filled.Home
import androidx.compose.material.icons.filled.Star
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.Snackbar
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import com.aprendamosjuntos.economia.ui.screens.Cargando
import com.aprendamosjuntos.economia.ui.screens.CertificacionScreen
import com.aprendamosjuntos.economia.ui.screens.CursoScreen
import com.aprendamosjuntos.economia.ui.screens.LeccionScreen
import com.aprendamosjuntos.economia.ui.screens.NivelScreen
import com.aprendamosjuntos.economia.ui.screens.PracticaScreen
import com.aprendamosjuntos.economia.ui.screens.ProgresoScreen
import com.aprendamosjuntos.economia.ui.screens.QuizScreen
import com.aprendamosjuntos.economia.ui.screens.ResultadoScreen
import com.aprendamosjuntos.economia.ui.screens.SemanaScreen
import kotlinx.coroutines.delay

@Composable
fun AppRoot(vm: AppViewModel) {
    val state by vm.state.collectAsState()
    val activity = LocalContext.current as? Activity
    var confirmarSalida by remember { mutableStateOf(false) }

    // "Atrás" del sistema: sale de un cuestionario sólo tras confirmar, para
    // no perder un simulacro de dos horas por un gesto accidental.
    BackHandler(enabled = !state.cargando) {
        if (state.destino == Destino.Quiz) {
            confirmarSalida = true
        } else if (!vm.atras()) {
            activity?.finish()
        }
    }

    Surface(Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
        Box(Modifier.fillMaxSize()) {
            val contenido = state.contenido
            if (state.cargando || contenido == null) {
                Box(Modifier.fillMaxSize().statusBarsPadding(), contentAlignment = Alignment.Center) { Cargando() }
            } else {
                val destino = state.destino
                // Lección y cuestionario ocupan toda la pantalla, sin barra inferior.
                val pantallaCompleta = destino is Destino.Leccion || destino == Destino.Quiz || destino == Destino.Resultado
                Column(Modifier.fillMaxSize()) {
                    Box(Modifier.weight(1f).fillMaxWidth().then(if (pantallaCompleta) Modifier else Modifier.statusBarsPadding())) {
                        when (destino) {
                            null -> when (state.tab) {
                                Tab.CURSO -> CursoScreen(state, vm)
                                Tab.PRACTICA -> PracticaScreen(state, vm)
                                Tab.CERTIFICACION -> CertificacionScreen(state, vm)
                                Tab.PROGRESO -> ProgresoScreen(state, vm)
                            }
                            is Destino.Nivel -> NivelScreen(state, vm, destino.numero)
                            is Destino.Semana -> SemanaScreen(state, vm, destino.numero)
                            is Destino.Leccion -> LeccionScreen(state, vm, destino.paginaId)
                            Destino.Quiz -> QuizScreen(state, vm, onSalir = { confirmarSalida = true })
                            Destino.Resultado -> ResultadoScreen(state, vm)
                        }
                    }
                    if (!pantallaCompleta) BarraInferior(state.tab, vm::setTab)
                }
            }

            state.mensaje?.let { texto ->
                LaunchedEffect(texto) {
                    delay(3000)
                    vm.mostrarMensaje(null)
                }
                Snackbar(
                    modifier = Modifier.align(Alignment.BottomCenter).navigationBarsPadding().padding(16.dp),
                    action = { TextButton(onClick = { vm.mostrarMensaje(null) }) { Text("OK") } },
                ) { Text(texto) }
            }
        }
    }

    if (confirmarSalida) {
        AlertDialog(
            onDismissRequest = { confirmarSalida = false },
            title = { Text("¿Salir del cuestionario?") },
            text = { Text("Perderás las respuestas de este intento. Si quieres que cuente, usa «Terminar».") },
            confirmButton = {
                TextButton(onClick = { confirmarSalida = false; vm.atras() }) { Text("Salir") }
            },
            dismissButton = {
                TextButton(onClick = { confirmarSalida = false }) { Text("Seguir") }
            },
        )
    }
}

@Composable
private fun BarraInferior(tab: Tab, onTab: (Tab) -> Unit) {
    NavigationBar {
        listOf(
            Triple(Tab.CURSO, "Curso", Icons.Filled.Home),
            Triple(Tab.PRACTICA, "Práctica", Icons.Filled.Edit),
            Triple(Tab.CERTIFICACION, "Certificación", Icons.Filled.Star),
            Triple(Tab.PROGRESO, "Progreso", Icons.Filled.DateRange),
        ).forEach { (id, etiqueta, icono) ->
            NavigationBarItem(
                selected = tab == id,
                onClick = { onTab(id) },
                icon = { Icon(icono, contentDescription = null) },
                label = { Text(etiqueta) },
            )
        }
    }
}
