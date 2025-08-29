package com.example.agricola.model

data class Registro(
    val id: Int,
    val fecha: String,
    val nombre_comercial: String,
    val ingrediente_activo: String,
    val dosis: String,
    val lote: String,
    val costo: Double,
    val mano_obra: Double,
    val cultivo: String,
    val etapa: String,
    val observaciones: String,
    val recetado_por: String
)
