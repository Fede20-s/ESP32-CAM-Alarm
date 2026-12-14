/**
 * @file Pines.h
 * @brief Conexionado de la placa ESP32-CAM (AI-Thinker).
 * @details La microSD integrada no se usa: sus lineas (IO2, IO4, IO12, IO13,
 *          IO14 e IO15) quedan libres para el pulsador y el bus I2S.
 */
#pragma once

// ---------- Pulsador ----------
// Conectado entre GPIO 13 y GND (INPUT_PULLUP: LOW cuando se presiona)
#define PIN_BOTON         13

// ---------- Amplificador MAX98357A (I2S) ----------
// VIN a 5 V, GND a GND; SD y GAIN sin conectar (mono, ganancia de 9 dB).
// IO2 es pin de arranque: el DIN del MAX98357A es una entrada de alta
// impedancia, asi que no impide grabar el firmware.
#define I2S_BCLK_PIN      14   // reloj de bit       -> BCLK
#define I2S_LRC_PIN       15   // seleccion de canal -> LRC
#define I2S_DOUT_PIN       2   // datos de audio     -> DIN

// ---------- Camara OV2640 (AI-Thinker) ----------
#define PWDN_GPIO_NUM     32
#define RESET_GPIO_NUM    -1
#define XCLK_GPIO_NUM      0
#define SIOD_GPIO_NUM     26
#define SIOC_GPIO_NUM     27
#define Y9_GPIO_NUM       35
#define Y8_GPIO_NUM       34
#define Y7_GPIO_NUM       39
#define Y6_GPIO_NUM       36
#define Y5_GPIO_NUM       21
#define Y4_GPIO_NUM       19
#define Y3_GPIO_NUM       18
#define Y2_GPIO_NUM        5
#define VSYNC_GPIO_NUM    25
#define HREF_GPIO_NUM     23
#define PCLK_GPIO_NUM     22
