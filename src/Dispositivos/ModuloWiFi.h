/**
 * @file ModuloWiFi.h
 * @brief Conexion WiFi de la placa.
 */
#pragma once

#include <stdbool.h>

/**
 * @brief Conectarse a la red, esperando hasta 'intentos' x 500 ms.
 * @return true si quedo conectado (e informa la IP por consola).
 */
bool ModuloWiFi_Conectar(const char* ssid, const char* clave, int intentos);

/** @brief true si hay conexion. */
bool ModuloWiFi_Conectado(void);

/** @brief Reintentar la conexion a la ultima red. */
void ModuloWiFi_Reconectar(void);
