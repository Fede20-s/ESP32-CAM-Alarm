/**
 * @file HAL_GPIO.cpp
 * @brief Implementacion sobre pinMode/digitalRead.
 */
#include "HAL_GPIO.h"
#include <Arduino.h>

void HAL_GPIO_ConfigurarEntradaPullUp(uint8_t pin)
{
    pinMode(pin, INPUT_PULLUP);
}

bool HAL_GPIO_Leer(uint8_t pin)
{
    return digitalRead(pin) == HIGH;
}
