package com.aprendamosjuntos.economia.data.prefs

import android.content.Context
import android.util.Log
import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import com.aprendamosjuntos.economia.data.model.Progreso
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map
import kotlinx.serialization.json.Json

private val Context.dataStore: DataStore<Preferences> by preferencesDataStore(name = "economia")

/**
 * Persistencia local: un solo JSON con todo el [Progreso].
 *
 * `ignoreUnknownKeys` + valores por omisión en todos los campos hacen segura
 * una actualización: un JSON viejo al que le falten campos nuevos se lee
 * igual, y uno nuevo leído por una versión vieja ignora lo que no conoce.
 */
class ProgressStore(private val context: Context) {

    private val json = Json {
        ignoreUnknownKeys = true
        encodeDefaults = true
    }

    private object Keys {
        val PROGRESO = stringPreferencesKey("progreso_json")
    }

    val progreso: Flow<Progreso> = context.dataStore.data.map { prefs ->
        val raw = prefs[Keys.PROGRESO] ?: return@map Progreso()
        try {
            json.decodeFromString<Progreso>(raw)
        } catch (e: Exception) {
            // Un JSON corrupto no debe dejar la app sin arrancar.
            Log.w("ProgressStore", "Progreso ilegible, se reinicia", e)
            Progreso()
        }
    }

    suspend fun save(progreso: Progreso) {
        val raw = json.encodeToString(Progreso.serializer(), progreso)
        context.dataStore.edit { it[Keys.PROGRESO] = raw }
    }
}
