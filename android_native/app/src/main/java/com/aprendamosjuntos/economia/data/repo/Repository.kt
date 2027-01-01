package com.aprendamosjuntos.economia.data.repo

import com.aprendamosjuntos.economia.data.model.Progreso
import com.aprendamosjuntos.economia.data.prefs.ProgressStore
import kotlinx.coroutines.flow.Flow

/**
 * Única puerta al progreso guardado. Es interfaz para que las pruebas del
 * ViewModel usen un almacén de mentira en lugar de DataStore.
 */
interface Repository {
    val progreso: Flow<Progreso>
    suspend fun save(progreso: Progreso)
}

/** La implementación real: DataStore en el teléfono. */
class LocalRepository(private val store: ProgressStore) : Repository {
    override val progreso: Flow<Progreso> = store.progreso
    override suspend fun save(progreso: Progreso) = store.save(progreso)
}
