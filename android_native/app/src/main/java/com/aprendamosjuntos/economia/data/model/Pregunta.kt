package com.aprendamosjuntos.economia.data.model

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

/**
 * Una pregunta de los bancos en `assets/ejercicios/`. El campo `"tipo"` del
 * JSON elige la subclase.
 *
 * Los textos van en Unicode llano (Σ, ², ×, ≥), sin LaTeX: las preguntas se
 * dibujan con Compose, no en el WebView. `BancoTest` lo vigila.
 */
@Serializable
sealed class Pregunta {
    abstract val id: String
    abstract val enunciado: String
    abstract val explicacion: String

    /** Semana del curso donde se explica el tema (para "Ver en la lección"). */
    abstract val semana: Int?

    /** Sesión (1–4) de esa semana. */
    abstract val sesion: Int?

    /** Área del examen de certificación (sólo el banco AMIB). */
    abstract val area: String?

    abstract fun conSemana(semana: Int): Pregunta
}

@Serializable
@SerialName("opcion")
data class Opcion(
    override val id: String,
    override val enunciado: String,
    val opciones: List<String>,
    val correcta: Int,
    override val explicacion: String = "",
    override val semana: Int? = null,
    override val sesion: Int? = null,
    override val area: String? = null,
) : Pregunta() {
    override fun conSemana(semana: Int) = copy(semana = this.semana ?: semana)
}

@Serializable
@SerialName("vf")
data class VerdaderoFalso(
    override val id: String,
    override val enunciado: String,
    val respuesta: Boolean,
    override val explicacion: String = "",
    override val semana: Int? = null,
    override val sesion: Int? = null,
    override val area: String? = null,
) : Pregunta() {
    override fun conSemana(semana: Int) = copy(semana = this.semana ?: semana)
}

@Serializable
@SerialName("numerica")
data class Numerica(
    override val id: String,
    override val enunciado: String,
    val respuesta: Double,
    /** Margen aceptado: absoluto, o fracción de la respuesta si [relativa]. */
    val tolerancia: Double,
    val relativa: Boolean = false,
    val unidad: String = "",
    override val explicacion: String = "",
    override val semana: Int? = null,
    override val sesion: Int? = null,
    override val area: String? = null,
) : Pregunta() {
    override fun conSemana(semana: Int) = copy(semana = this.semana ?: semana)
}

@Serializable
@SerialName("relacionar")
data class Relacionar(
    override val id: String,
    override val enunciado: String,
    /** Cada par es [concepto, definición]. */
    val pares: List<List<String>>,
    override val explicacion: String = "",
    override val semana: Int? = null,
    override val sesion: Int? = null,
    override val area: String? = null,
) : Pregunta() {
    override fun conSemana(semana: Int) = copy(semana = this.semana ?: semana)
}

/** Contenido de `assets/ejercicios/semana_NN.json`. */
@Serializable
data class BancoSemana(
    val semana: Int,
    val preguntas: List<Pregunta>,
)

/** Contenido de `assets/ejercicios/amib/banco.json`. */
@Serializable
data class BancoAmib(
    val areas: List<AreaAmib>,
    val preguntas: List<Pregunta>,
)

@Serializable
data class AreaAmib(
    val id: String,
    val nombre: String,
    /** "si", "parcial" o "no": qué tanto lo cubre el curso (ver nivel_05/temario). */
    val cobertura: String,
    val semanas: List<Int> = emptyList(),
    val descripcion: String = "",
)

/** Contenido de `assets/ejercicios/amib/simulacro.json`. */
@Serializable
data class ConfigSimulacro(
    val minutos: Int,
    /** Porcentaje mínimo para aprobar (referencial). */
    val aprobatorio: Int,
    /** Preguntas que se sacan de cada área. */
    val porArea: Map<String, Int>,
    val nota: String = "",
) {
    val total: Int get() = porArea.values.sum()
}
