/**
 * @file HAL_Sistema.cpp
 * @brief Implementacion sobre el core Arduino-ESP32.
 */
#include "HAL_Sistema.h"
#include <Arduino.h>

unsigned long HAL_Sistema_Millis(void)
{
    return millis();
}

void HAL_Sistema_Esperar(unsigned long ms)
{
    delay(ms);
}

void HAL_Sistema_Reiniciar(void)
{
    ESP.restart();
}

bool HAL_Sistema_HayPSRAM(void)
{
    return psramFound();
}
