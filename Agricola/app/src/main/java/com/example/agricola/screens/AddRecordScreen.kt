package com.example.agricola.screens

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.navigation.NavController
import com.example.agricola.model.Registro
import com.example.agricola.network.RetrofitInstance
import kotlinx.coroutines.launch

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun AddRecordScreen(navController: NavController, apiUrl: String) {
    var fecha by remember { mutableStateOf("") }
    var nombreComercial by remember { mutableStateOf("") }
    var ingredienteActivo by remember { mutableStateOf("") }
    var dosis by remember { mutableStateOf("") }
    var lote by remember { mutableStateOf("") }
    var costo by remember { mutableStateOf("") }
    var manoObra by remember { mutableStateOf("") }
    var cultivo by remember { mutableStateOf("") }
    var etapa by remember { mutableStateOf("") }
    var observaciones by remember { mutableStateOf("") }
    var recetadoPor by remember { mutableStateOf("") }

    var errorMessage by remember { mutableStateOf<String?>(null) }
    val scope = rememberCoroutineScope()
    val api = remember { RetrofitInstance.create(apiUrl) }

    val snackbarHostState = remember { SnackbarHostState() }
    val scrollState = rememberScrollState()

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Agregar Registro") },
                navigationIcon = {
                    IconButton(onClick = { navController.popBackStack() }) {
                        Icon(Icons.Default.ArrowBack, contentDescription = "Volver")
                    }
                }
            )
        },
        snackbarHost = { SnackbarHost(snackbarHostState) }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .verticalScroll(scrollState)
                .padding(padding)
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            // Campos de entrada
            OutlinedTextField(value = fecha, onValueChange = { fecha = it }, label = { Text("Fecha") }, modifier = Modifier.fillMaxWidth())
            OutlinedTextField(value = nombreComercial, onValueChange = { nombreComercial = it }, label = { Text("Nombre Comercial") }, modifier = Modifier.fillMaxWidth())
            OutlinedTextField(value = ingredienteActivo, onValueChange = { ingredienteActivo = it }, label = { Text("Ingrediente Activo") }, modifier = Modifier.fillMaxWidth())
            OutlinedTextField(value = dosis, onValueChange = { dosis = it }, label = { Text("Dosis") }, modifier = Modifier.fillMaxWidth())
            OutlinedTextField(value = lote, onValueChange = { lote = it }, label = { Text("Lote") }, modifier = Modifier.fillMaxWidth())
            OutlinedTextField(value = costo, onValueChange = { costo = it }, label = { Text("Costo") }, modifier = Modifier.fillMaxWidth())
            OutlinedTextField(value = manoObra, onValueChange = { manoObra = it }, label = { Text("Mano de Obra") }, modifier = Modifier.fillMaxWidth())
            OutlinedTextField(value = cultivo, onValueChange = { cultivo = it }, label = { Text("Cultivo") }, modifier = Modifier.fillMaxWidth())
            OutlinedTextField(value = etapa, onValueChange = { etapa = it }, label = { Text("Etapa") }, modifier = Modifier.fillMaxWidth())
            OutlinedTextField(value = observaciones, onValueChange = { observaciones = it }, label = { Text("Observaciones") }, modifier = Modifier.fillMaxWidth())
            OutlinedTextField(value = recetadoPor, onValueChange = { recetadoPor = it }, label = { Text("Recetado por") }, modifier = Modifier.fillMaxWidth())

            errorMessage?.let {
                Text(it, color = MaterialTheme.colorScheme.error)
            }

            Spacer(modifier = Modifier.height(16.dp))

            // Botón Guardar
            Button(
                onClick = {
                    scope.launch {
                        try {
                            val nuevoRegistro = Registro(
                                id = 0,
                                fecha = fecha,
                                nombre_comercial = nombreComercial,
                                ingrediente_activo = ingredienteActivo,
                                dosis = dosis,
                                lote = lote,
                                costo = costo.toDoubleOrNull() ?: 0.0,
                                mano_obra = manoObra.toDoubleOrNull() ?: 0.0,
                                cultivo = cultivo,
                                etapa = etapa,
                                observaciones = observaciones,
                                recetado_por = recetadoPor
                            )
                            api.addRegistro(nuevoRegistro)
                            snackbarHostState.showSnackbar("Registro agregado correctamente")
                            navController.popBackStack()
                        } catch (e: Exception) {
                            errorMessage = "Error al guardar: ${e.message}"
                        }
                    }
                },
                modifier = Modifier.fillMaxWidth()
            ) {
                Text("Guardar")
            }
        }
    }
}
