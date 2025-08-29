@file:OptIn(ExperimentalMaterial3Api::class)

package com.example.agricola.screens

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.ArrowBack
import androidx.compose.material.icons.filled.Save
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.navigation.NavController
import com.example.agricola.model.Registro
import com.example.agricola.network.RetrofitInstance
import kotlinx.coroutines.launch

@Composable
fun EditRecordScreen(
    navController: NavController,
    apiUrl: String,
    registroId: Int
) {
    val scope = rememberCoroutineScope()
    val api = remember { RetrofitInstance.create(apiUrl) }

    var registro by remember { mutableStateOf<Registro?>(null) }
    var errorMessage by remember { mutableStateOf<String?>(null) }

    // Campos de edición
    var fecha by remember { mutableStateOf("") }
    var cultivo by remember { mutableStateOf("") }
    var lote by remember { mutableStateOf("") }
    var nombreComercial by remember { mutableStateOf("") }
    var ingredienteActivo by remember { mutableStateOf("") }
    var dosis by remember { mutableStateOf("") }
    var costo by remember { mutableStateOf("") }
    var manoObra by remember { mutableStateOf("") }
    var etapa by remember { mutableStateOf("") }
    var observaciones by remember { mutableStateOf("") }
    var recetadoPor by remember { mutableStateOf("") }

    // Cargar registro al inicio
    LaunchedEffect(registroId) {
        try {
            val registros = api.getRegistros()
            registro = registros.find { it.id == registroId }
            registro?.let {
                fecha = it.fecha
                cultivo = it.cultivo
                lote = it.lote
                nombreComercial = it.nombre_comercial
                ingredienteActivo = it.ingrediente_activo
                dosis = it.dosis
                costo = it.costo.toString()
                manoObra = it.mano_obra.toString()
                etapa = it.etapa
                observaciones = it.observaciones
                recetadoPor = it.recetado_por
            }
        } catch (e: Exception) {
            errorMessage = "Error al cargar el registro: ${e.message}"
        }
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Editar Registro") },
                navigationIcon = {
                    IconButton(onClick = { navController.popBackStack() }) {
                        Icon(Icons.Default.ArrowBack, contentDescription = "Volver")
                    }
                }
            )
        },
        floatingActionButton = {
            FloatingActionButton(onClick = {
                registro?.let {
                    scope.launch {
                        try {
                            val updatedRegistro = it.copy(
                                fecha = fecha,
                                cultivo = cultivo,
                                lote = lote,
                                nombre_comercial = nombreComercial,
                                ingrediente_activo = ingredienteActivo,
                                dosis = dosis,
                                costo = costo.toDoubleOrNull() ?: 0.0,
                                mano_obra = manoObra.toDoubleOrNull() ?: 0.0,
                                etapa = etapa,
                                observaciones = observaciones,
                                recetado_por = recetadoPor
                            )
                            api.updateRegistro(registroId, updatedRegistro)
                            navController.popBackStack()
                        } catch (e: Exception) {
                            errorMessage = "Error al actualizar: ${e.message}"
                        }
                    }
                }
            }) {
                Text("Guardar")
            }
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(16.dp)
                .verticalScroll(rememberScrollState()) // Habilita scroll
        ) {
            errorMessage?.let { Text(it, color = MaterialTheme.colorScheme.error) }

            OutlinedTextField(
                value = fecha,
                onValueChange = { fecha = it },
                label = { Text("Fecha") },
                modifier = Modifier.fillMaxWidth().padding(vertical = 4.dp)
            )
            OutlinedTextField(
                value = cultivo,
                onValueChange = { cultivo = it },
                label = { Text("Cultivo") },
                modifier = Modifier.fillMaxWidth().padding(vertical = 4.dp)
            )
            OutlinedTextField(
                value = lote,
                onValueChange = { lote = it },
                label = { Text("Lote") },
                modifier = Modifier.fillMaxWidth().padding(vertical = 4.dp)
            )
            OutlinedTextField(
                value = nombreComercial,
                onValueChange = { nombreComercial = it },
                label = { Text("Nombre Comercial") },
                modifier = Modifier.fillMaxWidth().padding(vertical = 4.dp)
            )
            OutlinedTextField(
                value = ingredienteActivo,
                onValueChange = { ingredienteActivo = it },
                label = { Text("Ingrediente Activo") },
                modifier = Modifier.fillMaxWidth().padding(vertical = 4.dp)
            )
            OutlinedTextField(
                value = dosis,
                onValueChange = { dosis = it },
                label = { Text("Dosis") },
                modifier = Modifier.fillMaxWidth().padding(vertical = 4.dp)
            )
            OutlinedTextField(
                value = costo,
                onValueChange = { costo = it },
                label = { Text("Costo") },
                modifier = Modifier.fillMaxWidth().padding(vertical = 4.dp)
            )
            OutlinedTextField(
                value = manoObra,
                onValueChange = { manoObra = it },
                label = { Text("Mano de Obra") },
                modifier = Modifier.fillMaxWidth().padding(vertical = 4.dp)
            )
            OutlinedTextField(
                value = etapa,
                onValueChange = { etapa = it },
                label = { Text("Etapa") },
                modifier = Modifier.fillMaxWidth().padding(vertical = 4.dp)
            )
            OutlinedTextField(
                value = observaciones,
                onValueChange = { observaciones = it },
                label = { Text("Observaciones") },
                modifier = Modifier.fillMaxWidth().padding(vertical = 4.dp)
            )
            OutlinedTextField(
                value = recetadoPor,
                onValueChange = { recetadoPor = it },
                label = { Text("Recetado por") },
                modifier = Modifier.fillMaxWidth().padding(vertical = 4.dp)
            )

            Spacer(modifier = Modifier.height(80.dp)) // Deja espacio para el FAB
        }
    }
}
