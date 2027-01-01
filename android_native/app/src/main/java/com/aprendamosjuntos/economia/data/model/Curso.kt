package com.aprendamosjuntos.economia.data.model

import kotlinx.serialization.Serializable

/**
 * Árbol del curso tal como lo escribe `src/app/exportar_contenido.py` en
 * `assets/curso/course.json`. Los títulos salen del `nav` de mkdocs.yml.
 */
@Serializable
data class Curso(
    val niveles: List<Nivel>,
    val extras: List<Pagina> = emptyList(),
) {
    val semanas: List<Semana> by lazy { niveles.flatMap { it.semanas } }

    val sesiones: List<Pagina> by lazy { semanas.flatMap { it.sesiones } }

    /** Todas las páginas: inicio, sesiones y páginas sueltas de cada nivel. */
    val paginas: List<Pagina> by lazy { extras + niveles.flatMap { n -> n.paginas + n.semanas.flatMap { it.sesiones } } }

    fun pagina(id: String): Pagina? = paginas.firstOrNull { it.id == id }

    fun semana(numero: Int): Semana? = semanas.firstOrNull { it.numero == numero }

    fun nivelDeSemana(numero: Int): Nivel? = niveles.firstOrNull { n -> n.semanas.any { it.numero == numero } }

    /** Semana a la que pertenece una sesión, o null si es una página suelta. */
    fun semanaDe(paginaId: String): Semana? = semanas.firstOrNull { s -> s.sesiones.any { it.id == paginaId } }

    /** Id de la sesión `sesion` (1–4) de la semana `semana`. */
    fun sesionId(semana: Int, sesion: Int = 1): String? = semana(semana)?.sesiones?.getOrNull(sesion - 1)?.id

    /** La sesión anterior y la siguiente en el orden del curso. */
    fun vecinas(paginaId: String): Pair<Pagina?, Pagina?> {
        val i = sesiones.indexOfFirst { it.id == paginaId }
        if (i < 0) return null to null
        return sesiones.getOrNull(i - 1) to sesiones.getOrNull(i + 1)
    }
}

@Serializable
data class Nivel(
    val numero: Int,
    val titulo: String,
    val semanas: List<Semana> = emptyList(),
    /** Páginas sueltas del nivel (el Nivel 5 sólo tiene éstas). */
    val paginas: List<Pagina> = emptyList(),
)

@Serializable
data class Semana(
    val numero: Int,
    val titulo: String,
    val sesiones: List<Pagina>,
)

@Serializable
data class Pagina(
    val id: String,
    val titulo: String,
    val html: String,
    val numero: Int = 0,
    /** formulas, figuras, diagramas, excel, solucion. */
    val rasgos: List<String> = emptyList(),
)
