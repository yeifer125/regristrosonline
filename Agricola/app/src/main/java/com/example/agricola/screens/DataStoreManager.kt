package com.example.agricola.screens

import android.content.Context
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map

private val Context.dataStore by preferencesDataStore("settings")

class DataStoreManager(private val context: Context) {
    private val KEY_API_URL = stringPreferencesKey("api_url")

    val apiUrl: Flow<String?> = context.dataStore.data
        .map { preferences -> preferences[KEY_API_URL] }

    suspend fun saveApiUrl(url: String) {
        context.dataStore.edit { preferences ->
            preferences[KEY_API_URL] = url
        }
    }
}
