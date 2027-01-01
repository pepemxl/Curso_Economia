package com.aprendamosjuntos.economia

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.viewModels
import com.aprendamosjuntos.economia.ui.AppRoot
import com.aprendamosjuntos.economia.ui.AppViewModel
import com.aprendamosjuntos.economia.ui.theme.EconomiaTheme

class MainActivity : ComponentActivity() {
    private val vm: AppViewModel by viewModels {
        val app = application as EconomiaApp
        AppViewModel.Factory(app.repository) { app.contenido() }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            EconomiaTheme {
                AppRoot(vm)
            }
        }
    }

    // Al irse a segundo plano, vacía el guardado pendiente: si el sistema mata
    // el proceso después, no se pierde el último examen.
    override fun onStop() {
        super.onStop()
        vm.flush()
    }
}
