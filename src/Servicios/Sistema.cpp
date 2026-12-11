/**
 * @file Sistema.cpp
 * @brief Unico servicio que usa la HAL directamente (no hay dispositivo de por medio).
 */
#include "Sistema.h"
#include "HAL_Sistema.h"

unsigned long Sistema_Millis(void)
{
    return HAL_Sistema_Millis();
}

void Sistema_Esperar(unsigned long ms)
{
    HAL_Sistema_Esperar(ms);
}

void Sistema_Reiniciar(void)
{
    HAL_Sistema_Reiniciar();
}
