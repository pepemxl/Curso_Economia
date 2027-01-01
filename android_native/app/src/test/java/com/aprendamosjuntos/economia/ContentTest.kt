package com.aprendamosjuntos.economia

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/**
 * El material exportado por `src/app/exportar_contenido.py` está completo y
 * todos sus enlaces apuntan a archivos que viajan en el APK.
 */
class ContentTest {

    private val curso = Assets.contenido.curso
    private val dirCurso = File(Assets.raiz, "curso")

    @Test
    fun `el curso tiene 4 niveles de 10 semanas con 4 sesiones cada una`() {
        val conSemanas = curso.niveles.filter { it.semanas.isNotEmpty() }
        assertEquals(4, conSemanas.size)
        conSemanas.forEach { assertEquals("Nivel ${it.numero}", 10, it.semanas.size) }
        assertEquals((1..40).toList(), curso.semanas.map { it.numero })
        curso.semanas.forEach { assertEquals("Semana ${it.numero}", 4, it.sesiones.size) }
        assertEquals(160, curso.sesiones.size)
    }

    @Test
    fun `el nivel 5 trae la guia de certificacion`() {
        val nivel5 = curso.niveles.first { it.numero == 5 }
        assertEquals(listOf("nivel_05/index", "nivel_05/temario", "nivel_05/plan_estudio"), nivel5.paginas.map { it.id })
    }

    @Test
    fun `cada pagina tiene su html en assets`() {
        curso.paginas.forEach { p ->
            assertTrue("Falta ${p.html}", File(dirCurso, p.html).isFile)
            assertEquals(p.id + ".html", p.html)
        }
    }

    @Test
    fun `los enlaces internos y las figuras resuelven`() {
        val href = Regex("""(?:href|src)="([^"#:]+)(?:#[^"]*)?"""")
        curso.paginas.forEach { p ->
            val archivo = File(dirCurso, p.html)
            href.findAll(archivo.readText()).forEach { m ->
                val ruta = m.groupValues[1]
                val destino = if (ruta.startsWith("/")) File(Assets.raiz.parentFile, ruta) else File(archivo.parentFile, ruta)
                assertTrue("${p.id}: enlace roto $ruta", destino.canonicalFile.exists())
            }
        }
    }

    @Test
    fun `las librerias web viajan en el apk`() {
        listOf("web/katex/katex.min.js", "web/katex/katex.min.css", "web/mermaid/mermaid.min.js", "web/leccion.js", "web/leccion.css")
            .forEach { assertTrue("Falta $it", File(Assets.raiz, it).isFile) }
    }

    @Test
    fun `vecinas recorre las sesiones en orden`() {
        val (antes, despues) = curso.vecinas("nivel_01/semana_01/session_04")
        assertEquals("nivel_01/semana_01/session_03", antes?.id)
        assertEquals("nivel_01/semana_02/session_01", despues?.id)
        assertEquals(null, curso.vecinas("nivel_01/semana_01/session_01").first)
        assertNotNull(curso.semanaDe("nivel_04/semana_40/session_04"))
    }
}
