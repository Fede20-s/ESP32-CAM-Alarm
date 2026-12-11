/**
 * @file HAL_GPIO.h
 * @brief Entradas digitales del ESP32.
 */
#pragma once

#include <stdbool.h>
#include <stdint.h>

/** @brief Configurar un pin como entrada con pull-up interno. */
void HAL_GPIO_ConfigurarEntradaPullUp(uint8_t pin);

/** @brief Leer un pin: true = nivel alto, false = nivel bajo. */
bool HAL_GPIO_Leer(uint8_t pin);
