/**
 * @file Timbre.h
 * @brief Pulsador de la alarma con antirrebote.
 */
#pragma once

#include <stdbool.h>

/** @brief Configurar el pulsador. */
void Timbre_Iniciar(void);

/**
 * @brief Detectar una pulsacion nueva.
 * @param ahora Tiempo actual en ms (Sistema_Millis()).
 * @return true si esta presionado y pasaron mas de DEBOUNCE_MS desde la ultima.
 */
bool Timbre_Presionado(unsigned long ahora);
