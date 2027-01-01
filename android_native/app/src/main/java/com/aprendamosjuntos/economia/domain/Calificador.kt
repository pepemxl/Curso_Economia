package com.aprendamosjuntos.economia.domain

import com.aprendamosjuntos.economia.data.model.Numerica
import com.aprendamosjuntos.economia.data.model.Opcion
import com.aprendamosjuntos.economia.data.model.Pregunta
import com.aprendamosjuntos.economia.data.model.Relacionar
import com.aprendamosjuntos.economia.data.model.VerdaderoFalso
import kotlin.math.abs

/** Lo que contestó el alumno. */
sealed interface Respuesta {
    data class Indice(val i: Int) : Respuesta
    data class Booleano(val valor: Boolean) : Respuesta
    data class Texto(val texto: String) : Respuesta

    /** Para relacionar: índice del concepto → índice de la definición elegida. */
    data class Pares(val eleccion: Map<Int, Int>) : Respuesta
}

/**
 * Califica sin estado, para poder probarlo sin Android.
 *
 * Relacionar cuenta como correcta sólo si todos los pares están bien; el
 * desglose de cuáles fallaron lo muestra la pantalla.
 */
object Calificador {

    fun esCorrecta(p: Pregunta, r: Respuesta?): Boolean = when (p) {
        is Opcion -> r is Respuesta.Indice && r.i == p.correcta
        is VerdaderoFalso -> r is Respuesta.Booleano && r.valor == p.respuesta
        is Numerica -> r is Respuesta.Texto && numeroCorrecto(p, r.texto)
        is Relacionar -> r is Respuesta.Pares && p.pares.indices.all { r.eleccion[it] == it }
    }

    fun numeroCorrecto(p: Numerica, texto: String): Boolean {
        val margen = if (p.relativa) abs(p.respuesta) * p.tolerancia else p.tolerancia
        // Con separadores ambiguos ("1,250") se acepta si cualquiera de las
        // lecturas razonables cae dentro del margen.
        return lecturas(texto).any { abs(it - p.respuesta) <= margen + 1e-9 }
    }

    /**
     * Interpreta un número escrito a mano: admite "$", "%", espacios, signo,
     * punto o coma decimal y separadores de miles con cualquiera de los dos.
     */
    fun lecturas(texto: String): Set<Double> {
        var t = texto.trim()
            .replace("−", "-")
            .replace(Regex("[\\s$%€]"), "")
        if (t.isEmpty()) return emptySet()
        val negativo = t.startsWith("-")
        t = t.removePrefix("-").removePrefix("+")
        if (!Regex("[0-9.,]+").matches(t) || !t.any { it.isDigit() }) return emptySet()

        val candidatos = mutableSetOf<String>()
        val comas = t.count { it == ',' }
        val puntos = t.count { it == '.' }
        when {
            comas == 0 && puntos <= 1 -> candidatos += t
            comas == 0 -> candidatos += t.replace(".", "") // 1.234.567
            puntos == 0 && comas == 1 -> {
                candidatos += t.replace(',', '.') // 12,5
                if (Regex("\\d{1,3},\\d{3}").matches(t)) candidatos += t.replace(",", "") // 1,250
            }
            puntos == 0 -> candidatos += t.replace(",", "") // 1,234,567
            t.lastIndexOf(',') > t.lastIndexOf('.') -> candidatos += t.replace(".", "").replace(',', '.') // 1.234,5
            else -> candidatos += t.replace(",", "") // 1,234.5
        }
        return candidatos.mapNotNull { it.toDoubleOrNull() }.map { if (negativo) -it else it }.toSet()
    }

    /** Texto de la respuesta correcta, para mostrarla después de fallar. */
    fun respuestaCorrecta(p: Pregunta): String = when (p) {
        is Opcion -> p.opciones[p.correcta]
        is VerdaderoFalso -> if (p.respuesta) "Verdadero" else "Falso"
        is Numerica -> formatear(p.respuesta) + if (p.unidad.isNotBlank()) " ${p.unidad}" else ""
        is Relacionar -> p.pares.joinToString("\n") { "${it[0]} → ${it[1]}" }
    }

    fun formatear(x: Double): String {
        val redondo = Math.round(x * 10000) / 10000.0
        val texto = if (redondo == Math.floor(redondo) && abs(redondo) < 1e15) {
            "%,d".format(java.util.Locale.US, redondo.toLong())
        } else {
            "%,.4f".format(java.util.Locale.US, redondo).trimEnd('0').trimEnd('.')
        }
        return texto
    }
}
