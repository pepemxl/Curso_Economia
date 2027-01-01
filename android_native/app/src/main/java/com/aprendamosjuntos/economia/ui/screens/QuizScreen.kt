package com.aprendamosjuntos.economia.ui.screens

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Close
import androidx.compose.material3.Button
import androidx.compose.material3.DropdownMenu
import androidx.compose.material3.DropdownMenuItem
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import com.aprendamosjuntos.economia.data.model.Numerica
import com.aprendamosjuntos.economia.data.model.Opcion
import com.aprendamosjuntos.economia.data.model.Pregunta
import com.aprendamosjuntos.economia.data.model.Relacionar
import com.aprendamosjuntos.economia.data.model.VerdaderoFalso
import com.aprendamosjuntos.economia.domain.Calificador
import com.aprendamosjuntos.economia.domain.Respuesta
import com.aprendamosjuntos.economia.ui.AppViewModel
import com.aprendamosjuntos.economia.ui.QuizEnCurso
import com.aprendamosjuntos.economia.ui.UiState
import com.aprendamosjuntos.economia.ui.theme.colorCorrecto
import com.aprendamosjuntos.economia.ui.theme.colorIncorrecto
import kotlinx.coroutines.delay
import kotlin.random.Random

@Composable
fun QuizScreen(state: UiState, vm: AppViewModel, onSalir: () -> Unit) {
    val q = state.quiz ?: return
    val c = q.cuestionario
    var confirmarEntrega by remember { mutableStateOf(false) }

    Column(Modifier.fillMaxSize().statusBarsPadding().imePadding()) {
        // Cabecera: salir, título, avance y reloj.
        Row(Modifier.fillMaxWidth().padding(start = 4.dp, end = 16.dp, top = 4.dp), verticalAlignment = Alignment.CenterVertically) {
            IconButton(onClick = onSalir) { Icon(Icons.Filled.Close, contentDescription = "Salir") }
            Column(Modifier.weight(1f)) {
                Text(c.titulo, style = MaterialTheme.typography.titleSmall, maxLines = 1)
                Text(
                    "Pregunta ${q.indice + 1} de ${c.preguntas.size}" + if (c.modoExamen) " · ${q.contestadas} contestadas" else "",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
            if (c.limiteSegundos > 0) Reloj(q, onAgotado = vm::terminar)
        }
        Barra((q.indice + 1f) / c.preguntas.size, Modifier.padding(horizontal = 16.dp, vertical = 6.dp))

        // En examen, una tira de números permite saltar entre preguntas.
        if (c.modoExamen) {
            LazyRow(Modifier.padding(horizontal = 12.dp), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                itemsIndexed(c.preguntas) { i, _ ->
                    val actual = i == q.indice
                    val hecha = q.respuestas[i] != null
                    Surface(
                        shape = CircleShape,
                        color = when {
                            actual -> MaterialTheme.colorScheme.primary
                            hecha -> MaterialTheme.colorScheme.primaryContainer
                            else -> MaterialTheme.colorScheme.surfaceVariant
                        },
                        modifier = Modifier.size(32.dp).clickable { vm.irAPregunta(i) },
                    ) {
                        Box(contentAlignment = Alignment.Center) {
                            Text(
                                "${i + 1}",
                                style = MaterialTheme.typography.labelSmall,
                                color = if (actual) MaterialTheme.colorScheme.onPrimary else MaterialTheme.colorScheme.onSurface,
                            )
                        }
                    }
                }
            }
        }

        // La pregunta. `key` reinicia el estado local (texto escrito, pares) al cambiar.
        key(c.clave, q.indice, q.inicioMs) {
            Column(
                Modifier.weight(1f).verticalScroll(rememberScrollState()).padding(horizontal = 16.dp, vertical = 12.dp),
            ) {
                Etiqueta(tipoTexto(q.pregunta), MaterialTheme.colorScheme.surfaceVariant, MaterialTheme.colorScheme.onSurfaceVariant)
                Spacer(Modifier.height(8.dp))
                Text(q.pregunta.enunciado, style = MaterialTheme.typography.titleMedium)
                Spacer(Modifier.height(16.dp))
                Responder(q, vm::responder)
                if (q.comprobada) {
                    Spacer(Modifier.height(16.dp))
                    Retro(state, vm, q.pregunta, q.respuesta)
                }
            }
        }

        HorizontalDivider()
        Row(
            Modifier.fillMaxWidth().navigationBarsPadding().padding(horizontal = 16.dp, vertical = 10.dp),
            horizontalArrangement = Arrangement.spacedBy(8.dp),
        ) {
            if (c.modoExamen) {
                OutlinedButton(onClick = { confirmarEntrega = true }, modifier = Modifier.weight(1f)) { Text("Entregar") }
                Button(onClick = { if (q.esUltima) confirmarEntrega = true else vm.siguiente() }, modifier = Modifier.weight(1f)) {
                    Text(if (q.esUltima) "Terminar" else "Siguiente")
                }
            } else if (!q.comprobada) {
                Button(onClick = vm::comprobar, enabled = q.respuesta != null, modifier = Modifier.weight(1f)) { Text("Comprobar") }
            } else {
                Button(onClick = vm::siguiente, modifier = Modifier.weight(1f)) {
                    Text(if (q.esUltima) "Ver resultados" else "Siguiente")
                }
            }
        }
    }

    if (confirmarEntrega) {
        val faltan = c.preguntas.size - q.contestadas
        androidx.compose.material3.AlertDialog(
            onDismissRequest = { confirmarEntrega = false },
            title = { Text("¿Entregar el examen?") },
            text = {
                Text(if (faltan > 0) "Te faltan $faltan preguntas sin contestar; contarán como incorrectas." else "Contestaste todas las preguntas.")
            },
            confirmButton = { TextButton(onClick = { confirmarEntrega = false; vm.terminar() }) { Text("Entregar") } },
            dismissButton = { TextButton(onClick = { confirmarEntrega = false }) { Text("Revisar") } },
        )
    }
}

/** Cuenta regresiva; al llegar a cero entrega el examen. */
@Composable
private fun Reloj(q: QuizEnCurso, onAgotado: () -> Unit) {
    var restante by remember { mutableStateOf(q.cuestionario.limiteSegundos) }
    LaunchedEffect(q.inicioMs) {
        while (true) {
            val pasados = ((System.currentTimeMillis() - q.inicioMs) / 1000).toInt()
            restante = (q.cuestionario.limiteSegundos - pasados).coerceAtLeast(0)
            if (restante == 0) {
                onAgotado()
                break
            }
            delay(1000)
        }
    }
    val poco = restante < 300
    Etiqueta(
        "⏱ " + duracion(restante),
        if (poco) MaterialTheme.colorScheme.errorContainer else MaterialTheme.colorScheme.surfaceVariant,
        if (poco) MaterialTheme.colorScheme.onErrorContainer else MaterialTheme.colorScheme.onSurfaceVariant,
    )
}

private fun tipoTexto(p: Pregunta) = when (p) {
    is Opcion -> "Opción múltiple"
    is VerdaderoFalso -> "Verdadero o falso"
    is Numerica -> "Cálculo"
    is Relacionar -> "Relacionar"
}

@Composable
private fun Responder(q: QuizEnCurso, onRespuesta: (Respuesta) -> Unit) {
    val bloqueada = q.comprobada
    when (val p = q.pregunta) {
        is Opcion -> p.opciones.forEachIndexed { i, texto ->
            BotonOpcion(texto, elegida = (q.respuesta as? Respuesta.Indice)?.i == i, estado = estadoOpcion(q, i == p.correcta, (q.respuesta as? Respuesta.Indice)?.i == i), enabled = !bloqueada) {
                onRespuesta(Respuesta.Indice(i))
            }
        }
        is VerdaderoFalso -> listOf(true to "Verdadero", false to "Falso").forEach { (valor, texto) ->
            val elegida = (q.respuesta as? Respuesta.Booleano)?.valor == valor
            BotonOpcion(texto, elegida = elegida, estado = estadoOpcion(q, valor == p.respuesta, elegida), enabled = !bloqueada) {
                onRespuesta(Respuesta.Booleano(valor))
            }
        }
        is Numerica -> CampoNumero(p, q, bloqueada, onRespuesta)
        is Relacionar -> Emparejar(p, q, bloqueada, onRespuesta)
    }
}

private enum class EstadoOpcion { NEUTRA, CORRECTA, INCORRECTA }

private fun estadoOpcion(q: QuizEnCurso, esCorrecta: Boolean, elegida: Boolean): EstadoOpcion = when {
    !q.comprobada -> EstadoOpcion.NEUTRA
    esCorrecta -> EstadoOpcion.CORRECTA
    elegida -> EstadoOpcion.INCORRECTA
    else -> EstadoOpcion.NEUTRA
}

@Composable
private fun BotonOpcion(texto: String, elegida: Boolean, estado: EstadoOpcion, enabled: Boolean, onClick: () -> Unit) {
    val borde = when (estado) {
        EstadoOpcion.CORRECTA -> colorCorrecto
        EstadoOpcion.INCORRECTA -> colorIncorrecto
        EstadoOpcion.NEUTRA -> if (elegida) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.outlineVariant
    }
    val fondo = when (estado) {
        EstadoOpcion.CORRECTA -> MaterialTheme.colorScheme.secondaryContainer
        EstadoOpcion.INCORRECTA -> MaterialTheme.colorScheme.errorContainer
        EstadoOpcion.NEUTRA -> if (elegida) MaterialTheme.colorScheme.primaryContainer else MaterialTheme.colorScheme.surfaceContainer
    }
    Surface(
        shape = RoundedCornerShape(12.dp),
        color = fondo,
        border = BorderStroke(if (elegida || estado != EstadoOpcion.NEUTRA) 2.dp else 1.dp, borde),
        modifier = Modifier.fillMaxWidth().padding(vertical = 4.dp).clickable(enabled = enabled, onClick = onClick),
    ) {
        Text(texto, Modifier.padding(14.dp), style = MaterialTheme.typography.bodyLarge)
    }
}

@Composable
private fun CampoNumero(p: Numerica, q: QuizEnCurso, bloqueada: Boolean, onRespuesta: (Respuesta) -> Unit) {
    var texto by remember { mutableStateOf((q.respuesta as? Respuesta.Texto)?.texto ?: "") }
    OutlinedTextField(
        value = texto,
        onValueChange = {
            texto = it
            if (it.isNotBlank()) onRespuesta(Respuesta.Texto(it))
        },
        enabled = !bloqueada,
        singleLine = true,
        label = { Text("Tu resultado") },
        suffix = if (p.unidad.isNotBlank()) ({ Text(p.unidad) }) else null,
        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Decimal, imeAction = ImeAction.Done),
        keyboardActions = KeyboardActions.Default,
        isError = texto.isNotBlank() && Calificador.lecturas(texto).isEmpty(),
        supportingText = {
            Text(if (p.relativa) "Se acepta un margen de ±${Calificador.formatear(p.tolerancia * 100)} %." else "Se acepta un margen de ±${Calificador.formatear(p.tolerancia)}.")
        },
        modifier = Modifier.fillMaxWidth(),
    )
}

/**
 * Relacionar: cada concepto tiene un menú con las definiciones barajadas.
 * La respuesta se registra cuando todos los conceptos tienen pareja.
 */
@Composable
private fun Emparejar(p: Relacionar, q: QuizEnCurso, bloqueada: Boolean, onRespuesta: (Respuesta) -> Unit) {
    val orden = remember(p.id) { p.pares.indices.shuffled(Random(p.id.hashCode())) }
    var eleccion by remember { mutableStateOf((q.respuesta as? Respuesta.Pares)?.eleccion ?: emptyMap()) }
    p.pares.forEachIndexed { i, par ->
        var abierto by remember { mutableStateOf(false) }
        val elegida = eleccion[i]
        val bien = q.comprobada && elegida == i
        val mal = q.comprobada && elegida != i
        Column(Modifier.fillMaxWidth().padding(vertical = 6.dp)) {
            Text(par[0], style = MaterialTheme.typography.titleSmall, fontWeight = FontWeight.Bold)
            Box {
                Surface(
                    shape = RoundedCornerShape(10.dp),
                    color = when {
                        bien -> MaterialTheme.colorScheme.secondaryContainer
                        mal -> MaterialTheme.colorScheme.errorContainer
                        else -> MaterialTheme.colorScheme.surfaceContainer
                    },
                    border = BorderStroke(1.dp, if (elegida != null) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.outlineVariant),
                    modifier = Modifier.fillMaxWidth().padding(top = 4.dp).clickable(enabled = !bloqueada) { abierto = true },
                ) {
                    Text(
                        elegida?.let { p.pares[it][1] } ?: "Elegir…",
                        Modifier.padding(12.dp),
                        style = MaterialTheme.typography.bodyMedium,
                        color = if (elegida == null) MaterialTheme.colorScheme.onSurfaceVariant else Color.Unspecified,
                    )
                }
                DropdownMenu(expanded = abierto, onDismissRequest = { abierto = false }) {
                    orden.forEach { j ->
                        val usada = eleccion.values.contains(j) && eleccion[i] != j
                        DropdownMenuItem(
                            text = {
                                Text(
                                    p.pares[j][1],
                                    color = if (usada) MaterialTheme.colorScheme.onSurfaceVariant else Color.Unspecified,
                                )
                            },
                            onClick = {
                                abierto = false
                                // Elegir una definición ya usada la quita del otro concepto.
                                eleccion = eleccion.filterValues { it != j } + (i to j)
                                if (eleccion.size == p.pares.size) onRespuesta(Respuesta.Pares(eleccion))
                            },
                        )
                    }
                }
            }
            if (mal) {
                Text("Correcto: ${par[1]}", style = MaterialTheme.typography.bodySmall, color = colorCorrecto, modifier = Modifier.padding(top = 2.dp))
            }
        }
    }
}

/** Explicación tras comprobar (práctica) o en la revisión de resultados. */
@Composable
internal fun Retro(state: UiState, vm: AppViewModel, p: Pregunta, r: Respuesta?) {
    val bien = Calificador.esCorrecta(p, r)
    Surface(
        shape = RoundedCornerShape(12.dp),
        color = if (bien) MaterialTheme.colorScheme.secondaryContainer else MaterialTheme.colorScheme.errorContainer,
        modifier = Modifier.fillMaxWidth(),
    ) {
        Column(Modifier.padding(14.dp)) {
            Text(
                if (bien) "✓ Correcto" else if (r == null) "Sin contestar" else "✗ Incorrecto",
                fontWeight = FontWeight.Bold,
                color = if (bien) colorCorrecto else colorIncorrecto,
            )
            if (!bien && p !is Relacionar) {
                Text("Respuesta: ${Calificador.respuestaCorrecta(p)}", modifier = Modifier.padding(top = 4.dp), fontWeight = FontWeight.SemiBold)
            }
            if (p.explicacion.isNotBlank()) {
                Text(p.explicacion, modifier = Modifier.padding(top = 6.dp), style = MaterialTheme.typography.bodyMedium)
            }
            val pagina = state.contenido?.paginaDe(p)
            if (pagina != null) {
                TextButton(onClick = { vm.abrirLeccion(pagina) }, modifier = Modifier.padding(top = 2.dp)) {
                    val sem = p.semana
                    Text("Ver en la lección (Semana $sem" + (p.sesion?.let { ", sesión $it" } ?: "") + ")")
                }
            }
        }
    }
}
