package com.example.agricola

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.runtime.*
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import com.example.agricola.screens.*
import com.example.agricola.ui.theme.AgricolaTheme
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.runBlocking

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()

        val dataStoreManager = DataStoreManager(this)

        // Leemos la URL guardada de DataStore de forma síncrona al iniciar
        val savedUrl = runBlocking { dataStoreManager.apiUrl.first() }

        setContent {
            AgricolaTheme {
                val navController = rememberNavController()
                val startDestination = remember { mutableStateOf("config") }

                // Si ya hay URL guardada, vamos directo a MainScreen
                LaunchedEffect(savedUrl) {
                    if (!savedUrl.isNullOrEmpty()) {
                        startDestination.value = "main"
                    }
                }

                NavHost(
                    navController = navController,
                    startDestination = startDestination.value
                ) {
                    // Pantalla de configuración inicial
                    composable("config") {
                        ConfigScreen(navController)
                    }

                    // Pantalla principal con lista de registros
                    composable("main") {
                        MainScreen(
                            navController = navController,
                            apiUrl = savedUrl ?: "http://tu_ip:5000/"
                        )
                    }

                    // Pantalla para agregar un nuevo registro
                    composable("addRecord") {
                        AddRecordScreen(
                            navController = navController,
                            apiUrl = savedUrl ?: "http://tu_ip:5000/"
                        )
                    }

                    // Pantalla para editar un registro existente
                    composable("editRecord/{id}") { backStackEntry ->
                        val registroId = backStackEntry.arguments?.getString("id")?.toIntOrNull()
                        if (registroId != null) {
                            EditRecordScreen(
                                navController = navController,
                                apiUrl = savedUrl ?: "http://tu_ip:5000/",
                                registroId = registroId
                            )
                        }
                    }
                }
            }
        }
    }
}
