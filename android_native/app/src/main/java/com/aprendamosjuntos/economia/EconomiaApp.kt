package com.aprendamosjuntos.economia

import android.app.Application
import com.aprendamosjuntos.economia.data.prefs.ProgressStore
import com.aprendamosjuntos.economia.data.repo.Contenido
import com.aprendamosjuntos.economia.data.repo.LocalRepository
import com.aprendamosjuntos.economia.data.repo.Repository
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

/**
 * Service locator a mano, como en la app de japonés: dos dependencias
 * compartidas no justifican Hilt.
 */
class EconomiaApp : Application() {
    lateinit var repository: Repository
        private set

    @Volatile
    private var contenido: Contenido? = null

    override fun onCreate() {
        super.onCreate()
        repository = LocalRepository(ProgressStore(this))
    }

    /** Lee el curso y los bancos de ejercicios de assets una sola vez. */
    suspend fun contenido(): Contenido = contenido ?: withContext(Dispatchers.IO) {
        Contenido.cargar { ruta -> assets.open(ruta) }
    }.also { contenido = it }
}
