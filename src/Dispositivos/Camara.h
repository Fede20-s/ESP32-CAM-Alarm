/**
 * @file Camara.h
 * @brief Camara OV2640 de la ESP32-CAM.
 */
#pragma once

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

/** @brief Imagen JPEG capturada. Valida hasta llamar a Camara_Liberar(). */
typedef struct {
    const uint8_t* datos;
    size_t         largo;
} Camara_Foto;

/**
 * @brief Configurar la camara (pines AI-Thinker, JPEG, calidad segun PSRAM).
 * @return false si el driver no pudo iniciarla.
 */
bool Camara_Iniciar(void);

/**
 * @brief Capturar una foto.
 * @param[out] foto Datos de la imagen; solo se escribe si retorna true.
 * @return false si no se pudo capturar.
 */
bool Camara_Capturar(Camara_Foto* foto);

/** @brief Liberar la ultima foto capturada. */
void Camara_Liberar(void);
