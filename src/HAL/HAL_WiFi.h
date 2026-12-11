/**
 * @file HAL_WiFi.h
 * @brief Radio WiFi del ESP32 en modo estacion.
 */
#pragma once

#include <Arduino.h>

/** @brief Comenzar la conexion a una red (no bloquea). */
void HAL_WiFi_Iniciar(const char* ssid, const char* clave);

/** @brief true si hay conexion establecida. */
bool HAL_WiFi_Conectado(void);

/** @brief Reintentar la conexion a la ultima red. */
void HAL_WiFi_Reconectar(void);

/** @brief Direccion IP asignada, como texto. */
String HAL_WiFi_IP(void);
