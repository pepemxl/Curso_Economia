package com.aprendamosjuntos.economia.ui.screens

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.Button
import androidx.compose.material3.FilterChip
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.aprendamosjuntos.economia.data.model.TipoCuestionario
import com.aprendamosjuntos.economia.ui.AppViewModel
import com.aprendamosjuntos.economia.ui.UiState
import com.aprendamosjuntos.economia.ui.theme.colorCorrecto
import com.aprendamosjuntos.economia.ui.theme.colorIncorrecto

@Composable
fun ResultadoScreen(state: UiState, vm: AppViewModel) {
    val r = state.resultado ?: return
    val c = state.contenido!!
    val intento = r.intento
    val aprobatorio = if (intento.tipo == TipoCuestionario.SIMULACRO) c.simulacro.aprobatorio else 70
    val aprobado = intento.porcentaje >= aprobatorio
    var soloErrores by remember { mutableStateOf(true) }
    val indices = r.cuestionario.preguntas.indices.filter { !soloErrores || !r.correcta(it) }

    Column(Modifier.fillMaxSize().statusBarsPadding()) {
        Encabezado("Resultados", r.cuestionario.titulo, onBack = { vm.atras() })
        LazyColumn(Modifier.weight(1f), contentPadding = MargenLista) {
            item {
                Column(Modifier.fillMaxWidth(), horizontalAlignment = Alignment.CenterHorizontally) {
                    Text(
                        "${intento.porcentaje} %",
                        style = MaterialTheme.typography.displayMedium,
                        fontWeight = FontWeight.Bold,
                        color = if (aprobado) colorCorrecto else colorIncorrecto,
                    )
                    Text("${intento.correctas} de ${intento.total} correctas · ${duracion(intento.segundos)}")
                    Spacer(Modifier.height(4.dp))
                    Text(
                        mensaje(intento.porcentaje, aprobatorio, intento.tipo),
                        style = MaterialTheme.typography.bodyMedium,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                    )
                    r.mejorAnterior?.let { previo ->
                        Spacer(Modifier.height(6.dp))
                        if (intento.porcentaje > previo) {
                            Etiqueta("¡Nuevo récord! Antes: $previo %")
                        } else {
                            Etiqueta("Tu mejor: $previo %", MaterialTheme.colorScheme.surfaceVariant, MaterialTheme.colorScheme.onSurfaceVariant)
                        }
                    }
                }
            }

            // Desglose por área (simulacro) o por semana (examen de nivel):
            // dice exactamente qué repasar.
            if (intento.desglose.isNotEmpty()) {
                item { Seccion(if (intento.tipo == TipoCuestionario.NIVEL) "Por semana" else "Por área") }
                val filas = intento.desglose.entries.sortedBy { it.value.porcentaje }
                items(filas) { (clave, puntaje) ->
                    val nombre = if (clave.startsWith("semana:")) {
                        val n = clave.substringAfter(':').toIntOrNull()
                        "Semana $n · " + (n?.let { c.curso.semana(it)?.titulo } ?: "")
                    } else {
                        c.amib.areas.firstOrNull { it.id == clave }?.nombre ?: clave
                    }
                    Column(Modifier.padding(vertical = 6.dp)) {
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            Text(nombre, Modifier.weight(1f), style = MaterialTheme.typography.bodyMedium, maxLines = 2)
                            Spacer(Modifier.width(8.dp))
                            EtiquetaPuntaje(puntaje.porcentaje, aprobatorio)
                        }
                        Spacer(Modifier.height(4.dp))
                        Barra(puntaje.correctas / puntaje.total.toFloat())
                        Text("${puntaje.correctas}/${puntaje.total}", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                }
            }

            item {
                Seccion("Revisión")
                FilaBotones {
                    FilterChip(
                        selected = soloErrores,
                        onClick = { soloErrores = true },
                        label = { Text("Errores (${intento.total - intento.correctas})") },
                    )
                    FilterChip(selected = !soloErrores, onClick = { soloErrores = false }, label = { Text("Todas") })
                }
                if (indices.isEmpty()) {
                    Text("Sin errores. 🎉", Modifier.padding(vertical = 12.dp))
                }
            }
            items(indices) { i ->
                val p = r.cuestionario.preguntas[i]
                Column(Modifier.padding(vertical = 8.dp)) {
                    Text("${i + 1}. ${p.enunciado}", style = MaterialTheme.typography.bodyLarge, fontWeight = FontWeight.SemiBold)
                    Spacer(Modifier.height(6.dp))
                    Retro(state, vm, p, r.respuestas[i])
                }
            }
        }
        FilaBotones(Modifier.navigationBarsPadding().padding(horizontal = 16.dp, vertical = 10.dp)) {
            OutlinedButton(onClick = { vm.atras() }, modifier = Modifier.weight(1f)) { Text("Listo") }
            Button(onClick = vm::repetir, modifier = Modifier.weight(1f)) { Text("Otra vez") }
        }
    }
}

private fun mensaje(porcentaje: Int, aprobatorio: Int, tipo: TipoCuestionario): String = when {
    tipo == TipoCuestionario.SIMULACRO && porcentaje >= aprobatorio ->
        "Aprobarías con este resultado (mínimo de referencia: $aprobatorio %). Repite el simulacro hasta lograrlo de forma constante."
    tipo == TipoCuestionario.SIMULACRO ->
        "Por debajo del mínimo de referencia ($aprobatorio %). Practica primero las áreas con menor puntaje."
    porcentaje >= 90 -> "Dominas este tema."
    porcentaje >= aprobatorio -> "Bien. Revisa los errores para afinar."
    porcentaje >= 50 -> "Vas a medias: relee las sesiones de los temas fallados."
    else -> "Conviene volver a leer la lección antes de repetir."
}
