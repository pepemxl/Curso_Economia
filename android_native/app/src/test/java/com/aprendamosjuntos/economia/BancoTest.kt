package com.aprendamosjuntos.economia

import com.aprendamosjuntos.economia.data.model.Numerica
import com.aprendamosjuntos.economia.data.model.Opcion
import com.aprendamosjuntos.economia.data.model.Pregunta
import com.aprendamosjuntos.economia.data.model.Relacionar
import com.aprendamosjuntos.economia.data.model.VerdaderoFalso
import com.aprendamosjuntos.economia.domain.Calificador
import com.aprendamosjuntos.economia.domain.Respuesta
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.Test

/** Los bancos de preguntas están completos y cada pregunta se puede contestar bien. */
class BancoTest {

    private val c = Assets.contenido
    private val todas: List<Pregunta> = c.bancos.values.flatten() + c.amib.preguntas

    @Test
    fun `cada semana tiene preguntas de todos los tipos`() {
        assertEquals((1..40).toSet(), c.bancos.keys)
        c.bancos.forEach { (semana, preguntas) ->
            assertTrue("Semana $semana: sólo ${preguntas.size} preguntas", preguntas.size >= 10)
            assertTrue("Semana $semana sin opción múltiple", preguntas.any { it is Opcion })
            assertTrue("Semana $semana sin verdadero/falso", preguntas.any { it is VerdaderoFalso })
            assertTrue("Semana $semana sin cálculo", preguntas.count { it is Numerica } >= 2)
            assertTrue("Semana $semana sin relacionar", preguntas.any { it is Relacionar })
            preguntas.forEach { assertEquals(semana, it.semana) }
        }
    }

    @Test
    fun `los ids son unicos`() {
        val repetidos = todas.groupBy { it.id }.filterValues { it.size > 1 }.keys
        assertTrue("Ids repetidos: $repetidos", repetidos.isEmpty())
    }

    @Test
    fun `cada pregunta es coherente y tiene explicacion`() {
        todas.forEach { p ->
            assertTrue("${p.id}: enunciado vacío", p.enunciado.isNotBlank())
            assertTrue("${p.id}: falta la explicación", p.explicacion.isNotBlank())
            when (p) {
                is Opcion -> {
                    assertTrue("${p.id}: pocas opciones", p.opciones.size in 2..5)
                    assertTrue("${p.id}: índice fuera de rango", p.correcta in p.opciones.indices)
                    assertEquals("${p.id}: opciones repetidas", p.opciones.size, p.opciones.toSet().size)
                }
                is Numerica -> assertTrue("${p.id}: tolerancia no positiva", p.tolerancia > 0)
                is Relacionar -> {
                    assertTrue("${p.id}: pocos pares", p.pares.size in 3..6)
                    assertTrue("${p.id}: par mal formado", p.pares.all { it.size == 2 })
                    assertEquals("${p.id}: conceptos repetidos", p.pares.size, p.pares.map { it[0] }.toSet().size)
                    assertEquals("${p.id}: definiciones repetidas", p.pares.size, p.pares.map { it[1] }.toSet().size)
                }
                is VerdaderoFalso -> Unit
            }
        }
    }

    /** Se dibujan con Compose: nada de LaTeX ni de `$` pegado a una letra. */
    @Test
    fun `los textos no llevan LaTeX`() {
        val latex = Regex("""\\[a-zA-Z]+|\$[A-Za-z\\{]""")
        todas.forEach { p ->
            val textos = buildList {
                add(p.enunciado); add(p.explicacion)
                if (p is Opcion) addAll(p.opciones)
                if (p is Relacionar) p.pares.forEach { addAll(it) }
            }
            textos.forEach { assertFalse("${p.id}: parece LaTeX → $it", latex.containsMatchIn(it)) }
        }
    }

    @Test
    fun `la respuesta correcta de cada pregunta se califica como correcta`() {
        todas.forEach { p ->
            val r = when (p) {
                is Opcion -> Respuesta.Indice(p.correcta)
                is VerdaderoFalso -> Respuesta.Booleano(p.respuesta)
                is Numerica -> Respuesta.Texto(Calificador.formatear(p.respuesta))
                is Relacionar -> Respuesta.Pares(p.pares.indices.associateWith { it })
            }
            assertTrue("${p.id} no acepta su propia respuesta", Calificador.esCorrecta(p, r))
        }
    }

    @Test
    fun `las referencias a lecciones existen`() {
        todas.forEach { p ->
            p.semana?.let { s ->
                assertNotNull("${p.id}: semana $s no existe", c.curso.semana(s))
                assertNotNull("${p.id}: sesión ${p.sesion} no existe", c.paginaDe(p))
            }
        }
    }

    @Test
    fun `el banco AMIB alcanza para el simulacro`() {
        val areas = c.amib.areas.map { it.id }.toSet()
        assertEquals(10, areas.size)
        assertEquals(areas, c.simulacro.porArea.keys)
        c.amib.preguntas.forEach { assertTrue("${it.id}: área desconocida ${it.area}", it.area in areas) }
        c.simulacro.porArea.forEach { (area, n) ->
            val disponibles = c.amib.preguntas.count { it.area == area }
            assertTrue("Área $area: $disponibles preguntas para una cuota de $n", disponibles >= n + 5)
        }
        assertTrue(c.simulacro.aprobatorio in 1..100)
    }
}
