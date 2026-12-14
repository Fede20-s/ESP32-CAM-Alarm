/**
 * @file Camara.cpp
 * @brief Configuracion de la OV2640 y captura de fotos.
 */
#include "Camara.h"
#include "HAL_Camara.h"
#include "HAL_Sistema.h"
#include "Log.h"
#include "Pines.h"

/** @brief Cuadro en uso entre Camara_Capturar y Camara_Liberar. */
static camera_fb_t* Camara_Cuadro = nullptr;

bool Camara_Iniciar(void)
{
    // Inicializada en cero: los campos que no se asignan abajo toman su valor
    // por defecto en lugar de lo que hubiera en la pila.
    camera_config_t config = {};
    config.ledc_channel  = LEDC_CHANNEL_0;
    config.ledc_timer    = LEDC_TIMER_0;
    config.pin_d0        = Y2_GPIO_NUM;
    config.pin_d1        = Y3_GPIO_NUM;
    config.pin_d2        = Y4_GPIO_NUM;
    config.pin_d3        = Y5_GPIO_NUM;
    config.pin_d4        = Y6_GPIO_NUM;
    config.pin_d5        = Y7_GPIO_NUM;
    config.pin_d6        = Y8_GPIO_NUM;
    config.pin_d7        = Y9_GPIO_NUM;
    config.pin_xclk      = XCLK_GPIO_NUM;
    config.pin_pclk      = PCLK_GPIO_NUM;
    config.pin_vsync     = VSYNC_GPIO_NUM;
    config.pin_href      = HREF_GPIO_NUM;
    config.pin_sccb_sda  = SIOD_GPIO_NUM;
    config.pin_sccb_scl  = SIOC_GPIO_NUM;
    config.pin_pwdn      = PWDN_GPIO_NUM;
    config.pin_reset     = RESET_GPIO_NUM;
    config.xclk_freq_hz  = 20000000;
    config.pixel_format  = PIXFORMAT_JPEG;

    // GRAB_LATEST: entrega siempre el cuadro mas reciente, no uno capturado
    // antes de presionar el pulsador y que quedo esperando en la cola.
    config.grab_mode     = CAMERA_GRAB_LATEST;

    if (HAL_Sistema_HayPSRAM()) {
        config.frame_size   = FRAMESIZE_SVGA;
        config.jpeg_quality = 10;
        config.fb_count     = 2;
        config.fb_location  = CAMERA_FB_IN_PSRAM;
    } else {
        config.frame_size   = FRAMESIZE_VGA;
        config.jpeg_quality = 12;
        config.fb_count     = 1;
        config.fb_location  = CAMERA_FB_IN_DRAM;   // en cero seria PSRAM
    }

    esp_err_t err = HAL_Camara_Iniciar(&config);
    if (err != ESP_OK) {
        Log_Printf("[CAM] Error al iniciar: 0x%x\n", err);
        return false;
    }

    sensor_t* s = HAL_Camara_Sensor();
    s->set_whitebal(s, 1);
    s->set_awb_gain(s, 1);
    s->set_exposure_ctrl(s, 1);
    s->set_gain_ctrl(s, 1);

    Log_Println("[CAM] OK");
    return true;
}

bool Camara_Capturar(Camara_Foto* foto)
{
    Log_Println("[CAM] Capturando...");

    Camara_Cuadro = HAL_Camara_Capturar();
    if (!Camara_Cuadro) {
        Log_Println("[CAM] Error al capturar");
        return false;
    }

    Log_Printf("[CAM] %u bytes\n", Camara_Cuadro->len);
    foto->datos = Camara_Cuadro->buf;
    foto->largo = Camara_Cuadro->len;
    return true;
}

void Camara_Liberar(void)
{
    HAL_Camara_Liberar(Camara_Cuadro);
    Camara_Cuadro = nullptr;
}
