package com.aprendamosjuntos.economia.ui.screens

import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import com.aprendamosjuntos.economia.domain.Examenes
import com.aprendamosjuntos.economia.ui.AppViewModel
import com.aprendamosjuntos.economia.ui.UiState

/** Pestaña Práctica: repaso de errores, exámenes de nivel y ejercicios por semana. */
@Composable
fun PracticaScreen(state: UiState, vm: AppViewModel) {
    val c = state.contenido!!
    val fallos = state.progreso.fallos.count { it in c.porId }
    LazyColumn(Modifier.fillMaxSize(), contentPadding = MargenLista) {
        item {
            Text("Práctica", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
            Text(
                "Cada semana tiene preguntas de concepto, de cálculo y de relacionar, con la explicación de cada respuesta.",
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
            Seccion("Repaso")
            Tarjeta(
                titulo = "Repasar errores",
                subtitulo = if (fallos == 0) "No tienes preguntas falladas pendientes." else "$fallos preguntas que fallaste y aún no corriges.",
                contenedor = if (fallos > 0) MaterialTheme.colorScheme.errorContainer else MaterialTheme.colorScheme.surfaceContainer,
                insignia = { Insignia(if (fallos > 99) "99+" else "$fallos") },
                onClick = vm::repasarFallos,
            )
            Seccion("Exámenes de nivel")
        }
        items(c.curso.niveles.filter { it.semanas.isNotEmpty() }) { nivel ->
            Tarjeta(
                titulo = "Examen del Nivel ${nivel.numero}",
                subtitulo = "${nivel.titulo} · ${Examenes.PREGUNTAS_POR_NIVEL} preguntas",
                insignia = { Insignia("N${nivel.numero}", MaterialTheme.colorScheme.tertiaryContainer, MaterialTheme.colorScheme.onTertiaryContainer) },
                final = { EtiquetaPuntaje(state.mejor("nivel:${nivel.numero}")) },
                onClick = { vm.examenNivel(nivel.numero) },
            )
        }
        c.curso.niveles.filter { it.semanas.isNotEmpty() }.forEach { nivel ->
            item { Seccion("Nivel ${nivel.numero}: ${nivel.titulo}") }
            items(nivel.semanas) { semana ->
                Tarjeta(
                    titulo = "Semana ${semana.numero}",
                    subtitulo = semana.titulo + " · ${c.bancos[semana.numero].orEmpty().size} preguntas",
                    insignia = { Insignia("${semana.numero}") },
                    final = { EtiquetaPuntaje(state.mejor("semana:${semana.numero}")) },
                    onClick = { vm.practicarSemana(semana.numero) },
                )
            }
        }
    }
}
