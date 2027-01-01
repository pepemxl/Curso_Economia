package com.aprendamosjuntos.economia.ui

import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.viewModelScope
import com.aprendamosjuntos.economia.data.model.Intento
import com.aprendamosjuntos.economia.data.model.Pregunta
import com.aprendamosjuntos.economia.data.model.Progreso
import com.aprendamosjuntos.economia.data.model.Puntaje
import com.aprendamosjuntos.economia.data.model.TipoCuestionario
import com.aprendamosjuntos.economia.data.repo.Contenido
import com.aprendamosjuntos.economia.data.repo.Repository
import com.aprendamosjuntos.economia.domain.Calificador
import com.aprendamosjuntos.economia.domain.Cuestionario
import com.aprendamosjuntos.economia.domain.Examenes
import com.aprendamosjuntos.economia.domain.Respuesta
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.launch
import java.time.LocalDate
import kotlin.random.Random

enum class Tab { CURSO, PRACTICA, CERTIFICACION, PROGRESO }

/** Pantallas que se apilan encima de la pestaña actual. */
sealed interface Destino {
    data class Nivel(val numero: Int) : Destino
    data class Semana(val numero: Int) : Destino
    data class Leccion(val paginaId: String) : Destino
    data object Quiz : Destino
    data object Resultado : Destino
}

/** Un cuestionario a medio resolver. */
data class QuizEnCurso(
    val cuestionario: Cuestionario,
    val indice: Int = 0,
    val respuestas: List<Respuesta?> = List(cuestionario.preguntas.size) { null },
    /** En práctica: la pregunta actual ya se comprobó y se ve la explicación. */
    val comprobada: Boolean = false,
    val inicioMs: Long,
) {
    val pregunta: Pregunta get() = cuestionario.preguntas[indice]
    val respuesta: Respuesta? get() = respuestas[indice]
    val esUltima: Boolean get() = indice == cuestionario.preguntas.lastIndex
    val contestadas: Int get() = respuestas.count { it != null }
}

/** Lo que muestra la pantalla de resultados. */
data class ResultadoQuiz(
    val intento: Intento,
    val cuestionario: Cuestionario,
    val respuestas: List<Respuesta?>,
    /** Mejor puntaje previo de este cuestionario, si había. */
    val mejorAnterior: Int?,
) {
    fun correcta(i: Int): Boolean = Calificador.esCorrecta(cuestionario.preguntas[i], respuestas[i])
}

data class UiState(
    val cargando: Boolean = true,
    val progreso: Progreso = Progreso(),
    val contenido: Contenido? = null,
    val tab: Tab = Tab.CURSO,
    val pila: List<Destino> = emptyList(),
    val quiz: QuizEnCurso? = null,
    val resultado: ResultadoQuiz? = null,
    val mensaje: String? = null,
) {
    val destino: Destino? get() = pila.lastOrNull()

    fun leida(paginaId: String) = paginaId in progreso.leidas

    /** Sesiones leídas de una semana (0–4). */
    fun leidasDeSemana(numero: Int): Int =
        contenido?.curso?.semana(numero)?.sesiones?.count { leida(it.id) } ?: 0

    fun mejor(clave: String): Int? = progreso.mejores[clave]
}

class AppViewModel(
    private val repo: Repository,
    private val cargarContenido: suspend () -> Contenido,
    private val ahora: () -> Long = System::currentTimeMillis,
    private val hoy: () -> String = { LocalDate.now().toString() },
    private val rnd: Random = Random.Default,
) : ViewModel() {

    private val _state = MutableStateFlow(UiState())
    val state: StateFlow<UiState> = _state

    private var saveJob: Job? = null

    init {
        viewModelScope.launch {
            val contenido = cargarContenido()
            val guardado = repo.progreso.first()
            _state.value = _state.value.copy(cargando = false, contenido = contenido, progreso = guardado)
        }
    }

    // -- Persistencia --------------------------------------------------------

    /**
     * Guarda con retardo: terminar un examen toca el progreso varias veces
     * seguidas y no hace falta escribir el JSON en cada una. [flush] fuerza el
     * guardado cuando la app se va a segundo plano.
     */
    private fun update(block: (Progreso) -> Progreso) {
        val next = block(_state.value.progreso)
        _state.value = _state.value.copy(progreso = next)
        saveJob?.cancel()
        saveJob = viewModelScope.launch {
            delay(400)
            repo.save(next)
        }
    }

    fun flush() {
        saveJob?.cancel()
        val now = _state.value.progreso
        viewModelScope.launch { repo.save(now) }
    }

    // -- Navegación ----------------------------------------------------------

    fun setTab(tab: Tab) {
        _state.value = _state.value.copy(tab = tab, pila = emptyList(), quiz = null, resultado = null)
    }

    fun abrir(destino: Destino) {
        _state.value = _state.value.copy(pila = _state.value.pila + destino)
    }

    /** Vuelve una pantalla. Devuelve false si ya no hay a dónde volver. */
    fun atras(): Boolean {
        val s = _state.value
        if (s.pila.isEmpty()) {
            if (s.tab == Tab.CURSO) return false
            setTab(Tab.CURSO)
            return true
        }
        val sale = s.pila.last()
        _state.value = s.copy(
            pila = s.pila.dropLast(1),
            quiz = if (sale == Destino.Quiz) null else s.quiz,
            resultado = if (sale == Destino.Resultado) null else s.resultado,
        )
        return true
    }

    /**
     * Abre una lección. Si ya se está leyendo una, la reemplaza (anterior,
     * siguiente o un enlace interno) para que "atrás" regrese al índice y no
     * recorra cada página visitada.
     */
    fun abrirLeccion(paginaId: String) {
        val s = _state.value
        if (s.contenido?.curso?.pagina(paginaId) == null) {
            mostrarMensaje("No encontré esa página en el curso.")
            return
        }
        val pila = if (s.destino is Destino.Leccion) s.pila.dropLast(1) else s.pila
        _state.value = s.copy(pila = pila + Destino.Leccion(paginaId))
        update { it.copy(ultimaPagina = paginaId) }
    }

    fun marcarLeida(paginaId: String, leida: Boolean = true) = update {
        it.copy(leidas = if (leida) it.leidas + paginaId else it.leidas - paginaId)
    }

    fun setTamanoTexto(porcentaje: Int) = update { it.copy(tamanoTexto = porcentaje.coerceIn(80, 160)) }

    fun mostrarMensaje(texto: String?) {
        _state.value = _state.value.copy(mensaje = texto)
    }

    // -- Cuestionarios -------------------------------------------------------

    fun practicarSemana(numero: Int) = conContenido { iniciar(Examenes.semana(it, numero, rnd)) }

    fun examenNivel(numero: Int) = conContenido { iniciar(Examenes.nivel(it, numero, rnd)) }

    fun practicarArea(areaId: String) = conContenido { iniciar(Examenes.area(it, areaId, rnd)) }

    fun simulacro() = conContenido { iniciar(Examenes.simulacro(it, rnd)) }

    fun repasarFallos() = conContenido { c ->
        if (_state.value.progreso.fallos.isEmpty()) {
            mostrarMensaje("No tienes errores pendientes. ¡Bien!")
        } else {
            iniciar(Examenes.fallos(c, _state.value.progreso.fallos, rnd))
        }
    }

    private inline fun conContenido(block: (Contenido) -> Unit) {
        _state.value.contenido?.let(block)
    }

    fun iniciar(cuestionario: Cuestionario) {
        if (cuestionario.preguntas.isEmpty()) {
            mostrarMensaje("Todavía no hay preguntas para esto.")
            return
        }
        val s = _state.value
        val pila = s.pila.filter { it != Destino.Quiz && it != Destino.Resultado } + Destino.Quiz
        _state.value = s.copy(
            pila = pila,
            quiz = QuizEnCurso(cuestionario, inicioMs = ahora()),
            resultado = null,
        )
    }

    /** Registra la respuesta de la pregunta actual. */
    fun responder(r: Respuesta) {
        val q = _state.value.quiz ?: return
        if (q.comprobada) return
        val respuestas = q.respuestas.toMutableList().also { it[q.indice] = r }
        _state.value = _state.value.copy(quiz = q.copy(respuestas = respuestas))
    }

    /** En práctica, muestra si la respuesta actual es correcta y por qué. */
    fun comprobar() {
        val q = _state.value.quiz ?: return
        if (q.respuesta == null || q.cuestionario.modoExamen) return
        _state.value = _state.value.copy(quiz = q.copy(comprobada = true))
    }

    fun siguiente() {
        val q = _state.value.quiz ?: return
        if (q.esUltima) {
            terminar()
        } else {
            _state.value = _state.value.copy(quiz = q.copy(indice = q.indice + 1, comprobada = false))
        }
    }

    /** Sólo en modo examen: se puede volver a revisar antes de entregar. */
    fun irAPregunta(indice: Int) {
        val q = _state.value.quiz ?: return
        if (!q.cuestionario.modoExamen || indice !in q.cuestionario.preguntas.indices) return
        _state.value = _state.value.copy(quiz = q.copy(indice = indice))
    }

    /** Califica, guarda el intento y muestra los resultados. */
    fun terminar() {
        val s = _state.value
        val q = s.quiz ?: return
        val c = q.cuestionario
        val aciertos = c.preguntas.indices.map { Calificador.esCorrecta(c.preguntas[it], q.respuestas[it]) }

        val desglose = when (c.tipo) {
            TipoCuestionario.SIMULACRO, TipoCuestionario.AREA -> c.preguntas.indices.groupBy { c.preguntas[it].area ?: "" }
            TipoCuestionario.NIVEL -> c.preguntas.indices.groupBy { "semana:${c.preguntas[it].semana}" }
            else -> emptyMap()
        }.mapValues { (_, idx) -> Puntaje(idx.count { aciertos[it] }, idx.size) }

        val intento = Intento(
            tipo = c.tipo,
            clave = c.clave,
            titulo = c.titulo,
            fecha = hoy(),
            correctas = aciertos.count { it },
            total = c.preguntas.size,
            segundos = ((ahora() - q.inicioMs) / 1000).toInt(),
            desglose = desglose,
        )
        val mejorAnterior = s.progreso.mejores[c.clave]

        update { p ->
            val bien = c.preguntas.filterIndexed { i, _ -> aciertos[i] }.map { it.id }
            val mal = c.preguntas.filterIndexed { i, _ -> !aciertos[i] }.map { it.id }
            p.copy(
                intentos = (p.intentos + intento).takeLast(MAX_INTENTOS),
                mejores = p.mejores + (c.clave to maxOf(mejorAnterior ?: 0, intento.porcentaje)),
                fallos = p.fallos - bien.toSet() + mal,
            )
        }

        val pila = _state.value.pila.filter { it != Destino.Quiz } + Destino.Resultado
        _state.value = _state.value.copy(
            pila = pila,
            quiz = null,
            resultado = ResultadoQuiz(intento, c, q.respuestas, mejorAnterior),
        )
    }

    /** Reinicia el mismo tipo de cuestionario con preguntas nuevas. */
    fun repetir() {
        val r = _state.value.resultado ?: return
        val clave = r.cuestionario.clave
        when (r.cuestionario.tipo) {
            TipoCuestionario.SEMANA -> practicarSemana(clave.substringAfter(':').toInt())
            TipoCuestionario.NIVEL -> examenNivel(clave.substringAfter(':').toInt())
            TipoCuestionario.AREA -> practicarArea(clave.substringAfter(':'))
            TipoCuestionario.SIMULACRO -> simulacro()
            TipoCuestionario.FALLOS -> repasarFallos()
        }
    }

    fun reiniciarProgreso() {
        update { Progreso(tamanoTexto = it.tamanoTexto) }
        mostrarMensaje("Progreso borrado.")
    }

    class Factory(
        private val repo: Repository,
        private val contenido: suspend () -> Contenido,
    ) : ViewModelProvider.Factory {
        @Suppress("UNCHECKED_CAST")
        override fun <T : ViewModel> create(modelClass: Class<T>): T = AppViewModel(repo, contenido) as T
    }

    companion object {
        /** El historial se recorta para que el JSON no crezca sin fin. */
        const val MAX_INTENTOS = 200
    }
}
