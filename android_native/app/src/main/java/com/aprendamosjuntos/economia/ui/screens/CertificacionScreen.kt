package com.aprendamosjuntos.economia.ui.screens

import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.aprendamosjuntos.economia.data.model.TipoCuestionario
import com.aprendamosjuntos.economia.ui.AppViewModel
import com.aprendamosjuntos.economia.ui.UiState

/**
 * Pestaña Certificación: la guía del Nivel 5, práctica por área del examen
 * y el simulacro con tiempo.
 */
@Composable
fun CertificacionScreen(state: UiState, vm: AppViewModel) {
    val c = state.contenido!!
    val cfg = c.simulacro
    val simulacros = state.progreso.intentos.filter { it.tipo == TipoCuestionario.SIMULACRO }
    val nivel5 = c.curso.niveles.firstOrNull { it.semanas.isEmpty() }

    LazyColumn(Modifier.fillMaxSize(), contentPadding = MargenLista) {
        item {
            Text("Certificación AMIB", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
            Text(
                "Figura 3 · Asesor en Estrategias de Inversión. Prepárate por área y mide tu avance con el simulacro.",
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )

            Seccion("Examen de prueba")
            Tarjeta(
                titulo = "Simulacro de certificación",
                subtitulo = "${cfg.total} preguntas · ${duracion(cfg.minutos * 60)} h · mínimo de referencia ${cfg.aprobatorio} %",
                contenedor = MaterialTheme.colorScheme.tertiaryContainer,
                insignia = { Insignia("${cfg.total}", MaterialTheme.colorScheme.tertiary, MaterialTheme.colorScheme.onTertiary) },
                final = { EtiquetaPuntaje(state.mejor("simulacro"), cfg.aprobatorio) },
                onClick = vm::simulacro,
            ) {
                if (cfg.nota.isNotBlank()) {
                    Text(cfg.nota, style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant, modifier = Modifier.padding(top = 6.dp))
                }
            }
            if (simulacros.isNotEmpty()) {
                Text(
                    "Últimos intentos: " + simulacros.takeLast(5).reversed().joinToString(" · ") { "${it.porcentaje} % (${it.fecha})" },
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                    modifier = Modifier.padding(vertical = 4.dp),
                )
            }

            Seccion("Practicar por área")
            Text(
                "Las áreas marcadas «no cubierta» dependen de la regulación mexicana y el curso no las trata; aquí tienes preguntas para empezar, pero estúdialas también con la guía oficial.",
                style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
            )
            Spacer(Modifier.height(6.dp))
        }
        items(c.amib.areas) { area ->
            val n = c.amib.preguntas.count { it.area == area.id }
            val (texto, fondo, color) = when (area.cobertura) {
                "si" -> Triple("cubierta", MaterialTheme.colorScheme.secondaryContainer, MaterialTheme.colorScheme.onSecondaryContainer)
                "parcial" -> Triple("parcial", MaterialTheme.colorScheme.primaryContainer, MaterialTheme.colorScheme.onPrimaryContainer)
                else -> Triple("no cubierta", MaterialTheme.colorScheme.errorContainer, MaterialTheme.colorScheme.onErrorContainer)
            }
            Tarjeta(
                titulo = area.nombre,
                subtitulo = buildString {
                    append("$n preguntas")
                    if (area.semanas.isNotEmpty()) append((if (area.semanas.size == 1) " · Semana " else " · Semanas ") + area.semanas.joinToString(", "))
                },
                final = { EtiquetaPuntaje(state.mejor("area:${area.id}")) },
                onClick = { vm.practicarArea(area.id) },
            ) {
                Spacer(Modifier.height(6.dp))
                Etiqueta("Curso: $texto", fondo, color)
            }
        }
        if (nivel5 != null) {
            item { Seccion("Guía de estudio") }
            items(nivel5.paginas) { pagina ->
                Tarjeta(titulo = pagina.titulo, subtitulo = "Nivel 5 del curso", onClick = { vm.abrirLeccion(pagina.id) })
            }
        }
    }
}
