package com.example.agricola.network

import com.example.agricola.model.Registro
import retrofit2.http.DELETE
import retrofit2.http.GET
import retrofit2.http.POST
import retrofit2.http.PUT
import retrofit2.http.Body
import retrofit2.http.Path

interface ApiService {

    @GET("registros")
    suspend fun getRegistros(): List<Registro>

    @POST("registros")
    suspend fun addRegistro(@Body registro: Registro)

    @DELETE("registros/{id}")
    suspend fun deleteRegistro(@Path("id") id: Int)

    @PUT("registros/{id}")
    suspend fun updateRegistro(@Path("id") id: Int, @Body registro: Registro)
}
