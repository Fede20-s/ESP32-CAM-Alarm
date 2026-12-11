/**
 * @file Pulsador.cpp
 * @brief Pulsador entre PIN_BOTON y GND.
 */
#include "Pulsador.h"
#include "HAL_GPIO.h"
#include "Pines.h"

void Pulsador_Iniciar(void)
{
    // Pull-up interno: el pin queda en LOW cuando se presiona
    HAL_GPIO_ConfigurarEntradaPullUp(PIN_BOTON);
}

bool Pulsador_EstaPresionado(void)
{
    return !HAL_GPIO_Leer(PIN_BOTON);
}
