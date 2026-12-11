/**
 * @file Pulsador.h
 * @brief Pulsador de la alarma (entrada con pull-up, activo por bajo).
 */
#pragma once

#include <stdbool.h>

/** @brief Configurar el pin del pulsador. */
void Pulsador_Iniciar(void);

/** @brief true mientras el pulsador esta apretado (sin antirrebote). */
bool Pulsador_EstaPresionado(void);
