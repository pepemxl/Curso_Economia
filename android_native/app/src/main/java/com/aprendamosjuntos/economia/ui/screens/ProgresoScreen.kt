package com.aprendamosjuntos.economia.ui.screens

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Slider
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.aprendamosjuntos.economia.ui.AppViewModel
import com.aprendamosjuntos.economia.ui.UiState
import com.aprendamosjuntos.economia.ui.theme.colorIncorrecto

/** Pestaña Progreso: avance por nivel, historial y ajustes. */
@Composable
fun ProgresoScreen(state: UiState, vm: AppViewModel) {
    val c = state.contenido!!
    val p = state.progreso
    val sesiones = c.curso.sesiones
    val leidas = sesiones.count { state.leida(it.id) }
    val semanasConPuntaje = c.curso.semanas.mapNotNull { state.mejor("semana:${it.numero}") }
    var confirmarBorrado by remember { mutableStateOf(false) }

    LazyColumn(Modifier.fillMaxSize(), contentPadding = MargenLista) {
        item {
            Text("Tu progreso", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
            Spacer(Modifier.height(8.dp))
            Row(Modifier.fillMaxWidth()) {
                Dato("$leidas/${sesiones.size}", "sesiones leídas", Modifier.weight(1f))
                Dato("${semanasConPuntaje.size}/${c.curso.semanas.size}", "semanas evaluadas", Modifier.weight(1f))
                Dato(if (semanasConPuntaje.isEmpty()) "—" else "${semanasConPuntaje.average().toInt()} %", "promedio", Modifier.weight(1f))
            }
            Seccion("Por nivel")
        }
        items(c.curso.niveles.filter { it.semanas.isNotEmpty() }) { nivel ->
            val ses = nivel.semanas.flatMap { it.sesiones }
            val l = ses.count { state.leida(it.id) }
            val puntajes = nivel.semanas.mapNotNull { state.mejor("semana:${it.numero}") }
            Column(Modifier.padding(vertical = 6.dp)) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text("Nivel ${nivel.numero}: ${nivel.titulo}", Modifier.weight(1f), style = MaterialTheme.typography.bodyMedium, fontWeight = FontWeight.SemiBold)
                    EtiquetaPuntaje(state.mejor("nivel:${nivel.numero}"))
                }
                Spacer(Modifier.height(4.dp))
                Barra(l / ses.size.toFloat())
                Text(
                    "$l de ${ses.size} sesiones · ${puntajes.size} de ${nivel.semanas.size} semanas evaluadas" +
                        if (puntajes.isNotEmpty()) " · promedio ${puntajes.average().toInt()} %" else "",
                    style = MaterialTheme.typography.labelSmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
        }

        item { Seccion("Historial reciente") }
        if (p.intentos.isEmpty()) {
            item { Text("Aún no has hecho ningún cuestionario.", color = MaterialTheme.colorScheme.onSurfaceVariant) }
        }
        items(p.intentos.takeLast(15).reversed()) { intento ->
            Row(Modifier.fillMaxWidth().padding(vertical = 6.dp), verticalAlignment = Alignment.CenterVertically) {
                Column(Modifier.weight(1f)) {
                    Text(intento.titulo, style = MaterialTheme.typography.bodyMedium, maxLines = 1)
                    Text(
                        "${intento.fecha} · ${intento.correctas}/${intento.total} · ${duracion(intento.segundos)}",
                        style = MaterialTheme.typography.labelSmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                }
                EtiquetaPuntaje(intento.porcentaje)
            }
        }

        item {
            Seccion("Ajustes")
            var zoom by remember { mutableFloatStateOf(p.tamanoTexto.toFloat()) }
            Text("Tamaño del texto de las lecciones: ${zoom.toInt()} %", style = MaterialTheme.typography.bodyMedium)
            Slider(
                value = zoom,
                onValueChange = { zoom = it },
                onValueChangeFinished = { vm.setTamanoTexto(zoom.toInt()) },
                valueRange = 80f..160f,
                steps = 7,
            )
            Spacer(Modifier.height(8.dp))
            OutlinedButton(onClick = { confirmarBorrado = true }) {
                Text("Borrar mi progreso", color = colorIncorrecto)
            }
            Spacer(Modifier.height(16.dp))
            Text(
                "La app funciona sin conexión y no envía datos: tu avance vive sólo en este teléfono.",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
    }

    if (confirmarBorrado) {
        AlertDialog(
            onDismissRequest = { confirmarBorrado = false },
            title = { Text("¿Borrar todo el progreso?") },
            text = { Text("Se pierden las sesiones leídas, los puntajes y el historial. No se puede deshacer.") },
            confirmButton = { TextButton(onClick = { confirmarBorrado = false; vm.reiniciarProgreso() }) { Text("Borrar") } },
            dismissButton = { TextButton(onClick = { confirmarBorrado = false }) { Text("Cancelar") } },
        )
    }
}

@Composable
private fun Dato(valor: String, etiqueta: String, modifier: Modifier = Modifier) {
    Card(
        modifier.padding(4.dp),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceContainer),
    ) {
        Column(Modifier.fillMaxWidth().padding(12.dp), horizontalAlignment = Alignment.CenterHorizontally) {
            Text(valor, style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold, color = MaterialTheme.colorScheme.primary)
            Text(etiqueta, style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
    }
}
