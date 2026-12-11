/**
 * @file MemoriaSD.h
 * @brief Tarjeta microSD de la ESP32-CAM, donde se guarda el audio recibido.
 */
#pragma once

#include <FS.h>

/**
 * @brief Montar la tarjeta y crear el directorio indicado si no existe.
 * @return false si no se pudo montar.
 */
bool MemoriaSD_Iniciar(const char* directorio);

/** @brief Abrir un archivo para escritura (lo sobrescribe si existe). */
File MemoriaSD_AbrirEscritura(const char* ruta);
