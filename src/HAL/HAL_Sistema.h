/**
 * @file HAL_Sistema.h
 * @brief Tiempo, reinicio y memoria del ESP32.
 */
#pragma once

#include <stdbool.h>

/** @brief Milisegundos desde el arranque. */
unsigned long HAL_Sistema_Millis(void);

/** @brief Espera bloqueante en milisegundos. */
void HAL_Sistema_Esperar(unsigned long ms);

/** @brief Reiniciar el microcontrolador. No retorna. */
void HAL_Sistema_Reiniciar(void);

/** @brief true si la placa tiene PSRAM disponible. */
bool HAL_Sistema_HayPSRAM(void);
