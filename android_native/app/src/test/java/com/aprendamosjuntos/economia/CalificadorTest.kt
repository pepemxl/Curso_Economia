package com.aprendamosjuntos.economia

import com.aprendamosjuntos.economia.data.model.Numerica
import com.aprendamosjuntos.economia.data.model.Opcion
import com.aprendamosjuntos.economia.data.model.Relacionar
import com.aprendamosjuntos.economia.data.model.VerdaderoFalso
import com.aprendamosjuntos.economia.domain.Calificador
import com.aprendamosjuntos.economia.domain.Examenes
import com.aprendamosjuntos.economia.domain.Respuesta
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import kotlin.random.Random

class CalificadorTest {

    private fun numerica(respuesta: Double, tolerancia: Double, relativa: Boolean = false) =
        Numerica(id = "n", enunciado = "?", respuesta = respuesta, tolerancia = tolerancia, relativa = relativa)

    @Test
    fun `lee numeros escritos de muchas formas`() {
        assertEquals(setOf(1234.5), Calificador.lecturas("1,234.5"))
        assertEquals(setOf(1234.5), Calificador.lecturas("1.234,5"))
        assertEquals(setOf(12.5), Calificador.lecturas("12,5"))
        assertEquals(setOf(1234567.0), Calificador.lecturas("1,234,567"))
        assertEquals(setOf(-54.0), Calificador.lecturas("−54"))
        assertEquals(setOf(19.56), Calificador.lecturas(" 19.56 % "))
        assertEquals(setOf(2400.0), Calificador.lecturas("$2400"))
        assertTrue(Calificador.lecturas("abc").isEmpty())
        assertTrue(Calificador.lecturas("").isEmpty())
    }

    @Test
    fun `una coma ambigua acepta las dos lecturas`() {
        assertEquals(setOf(1.25, 1250.0), Calificador.lecturas("1,250"))
        assertTrue(Calificador.numeroCorrecto(numerica(1250.0, 0.5), "1,250"))
        assertTrue(Calificador.numeroCorrecto(numerica(1.25, 0.001), "1,250"))
    }

    @Test
    fun `la tolerancia absoluta y relativa`() {
        val abs = numerica(100.0, 0.5)
        assertTrue(Calificador.numeroCorrecto(abs, "100.4"))
        assertFalse(Calificador.numeroCorrecto(abs, "100.6"))
        val rel = numerica(20_000.0, 0.01, relativa = true)
        assertTrue(Calificador.numeroCorrecto(rel, "20150"))
        assertFalse(Calificador.numeroCorrecto(rel, "20300"))
    }

    @Test
    fun `opcion, verdadero falso y relacionar`() {
        val o = Opcion(id = "o", enunciado = "?", opciones = listOf("a", "b", "c"), correcta = 2)
        assertTrue(Calificador.esCorrecta(o, Respuesta.Indice(2)))
        assertFalse(Calificador.esCorrecta(o, Respuesta.Indice(0)))
        assertFalse(Calificador.esCorrecta(o, null))

        val vf = VerdaderoFalso(id = "v", enunciado = "?", respuesta = false)
        assertTrue(Calificador.esCorrecta(vf, Respuesta.Booleano(false)))
        assertFalse(Calificador.esCorrecta(vf, Respuesta.Indice(0)))

        val r = Relacionar(id = "r", enunciado = "?", pares = listOf(listOf("A", "1"), listOf("B", "2"), listOf("C", "3")))
        assertTrue(Calificador.esCorrecta(r, Respuesta.Pares(mapOf(0 to 0, 1 to 1, 2 to 2))))
        assertFalse(Calificador.esCorrecta(r, Respuesta.Pares(mapOf(0 to 1, 1 to 0, 2 to 2))))
        assertFalse(Calificador.esCorrecta(r, Respuesta.Pares(mapOf(0 to 0, 1 to 1))))
    }

    @Test
    fun `barajar conserva la respuesta correcta`() {
        val o = Opcion(id = "o", enunciado = "?", opciones = listOf("a", "b", "c", "d"), correcta = 1)
        repeat(20) { semilla ->
            val b = Examenes.barajar(o, Random(semilla)) as Opcion
            assertEquals("b", b.opciones[b.correcta])
            assertEquals(o.opciones.toSet(), b.opciones.toSet())
        }
    }

    @Test
    fun `formatea numeros para mostrarlos`() {
        assertEquals("1,234", Calificador.formatear(1234.0))
        assertEquals("19.56", Calificador.formatear(19.56))
        assertEquals("0.6", Calificador.formatear(0.6))
    }

    @Test
    fun `repartir toma de todos los grupos`() {
        val grupos = listOf(listOf(1, 2, 3), listOf(10), listOf(20, 21))
        assertEquals(listOf(1, 10, 20, 2, 21), Examenes.repartir(grupos, 5))
        assertEquals(listOf(1, 10, 20, 2, 21, 3), Examenes.repartir(grupos, 99))
    }

    @Test
    fun `los examenes salen del contenido real`() {
        val c = Assets.contenido
        val rnd = Random(7)

        val nivel = Examenes.nivel(c, 2, rnd)
        assertEquals(Examenes.PREGUNTAS_POR_NIVEL, nivel.preguntas.size)
        assertTrue(nivel.modoExamen)
        // Las 10 semanas del nivel están representadas.
        assertEquals((11..20).toSet(), nivel.preguntas.mapNotNull { it.semana }.toSet())

        val sim = Examenes.simulacro(c, rnd)
        assertEquals(c.simulacro.total, sim.preguntas.size)
        assertEquals(c.simulacro.minutos * 60, sim.limiteSegundos)
        c.simulacro.porArea.forEach { (area, n) -> assertEquals(n, sim.preguntas.count { it.area == area }) }

        val semana = Examenes.semana(c, 1, rnd)
        assertEquals(c.bancos.getValue(1).size, semana.preguntas.size)
        assertFalse(semana.modoExamen)
    }
}
