/**
 * @file HAL_Camara.h
 * @brief Driver de camara del ESP32 (esp_camera de ESP-IDF).
 */
#pragma once

#include "esp_camera.h"

/** @brief Iniciar la camara con la configuracion dada. */
esp_err_t HAL_Camara_Iniciar(const camera_config_t* config);

/** @brief Sensor de imagen, para ajustar balance de blancos, exposicion, etc. */
sensor_t* HAL_Camara_Sensor(void);

/** @brief Capturar un cuadro. Devuelve nullptr si falla. */
camera_fb_t* HAL_Camara_Capturar(void);

/** @brief Devolver un cuadro al driver para reutilizar su memoria. */
void HAL_Camara_Liberar(camera_fb_t* cuadro);
