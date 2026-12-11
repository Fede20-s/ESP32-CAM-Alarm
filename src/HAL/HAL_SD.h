/**
 * @file HAL_SD.h
 * @brief Tarjeta microSD por el bus SDMMC del ESP32.
 */
#pragma once

#include <FS.h>

/** @brief Montar la tarjeta. */
bool HAL_SD_Montar(void);

/** @brief true si la ruta existe en la tarjeta. */
bool HAL_SD_Existe(const char* ruta);

/** @brief Crear un directorio. */
bool HAL_SD_CrearDirectorio(const char* ruta);

/** @brief Abrir (o crear) un archivo para escritura, desde cero. */
File HAL_SD_AbrirEscritura(const char* ruta);
