/**
 * @file Sistema.h
 * @brief Tiempo y reinicio, para la aplicacion y los demas servicios.
 */
#pragma once

/** @brief Milisegundos desde el arranque. */
unsigned long Sistema_Millis(void);

/** @brief Espera bloqueante en milisegundos. */
void Sistema_Esperar(unsigned long ms);

/** @brief Reiniciar la placa. No retorna. */
void Sistema_Reiniciar(void);
