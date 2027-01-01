package com.aprendamosjuntos.economia.domain

import com.aprendamosjuntos.economia.data.model.Numerica
import com.aprendamosjuntos.economia.data.model.Opcion
import com.aprendamosjuntos.economia.data.model.Pregunta
import com.aprendamosjuntos.economia.data.model.Relacionar
import com.aprendamosjuntos.economia.data.model.TipoCuestionario
import com.aprendamosjuntos.economia.data.model.VerdaderoFalso
import com.aprendamosjuntos.economia.data.repo.Contenido
import kotlin.random.Random

/** Un cuestionario listo para resolver. */
data class Cuestionario(
    val tipo: TipoCuestionario,
    /** Clave estable para guardar el mejor puntaje: "semana:12", "nivel:2", "area:etica"… */
    val clave: String,
    val titulo: String,
    val preguntas: List<Pregunta>,
    /**
     * En modo examen no se dice si cada respuesta fue correcta hasta el final,
     * como en el examen real. En modo práctica se explica cada una al momento.
     */
    val modoExamen: Boolean = false,
    /** Límite de tiempo en segundos (0 = sin límite). */
    val limiteSegundos: Int = 0,
)

/**
 * Arma los cuestionarios a partir de los bancos. Todo recibe un [Random] para
 * que las pruebas puedan fijar la semilla.
 */
object Examenes {

    const val PREGUNTAS_POR_NIVEL = 30

    fun semana(c: Contenido, numero: Int, rnd: Random = Random.Default): Cuestionario {
        val titulo = c.curso.semana(numero)?.titulo ?: ""
        val preguntas = c.bancos[numero].orEmpty()
        // Primero lo conceptual y al final el cálculo y el relacionar, que
        // piden más tiempo; dentro de cada grupo, en orden aleatorio.
        val ordenadas = preguntas.groupBy { orden(it) }.toSortedMap().values.flatMap { it.shuffled(rnd) }
        return Cuestionario(
            tipo = TipoCuestionario.SEMANA,
            clave = "semana:$numero",
            titulo = "Semana $numero · $titulo",
            preguntas = ordenadas.map { barajar(it, rnd) },
        )
    }

    /**
     * Examen de nivel: [PREGUNTAS_POR_NIVEL] preguntas repartidas entre las
     * semanas del nivel, en modo examen.
     */
    fun nivel(c: Contenido, numero: Int, rnd: Random = Random.Default): Cuestionario {
        val nivel = c.curso.niveles.first { it.numero == numero }
        val porSemana = nivel.semanas.map { s -> c.bancos[s.numero].orEmpty().shuffled(rnd) }
        val elegidas = repartir(porSemana, PREGUNTAS_POR_NIVEL)
        return Cuestionario(
            tipo = TipoCuestionario.NIVEL,
            clave = "nivel:$numero",
            titulo = "Examen del Nivel $numero",
            preguntas = elegidas.shuffled(rnd).map { barajar(it, rnd) },
            modoExamen = true,
        )
    }

    /** Práctica de un área del examen de certificación, con explicaciones. */
    fun area(c: Contenido, areaId: String, rnd: Random = Random.Default, maximo: Int = 15): Cuestionario {
        val area = c.amib.areas.first { it.id == areaId }
        val preguntas = c.amib.preguntas.filter { it.area == areaId }.shuffled(rnd).take(maximo)
        return Cuestionario(
            tipo = TipoCuestionario.AREA,
            clave = "area:$areaId",
            titulo = area.nombre,
            preguntas = preguntas.map { barajar(it, rnd) },
        )
    }

    /** Examen de prueba de la certificación: cuotas por área, tiempo y sin ayuda. */
    fun simulacro(c: Contenido, rnd: Random = Random.Default): Cuestionario {
        val cfg = c.simulacro
        val preguntas = cfg.porArea.flatMap { (area, n) ->
            c.amib.preguntas.filter { it.area == area }.shuffled(rnd).take(n)
        }
        return Cuestionario(
            tipo = TipoCuestionario.SIMULACRO,
            clave = "simulacro",
            titulo = "Simulacro de certificación",
            preguntas = preguntas.shuffled(rnd).map { barajar(it, rnd) },
            modoExamen = true,
            limiteSegundos = cfg.minutos * 60,
        )
    }

    /** Vuelve a preguntar lo que se ha fallado, hasta [maximo] preguntas. */
    fun fallos(c: Contenido, ids: Collection<String>, rnd: Random = Random.Default, maximo: Int = 20): Cuestionario {
        val preguntas = ids.mapNotNull { c.porId[it] }.shuffled(rnd).take(maximo)
        return Cuestionario(
            tipo = TipoCuestionario.FALLOS,
            clave = "fallos",
            titulo = "Repasar errores",
            preguntas = preguntas.map { barajar(it, rnd) },
        )
    }

    /**
     * Toma [total] preguntas por turnos de cada grupo, para que ninguna
     * semana quede fuera aunque unas tengan más preguntas que otras.
     */
    fun <T> repartir(grupos: List<List<T>>, total: Int): List<T> {
        val salida = mutableListOf<T>()
        var ronda = 0
        while (salida.size < total && grupos.any { it.size > ronda }) {
            for (g in grupos) {
                if (salida.size >= total) break
                g.getOrNull(ronda)?.let { salida += it }
            }
            ronda++
        }
        return salida
    }

    /** Opción múltiple con las opciones en otro orden; el resto queda igual. */
    fun barajar(p: Pregunta, rnd: Random): Pregunta = when (p) {
        is Opcion -> {
            val orden = p.opciones.indices.shuffled(rnd)
            p.copy(opciones = orden.map { p.opciones[it] }, correcta = orden.indexOf(p.correcta))
        }
        else -> p
    }

    private fun orden(p: Pregunta): Int = when (p) {
        is Opcion -> 0
        is VerdaderoFalso -> 0
        is Numerica -> 1
        is Relacionar -> 2
    }
}
