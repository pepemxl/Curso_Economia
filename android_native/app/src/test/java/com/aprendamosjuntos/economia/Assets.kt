package com.aprendamosjuntos.economia

import com.aprendamosjuntos.economia.data.repo.Contenido
import java.io.File

/**
 * Las pruebas JVM corren con el módulo `app` como directorio de trabajo, así
 * que leen los assets reales del APK desde `src/main/assets`.
 */
object Assets {
    val raiz = File("src/main/assets")

    val contenido: Contenido by lazy { Contenido.cargar { ruta -> File(raiz, ruta).inputStream() } }
}
