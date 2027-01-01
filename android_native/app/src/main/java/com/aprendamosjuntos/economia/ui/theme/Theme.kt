package com.aprendamosjuntos.economia.ui.theme

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.ReadOnlyComposable
import androidx.compose.ui.graphics.Color

/**
 * Paleta sobria, derivada de la de las figuras del curso
 * (`src/estilo_figuras.py`): azul de la demanda, verde del equilibrio,
 * rojo de la oferta para los errores.
 */
object Eco {
    val Azul = Color(0xFF1F5FA8)
    val AzulClaro = Color(0xFF7FB2F0)
    val Verde = Color(0xFF2E7D32)
    val VerdeClaro = Color(0xFF66BB6A)
    val Rojo = Color(0xFFD32F2F)
    val RojoClaro = Color(0xFFF87171)
    val Naranja = Color(0xFFE07B00)
    val Morado = Color(0xFF7E57C2)
}

private val Claro = lightColorScheme(
    primary = Eco.Azul,
    onPrimary = Color.White,
    primaryContainer = Color(0xFFD8E6F7),
    onPrimaryContainer = Color(0xFF0B2E57),
    secondary = Eco.Verde,
    onSecondary = Color.White,
    secondaryContainer = Color(0xFFD5EDD6),
    onSecondaryContainer = Color(0xFF0E3B12),
    tertiary = Eco.Morado,
    tertiaryContainer = Color(0xFFE9E1F7),
    onTertiaryContainer = Color(0xFF2E1A55),
    background = Color(0xFFF7F9FC),
    onBackground = Color(0xFF1D2733),
    surface = Color(0xFFF7F9FC),
    onSurface = Color(0xFF1D2733),
    surfaceVariant = Color(0xFFE6EBF1),
    onSurfaceVariant = Color(0xFF5B6878),
    surfaceContainer = Color(0xFFEDF1F6),
    surfaceContainerHigh = Color(0xFFE6EBF1),
    outline = Color(0xFFB9C3CF),
    outlineVariant = Color(0xFFD9E0E8),
    error = Eco.Rojo,
    errorContainer = Color(0xFFFBDADA),
    onErrorContainer = Color(0xFF5C0E0E),
)

private val Oscuro = darkColorScheme(
    primary = Eco.AzulClaro,
    onPrimary = Color(0xFF0B2E57),
    primaryContainer = Color(0xFF1B3B63),
    onPrimaryContainer = Color(0xFFD8E6F7),
    secondary = Eco.VerdeClaro,
    onSecondary = Color(0xFF0E3B12),
    secondaryContainer = Color(0xFF1E4521),
    onSecondaryContainer = Color(0xFFD5EDD6),
    tertiary = Color(0xFFB39DDB),
    tertiaryContainer = Color(0xFF3B2C5E),
    onTertiaryContainer = Color(0xFFE9E1F7),
    background = Color(0xFF121417),
    onBackground = Color(0xFFE3E8EE),
    surface = Color(0xFF121417),
    onSurface = Color(0xFFE3E8EE),
    surfaceVariant = Color(0xFF2C333C),
    onSurfaceVariant = Color(0xFF9AA6B4),
    surfaceContainer = Color(0xFF1B1F24),
    surfaceContainerHigh = Color(0xFF232830),
    outline = Color(0xFF4A5461),
    outlineVariant = Color(0xFF2C333C),
    error = Eco.RojoClaro,
    errorContainer = Color(0xFF5C1A1A),
    onErrorContainer = Color(0xFFFBDADA),
)

@Composable
fun EconomiaTheme(content: @Composable () -> Unit) {
    MaterialTheme(colorScheme = if (isSystemInDarkTheme()) Oscuro else Claro, content = content)
}

/** Verde de "correcto" que se lee bien en los dos temas. */
val colorCorrecto: Color
    @Composable @ReadOnlyComposable
    get() = MaterialTheme.colorScheme.secondary

val colorIncorrecto: Color
    @Composable @ReadOnlyComposable
    get() = MaterialTheme.colorScheme.error
