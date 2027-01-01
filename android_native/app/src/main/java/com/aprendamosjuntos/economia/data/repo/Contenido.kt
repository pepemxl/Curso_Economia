package com.aprendamosjuntos.economia.data.repo

import com.aprendamosjuntos.economia.data.model.BancoAmib
import com.aprendamosjuntos.economia.data.model.BancoSemana
import com.aprendamosjuntos.economia.data.model.ConfigSimulacro
import com.aprendamosjuntos.economia.data.model.Curso
import com.aprendamosjuntos.economia.data.model.Pregunta
import kotlinx.serialization.json.Json
import java.io.InputStream

/**
 * Todo el material de solo lectura: el árbol del curso y los bancos de
 * preguntas. Se arma una vez al arrancar y no cambia.
 */
data class Contenido(
    val curso: Curso,
    /** Preguntas por número de semana (1–40). */
    val bancos: Map<Int, List<Pregunta>>,
    val amib: BancoAmib,
    val simulacro: ConfigSimulacro,
) {
    /** Busca una pregunta por id en todos los bancos. */
    val porId: Map<String, Pregunta> by lazy {
        (bancos.values.flatten() + amib.preguntas).associateBy { it.id }
    }

    /** Página de la lección que explica una pregunta, si se sabe. */
    fun paginaDe(p: Pregunta): String? = p.semana?.let { curso.sesionId(it, p.sesion ?: 1) }

    companion object {
        val json = Json {
            ignoreUnknownKeys = true
            classDiscriminator = "tipo"
        }

        /**
         * Lee el contenido con [abrir], que recibe rutas relativas a assets/.
         * La app le pasa `AssetManager.open`; las pruebas, archivos de
         * `src/main/assets`. Cada semana del curso debe tener su banco.
         */
        fun cargar(abrir: (String) -> InputStream): Contenido {
            fun texto(ruta: String) = abrir(ruta).use { it.readBytes().toString(Charsets.UTF_8) }

            val curso = json.decodeFromString<Curso>(texto("curso/course.json"))
            val bancos = curso.semanas.associate { s ->
                val banco = json.decodeFromString<BancoSemana>(texto("ejercicios/semana_%02d.json".format(s.numero)))
                s.numero to banco.preguntas.map { it.conSemana(banco.semana) }
            }
            val amib = json.decodeFromString<BancoAmib>(texto("ejercicios/amib/banco.json"))
            val simulacro = json.decodeFromString<ConfigSimulacro>(texto("ejercicios/amib/simulacro.json"))
            return Contenido(curso, bancos, amib, simulacro)
        }
    }
}
