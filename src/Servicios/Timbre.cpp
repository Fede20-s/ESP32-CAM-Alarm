/**
 * @file Timbre.cpp
 * @brief Antirrebote por tiempo sobre el pulsador.
 */
#include "Timbre.h"
#include "Parametros.h"
#include "Pulsador.h"

/** @brief Momento (ms) de la ultima pulsacion aceptada. */
static unsigned long Timbre_UltimaPulsacion = 0;

void Timbre_Iniciar(void)
{
    Pulsador_Iniciar();
}

bool Timbre_Presionado(unsigned long ahora)
{
    if (Pulsador_EstaPresionado() && (ahora - Timbre_UltimaPulsacion) > DEBOUNCE_MS) {
        Timbre_UltimaPulsacion = ahora;
        return true;
    }
    return false;
}
