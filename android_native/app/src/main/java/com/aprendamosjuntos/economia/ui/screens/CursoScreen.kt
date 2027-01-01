package com.aprendamosjuntos.economia.ui.screens

import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.CheckCircle
import androidx.compose.material.icons.filled.PlayArrow
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.aprendamosjuntos.economia.ui.AppViewModel
import com.aprendamosjuntos.economia.ui.Destino
import com.aprendamosjuntos.economia.ui.UiState
import com.aprendamosjuntos.economia.ui.theme.colorCorrecto

/** Pestaña Curso: continuar leyendo y la lista de niveles. */
@Composable
fun CursoScreen(state: UiState, vm: AppViewModel) {
    val curso = state.contenido!!.curso
    LazyColumn(Modifier.fillMaxSize(), contentPadding = MargenLista) {
        item {
            Text("Curso de Economía", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
            Text(
                "Economía, finanzas corporativas y mercados en 40 semanas, con ejercicios para comprobar lo aprendido.",
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.padding(top = 4.dp, bottom = 8.dp),
            )
        }

        // Continuar: la última página abierta, o la primera sesión si no hay.
        item {
            val ultima = state.progreso.ultimaPagina?.let { curso.pagina(it) }
            val siguiente = ultima ?: curso.sesiones.first()
            val semana = curso.semanaDe(siguiente.id)
            Tarjeta(
                titulo = if (ultima == null) "Empezar el curso" else "Continuar donde te quedaste",
                subtitulo = if (semana != null) "Semana ${semana.numero} · Sesión ${siguiente.numero}: ${siguiente.titulo}" else siguiente.titulo,
                contenedor = MaterialTheme.colorScheme.primaryContainer,
                insignia = { Icon(Icons.Filled.PlayArrow, contentDescription = null, tint = MaterialTheme.colorScheme.primary) },
                onClick = { vm.abrirLeccion(siguiente.id) },
            )
        }

        item { Seccion("Niveles") }
        items(curso.niveles.filter { it.semanas.isNotEmpty() }) { nivel ->
            val sesiones = nivel.semanas.flatMap { it.sesiones }
            val leidas = sesiones.count { state.leida(it.id) }
            Tarjeta(
                titulo = "Nivel ${nivel.numero}: ${nivel.titulo}",
                subtitulo = "Semanas ${nivel.semanas.first().numero}–${nivel.semanas.last().numero} · $leidas de ${sesiones.size} sesiones leídas",
                insignia = { Anillo(leidas.toFloat() / sesiones.size, "${leidas * 100 / sesiones.size}%") },
                final = { EtiquetaPuntaje(state.mejor("nivel:${nivel.numero}")) },
                onClick = { vm.abrir(Destino.Nivel(nivel.numero)) },
            )
        }

        // Páginas sueltas: inicio del sitio y la guía de certificación.
        item { Seccion("Más material") }
        items(curso.extras + curso.niveles.filter { it.semanas.isEmpty() }.flatMap { it.paginas }) { pagina ->
            Tarjeta(
                titulo = pagina.titulo,
                subtitulo = if (pagina.id == "index") "Temario completo del curso" else "Nivel 5 · Certificación AMIB",
                onClick = { vm.abrirLeccion(pagina.id) },
            )
        }
    }
}

/** Las 10 semanas de un nivel, con su avance y el examen del nivel. */
@Composable
fun NivelScreen(state: UiState, vm: AppViewModel, numero: Int) {
    val nivel = state.contenido!!.curso.niveles.first { it.numero == numero }
    Column(Modifier.fillMaxSize()) {
        Encabezado("Nivel $numero", nivel.titulo, onBack = { vm.atras() })
        LazyColumn(Modifier.weight(1f), contentPadding = MargenLista) {
            items(nivel.semanas) { semana ->
                val leidas = state.leidasDeSemana(semana.numero)
                Tarjeta(
                    titulo = "Semana ${semana.numero}",
                    subtitulo = semana.titulo,
                    insignia = {
                        if (leidas == semana.sesiones.size) {
                            Icon(Icons.Filled.CheckCircle, contentDescription = "Leída", tint = colorCorrecto, modifier = Modifier.padding(7.dp))
                        } else {
                            Insignia("${semana.numero}")
                        }
                    },
                    final = { EtiquetaPuntaje(state.mejor("semana:${semana.numero}")) },
                    onClick = { vm.abrir(Destino.Semana(semana.numero)) },
                ) {
                    Spacer(Modifier.height(6.dp))
                    Barra(leidas / semana.sesiones.size.toFloat())
                }
            }
            item {
                Seccion("Evaluación del nivel")
                Tarjeta(
                    titulo = "Examen del Nivel $numero",
                    subtitulo = "30 preguntas de las 10 semanas, sin ayuda hasta el final.",
                    contenedor = MaterialTheme.colorScheme.tertiaryContainer,
                    final = { EtiquetaPuntaje(state.mejor("nivel:$numero")) },
                    onClick = { vm.examenNivel(numero) },
                )
            }
        }
    }
}

/** Las 4 sesiones de una semana y sus ejercicios. */
@Composable
fun SemanaScreen(state: UiState, vm: AppViewModel, numero: Int) {
    val c = state.contenido!!
    val semana = c.curso.semana(numero)!!
    val preguntas = c.bancos[numero].orEmpty()
    Column(Modifier.fillMaxSize()) {
        Encabezado("Semana $numero", semana.titulo, onBack = { vm.atras() })
        LazyColumn(Modifier.weight(1f), contentPadding = MargenLista) {
            item {
                Text(semana.titulo, style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
                Seccion("Sesiones")
            }
            items(semana.sesiones) { sesion ->
                val leida = state.leida(sesion.id)
                Tarjeta(
                    titulo = "Sesión ${sesion.numero}: ${sesion.titulo}",
                    subtitulo = rasgos(sesion.rasgos),
                    insignia = {
                        if (leida) {
                            Icon(Icons.Filled.CheckCircle, contentDescription = "Leída", tint = colorCorrecto, modifier = Modifier.padding(7.dp))
                        } else {
                            Insignia("${sesion.numero}")
                        }
                    },
                    onClick = { vm.abrirLeccion(sesion.id) },
                )
            }
            item {
                Seccion("Comprueba lo aprendido")
                Tarjeta(
                    titulo = "Ejercicios de la semana",
                    subtitulo = "${preguntas.size} preguntas: conceptos, cálculo y relacionar, con explicación de cada respuesta.",
                    contenedor = MaterialTheme.colorScheme.secondaryContainer,
                    final = { EtiquetaPuntaje(state.mejor("semana:$numero")) },
                    onClick = { vm.practicarSemana(numero) },
                )
                Spacer(Modifier.height(8.dp))
                val siguiente = c.curso.semana(numero + 1)
                if (siguiente != null) {
                    OutlinedButton(onClick = { vm.atras(); vm.abrir(Destino.Semana(siguiente.numero)) }) {
                        Text("Ir a la semana ${siguiente.numero}")
                    }
                }
            }
        }
    }
}

private fun rasgos(lista: List<String>): String? {
    val nombres = mapOf(
        "formulas" to "fórmulas",
        "figuras" to "figuras",
        "diagramas" to "diagramas",
        "excel" to "plantilla de Excel",
        "solucion" to "solución resuelta",
    )
    return lista.mapNotNull { nombres[it] }.takeIf { it.isNotEmpty() }?.joinToString(" · ")?.replaceFirstChar { it.uppercase() }
}
