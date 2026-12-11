/**
 * @file HAL_UART.h
 * @brief UART2 del ESP32 (usada por el DFPlayer).
 */
#pragma once

#include <Arduino.h>

/**
 * @brief Abrir la UART2 en 8N1 con los pines indicados.
 * @return Stream de la UART, para entregarselo al driver del dispositivo.
 */
Stream& HAL_UART2_Iniciar(unsigned long baudios, int8_t pinRx, int8_t pinTx);
