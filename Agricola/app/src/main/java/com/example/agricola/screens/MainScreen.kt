@file:OptIn(ExperimentalFoundationApi::class)

package com.example.agricola.screens

import androidx.compose.foundation.ExperimentalFoundationApi
import androidx.compose.foundation.combinedClickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.FilterList
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.navigation.NavController
import com.example.agricola.model.Registro
import com.example.agricola.network.RetrofitInstance
import kotlinx.coroutines.launch

@Composable
fun MainScreen(navController: NavController, apiUrl: String) {
    var registros by remember { mutableStateOf(listOf<Registro>()) }
    var showFilters by remember { mutableStateOf(false) }
    var filtroFecha by remember { mutableStateOf("") }
    var filtroCultivo by remember { mutableStateOf("") }
    var filtroEtapa by remember { mutableStateOf("") }
    var filtroLote by remember { mutableStateOf("") }
    var errorMessage by remember { mutableStateOf<String?>(null) }

    var selectedRegistro by remember { mutableStateOf<Registro?>(null) }
    var menuExpanded by remember { mutableStateOf(false) }

    val scope = rememberCoroutineScope()
    val api = remember { RetrofitInstance.create(apiUrl) }

    fun cargarRegistros() {
        scope.launch {
            try {
                registros = api.getRegistros()
            } catch (e: Exception) {
                errorMessage = "Error al cargar registros: ${e.message}"
            }
        }
    }

    LaunchedEffect(Unit) { cargarRegistros() }

    val registrosFiltrados = registros.filter { r ->
        (filtroFecha.isEmpty() || r.fecha.contains(filtroFecha, ignoreCase = true)) &&
                (filtroCultivo.isEmpty() || r.cultivo.contains(filtroCultivo, ignoreCase = true)) &&
                (filtroEtapa.isEmpty() || r.etapa.contains(filtroEtapa, ignoreCase = true)) &&
                (filtroLote.isEmpty() || r.lote.contains(filtroLote, ignoreCase = true))
    }

    val gastoTotal = registrosFiltrados.sumOf { it.costo + it.mano_obra }

    Scaffold(
        floatingActionButton = {
            FloatingActionButton(onClick = { navController.navigate("addRecord") }) {
                Icon(Icons.Default.Add, contentDescription = "Agregar registro")
            }
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(16.dp)
        ) {
            // Header
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Text("Registros: ${registrosFiltrados.size}", style = MaterialTheme.typography.titleMedium)
                Row {
                    Text("Total: ₡$gastoTotal", modifier = Modifier.padding(end = 8.dp), style = MaterialTheme.typography.titleMedium)
                    IconButton(onClick = { showFilters = !showFilters }) {
                        Icon(Icons.Filled.FilterList, contentDescription = "Filtros")
                    }
                }
            }

            // Filters
            if (showFilters) {
                Spacer(modifier = Modifier.height(8.dp))
                Column {
                    OutlinedTextField(value = filtroFecha, onValueChange = { filtroFecha = it }, label = { Text("Fecha") }, modifier = Modifier.fillMaxWidth().padding(vertical = 4.dp))
                    OutlinedTextField(value = filtroCultivo, onValueChange = { filtroCultivo = it }, label = { Text("Cultivo") }, modifier = Modifier.fillMaxWidth().padding(vertical = 4.dp))
                    OutlinedTextField(value = filtroEtapa, onValueChange = { filtroEtapa = it }, label = { Text("Etapa") }, modifier = Modifier.fillMaxWidth().padding(vertical = 4.dp))
                    OutlinedTextField(value = filtroLote, onValueChange = { filtroLote = it }, label = { Text("Lote") }, modifier = Modifier.fillMaxWidth().padding(vertical = 4.dp))
                }
            }

            Spacer(modifier = Modifier.height(16.dp))

            errorMessage?.let { Text(it, color = MaterialTheme.colorScheme.error) }

            // Lista
            LazyColumn {
                items(registrosFiltrados) { registro ->
                    Card(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(vertical = 4.dp)
                            .combinedClickable(
                                onClick = { /* Detalles */ },
                                onLongClick = {
                                    selectedRegistro = registro
                                    menuExpanded = true
                                }
                            )
                    ) {
                        Column(modifier = Modifier.padding(8.dp)) {
                            Text("ID: ${registro.id}", fontWeight = FontWeight.Bold)
                            Text("Fecha: ${registro.fecha}")
                            Text("Cultivo: ${registro.cultivo}")
                            Text("Lote: ${registro.lote}")
                            Text("Nombre Comercial: ${registro.nombre_comercial}")
                            Text("Ingrediente Activo: ${registro.ingrediente_activo}")
                            Text("Dosis: ${registro.dosis}")
                            Text("Costo: ₡${registro.costo}")
                            Text("Mano de Obra: ₡${registro.mano_obra}")
                            Text("Etapa: ${registro.etapa}")
                            Text("Observaciones: ${registro.observaciones}")
                            Text("Recetado por: ${registro.recetado_por}")
                            Text("Costo Total Registro: ₡${registro.costo + registro.mano_obra}", fontWeight = FontWeight.Bold)
                        }
                    }
                }
            }
        }

        // Menú contextual
        DropdownMenu(expanded = menuExpanded, onDismissRequest = { menuExpanded = false }) {
            DropdownMenuItem(text = { Text("Editar") }, onClick = {
                menuExpanded = false
                selectedRegistro?.let { navController.navigate("editRecord/${it.id}") }
            })
            DropdownMenuItem(text = { Text("Eliminar") }, onClick = {
                menuExpanded = false
                selectedRegistro?.let { registro ->
                    scope.launch {
                        try {
                            api.deleteRegistro(registro.id)
                            cargarRegistros()
                        } catch (e: Exception) {
                            errorMessage = "Error al eliminar: ${e.message}"
                        }
                    }
                }
            })
        }
    }
}
