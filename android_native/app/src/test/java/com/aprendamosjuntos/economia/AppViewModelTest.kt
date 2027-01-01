package com.aprendamosjuntos.economia

import com.aprendamosjuntos.economia.data.model.Numerica
import com.aprendamosjuntos.economia.data.model.Opcion
import com.aprendamosjuntos.economia.data.model.Pregunta
import com.aprendamosjuntos.economia.data.model.Progreso
import com.aprendamosjuntos.economia.data.model.Relacionar
import com.aprendamosjuntos.economia.data.model.TipoCuestionario
import com.aprendamosjuntos.economia.data.model.VerdaderoFalso
import com.aprendamosjuntos.economia.data.repo.Repository
import com.aprendamosjuntos.economia.domain.Calificador
import com.aprendamosjuntos.economia.domain.Cuestionario
import com.aprendamosjuntos.economia.domain.Respuesta
import com.aprendamosjuntos.economia.ui.AppViewModel
import com.aprendamosjuntos.economia.ui.Destino
import com.aprendamosjuntos.economia.ui.Tab
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.test.StandardTestDispatcher
import kotlinx.coroutines.test.advanceTimeBy
import kotlinx.coroutines.test.advanceUntilIdle
import kotlinx.coroutines.test.resetMain
import kotlinx.coroutines.test.runTest
import kotlinx.coroutines.test.setMain
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import kotlin.random.Random

/** Almacén en memoria que recuerda el último guardado. */
private class FakeRepository(inicial: Progreso = Progreso()) : Repository {
    override val progreso = MutableStateFlow(inicial)
    var guardados = 0
    override suspend fun save(progreso: Progreso) {
        guardados++
        this.progreso.value = progreso
    }
}

@OptIn(ExperimentalCoroutinesApi::class)
class AppViewModelTest {

    private val dispatcher = StandardTestDispatcher()
    private var reloj = 1_000_000L

    @Before
    fun setUp() = Dispatchers.setMain(dispatcher)

    @After
    fun tearDown() = Dispatchers.resetMain()

    private fun vm(repo: Repository = FakeRepository()) =
        AppViewModel(repo, { Assets.contenido }, ahora = { reloj }, hoy = { "2026-10-09" }, rnd = Random(1))

    private fun opcion(id: String, correcta: Int = 0) =
        Opcion(id = id, enunciado = "?", opciones = listOf("a", "b"), correcta = correcta, semana = 1)

    @Test
    fun `arranca cargando y luego muestra el curso`() = runTest(dispatcher) {
        val vm = vm()
        assertTrue(vm.state.value.cargando)
        advanceUntilIdle()
        assertFalse(vm.state.value.cargando)
        assertEquals(Tab.CURSO, vm.state.value.tab)
    }

    @Test
    fun `abrir una leccion recuerda la ultima pagina y marcarla leida se guarda`() = runTest(dispatcher) {
        val repo = FakeRepository()
        val vm = vm(repo)
        advanceUntilIdle()
        vm.abrirLeccion("nivel_01/semana_01/session_02")
        vm.marcarLeida("nivel_01/semana_01/session_02")
        advanceUntilIdle()
        assertEquals("nivel_01/semana_01/session_02", repo.progreso.value.ultimaPagina)
        assertTrue("nivel_01/semana_01/session_02" in repo.progreso.value.leidas)
        assertEquals(1, vm.state.value.leidasDeSemana(1))
    }

    @Test
    fun `una leccion reemplaza a otra en la pila`() = runTest(dispatcher) {
        val vm = vm()
        advanceUntilIdle()
        vm.abrir(Destino.Nivel(1))
        vm.abrirLeccion("nivel_01/semana_01/session_01")
        vm.abrirLeccion("nivel_01/semana_01/session_02")
        assertEquals(listOf(Destino.Nivel(1), Destino.Leccion("nivel_01/semana_01/session_02")), vm.state.value.pila)
        assertTrue(vm.atras())
        assertTrue(vm.atras())
        assertFalse(vm.atras())
    }

    @Test
    fun `una pagina inexistente no se abre`() = runTest(dispatcher) {
        val vm = vm()
        advanceUntilIdle()
        vm.abrirLeccion("no/existe")
        assertTrue(vm.state.value.pila.isEmpty())
        assertTrue(vm.state.value.mensaje != null)
    }

    @Test
    fun `terminar un cuestionario guarda intento, mejor puntaje y fallos`() = runTest(dispatcher) {
        val repo = FakeRepository()
        val vm = vm(repo)
        advanceUntilIdle()
        vm.iniciar(Cuestionario(TipoCuestionario.SEMANA, "semana:1", "Prueba", listOf(opcion("a"), opcion("b"), opcion("c"), opcion("d"))))
        // Tres bien y una mal.
        listOf(0, 0, 1, 0).forEach { i ->
            vm.responder(Respuesta.Indice(i))
            vm.comprobar()
            vm.siguiente()
        }
        advanceUntilIdle()
        val r = vm.state.value.resultado!!
        assertEquals(3, r.intento.correctas)
        assertEquals(75, r.intento.porcentaje)
        assertEquals(Destino.Resultado, vm.state.value.destino)
        assertNull(vm.state.value.quiz)
        assertEquals(75, repo.progreso.value.mejores["semana:1"])
        assertEquals(setOf("c"), repo.progreso.value.fallos)
        assertEquals(1, repo.progreso.value.intentos.size)
    }

    @Test
    fun `el mejor puntaje no baja y acertar quita el fallo`() = runTest(dispatcher) {
        val repo = FakeRepository(Progreso(mejores = mapOf("semana:1" to 90), fallos = setOf("a")))
        val vm = vm(repo)
        advanceUntilIdle()
        vm.iniciar(Cuestionario(TipoCuestionario.SEMANA, "semana:1", "Prueba", listOf(opcion("a"), opcion("b"))))
        vm.responder(Respuesta.Indice(0)); vm.comprobar(); vm.siguiente()
        vm.responder(Respuesta.Indice(1)); vm.comprobar(); vm.siguiente()
        advanceUntilIdle()
        assertEquals(90, repo.progreso.value.mejores["semana:1"])
        assertEquals(setOf("b"), repo.progreso.value.fallos)
        assertEquals(90, vm.state.value.resultado!!.mejorAnterior)
    }

    @Test
    fun `en modo examen no se comprueba hasta el final y se puede saltar`() = runTest(dispatcher) {
        val vm = vm()
        advanceUntilIdle()
        vm.iniciar(Cuestionario(TipoCuestionario.NIVEL, "nivel:1", "Examen", listOf(opcion("a"), opcion("b")), modoExamen = true))
        vm.responder(Respuesta.Indice(0))
        vm.comprobar()
        assertFalse(vm.state.value.quiz!!.comprobada)
        vm.irAPregunta(1)
        assertEquals(1, vm.state.value.quiz!!.indice)
        vm.irAPregunta(0)
        vm.responder(Respuesta.Indice(1)) // cambia de opinión
        reloj += 90_000
        vm.terminar()
        val r = vm.state.value.resultado!!
        assertEquals(0, r.intento.correctas)
        assertEquals(90, r.intento.segundos)
        assertEquals(setOf("semana:1"), r.intento.desglose.keys)
    }

    @Test
    fun `una vez comprobada en practica la respuesta no cambia`() = runTest(dispatcher) {
        val vm = vm()
        advanceUntilIdle()
        vm.iniciar(Cuestionario(TipoCuestionario.SEMANA, "semana:1", "P", listOf(opcion("a"))))
        vm.responder(Respuesta.Indice(1))
        vm.comprobar()
        vm.responder(Respuesta.Indice(0))
        assertEquals(Respuesta.Indice(1), vm.state.value.quiz!!.respuesta)
    }

    @Test
    fun `el simulacro desglosa por area y repetir arma uno nuevo`() = runTest(dispatcher) {
        val vm = vm()
        advanceUntilIdle()
        vm.simulacro()
        val q = vm.state.value.quiz!!
        assertTrue(q.cuestionario.modoExamen)
        // Contesta bien todo.
        q.cuestionario.preguntas.forEachIndexed { i, p ->
            vm.irAPregunta(i)
            vm.responder(respuestaCorrecta(p))
        }
        vm.terminar()
        val r = vm.state.value.resultado!!
        assertEquals(100, r.intento.porcentaje)
        assertEquals(Assets.contenido.simulacro.porArea.keys, r.intento.desglose.keys)
        vm.repetir()
        assertEquals(Destino.Quiz, vm.state.value.destino)
        assertNull(vm.state.value.resultado)
    }

    @Test
    fun `repasar fallos sin fallos avisa`() = runTest(dispatcher) {
        val vm = vm()
        advanceUntilIdle()
        vm.repasarFallos()
        assertNull(vm.state.value.quiz)
        assertTrue(vm.state.value.mensaje!!.contains("errores"))
    }

    @Test
    fun `cambiar de pestana cierra todo lo apilado`() = runTest(dispatcher) {
        val vm = vm()
        advanceUntilIdle()
        vm.practicarSemana(3)
        assertEquals(Destino.Quiz, vm.state.value.destino)
        vm.setTab(Tab.PROGRESO)
        assertTrue(vm.state.value.pila.isEmpty())
        assertNull(vm.state.value.quiz)
    }

    @Test
    fun `los guardados se agrupan y flush fuerza el ultimo`() = runTest(dispatcher) {
        val repo = FakeRepository()
        val vm = vm(repo)
        advanceUntilIdle()
        vm.marcarLeida("a")
        vm.marcarLeida("b")
        advanceTimeBy(100)
        assertEquals(0, repo.guardados)
        vm.flush()
        advanceUntilIdle()
        assertEquals(setOf("a", "b"), repo.progreso.value.leidas)
        assertEquals(1, repo.guardados)
    }

    @Test
    fun `reiniciar conserva el tamano de texto`() = runTest(dispatcher) {
        val repo = FakeRepository(Progreso(leidas = setOf("x"), tamanoTexto = 130))
        val vm = vm(repo)
        advanceUntilIdle()
        vm.reiniciarProgreso()
        advanceUntilIdle()
        assertEquals(Progreso(tamanoTexto = 130), repo.progreso.value)
    }

    private fun respuestaCorrecta(p: Pregunta): Respuesta = when (p) {
        is Opcion -> Respuesta.Indice(p.correcta)
        is VerdaderoFalso -> Respuesta.Booleano(p.respuesta)
        is Numerica -> Respuesta.Texto(Calificador.formatear(p.respuesta).replace(",", ""))
        is Relacionar -> Respuesta.Pares(p.pares.indices.associateWith { it })
    }
}
