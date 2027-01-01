package com.aprendamosjuntos.economia.data.model

import kotlinx.serialization.Serializable

/**
 * Todo lo que la app recuerda del alumno, guardado como un solo JSON.
 * Cada campo tiene valor por omisión para que un JSON de una versión vieja
 * se siga leyendo después de actualizar.
 */
@Serializable
data class Progreso(
    /** Ids de las páginas marcadas como leídas. */
    val leidas: Set<String> = emptySet(),
    /** Mejor porcentaje por cuestionario, con claves como "semana:12" o "nivel:2". */
    val mejores: Map<String, Int> = emptyMap(),
    /** Historial de intentos, el más reciente al final. */
    val intentos: List<Intento> = emptyList(),
    /** Preguntas falladas que aún no se han vuelto a responder bien. */
    val fallos: Set<String> = emptySet(),
    /** Última página abierta, para "Continuar donde te quedaste". */
    val ultimaPagina: String? = null,
    /** Tamaño del texto de las lecciones, en % (WebSettings.textZoom). */
    val tamanoTexto: Int = 100,
)

@Serializable
data class Intento(
    val tipo: TipoCuestionario,
    val clave: String,
    val titulo: String,
    /** Fecha ISO (yyyy-MM-dd). */
    val fecha: String,
    val correctas: Int,
    val total: Int,
    val segundos: Int = 0,
    /** Aciertos por área (simulacro AMIB) o por semana (examen de nivel). */
    val desglose: Map<String, Puntaje> = emptyMap(),
) {
    val porcentaje: Int get() = porcentaje(correctas, total)
}

@Serializable
data class Puntaje(val correctas: Int, val total: Int) {
    val porcentaje: Int get() = porcentaje(correctas, total)
}

@Serializable
enum class TipoCuestionario { SEMANA, NIVEL, AREA, SIMULACRO, FALLOS }

/** Porcentaje redondeado al entero más cercano. */
fun porcentaje(correctas: Int, total: Int): Int = if (total == 0) 0 else (correctas * 100 + total / 2) / total
