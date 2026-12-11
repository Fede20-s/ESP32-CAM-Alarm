/**
 * @file Red.h
 * @brief Conexion a la red WiFi configurada en config.h.
 */
#pragma once

#include <stdbool.h>

/** @brief Conectarse a la red. @return false si no se logro. */
bool Red_Iniciar(void);

/** @brief true si hay conexion. */
bool Red_Conectada(void);

/** @brief Reintentar la conexion. */
void Red_Reconectar(void);
