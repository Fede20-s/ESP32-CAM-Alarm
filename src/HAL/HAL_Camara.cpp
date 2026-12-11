/**
 * @file HAL_Camara.cpp
 * @brief Implementacion sobre esp_camera.
 */
#include "HAL_Camara.h"

esp_err_t HAL_Camara_Iniciar(const camera_config_t* config)
{
    return esp_camera_init(config);
}

sensor_t* HAL_Camara_Sensor(void)
{
    return esp_camera_sensor_get();
}

camera_fb_t* HAL_Camara_Capturar(void)
{
    return esp_camera_fb_get();
}

void HAL_Camara_Liberar(camera_fb_t* cuadro)
{
    esp_camera_fb_return(cuadro);
}
