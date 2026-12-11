/**
 * @file Pines.h
 * @brief Conexionado de la placa ESP32-CAM (AI-Thinker).
 */
#pragma once

// ---------- Pulsador ----------
// Conectado entre GPIO 13 y GND (INPUT_PULLUP: LOW cuando se presiona)
#define PIN_BOTON         13

// ---------- DFPlayer Mini (Serial2) ----------
// TX del ESP32 -> RX del DFPlayer (con divisor de tension 1k/2k)
// RX del ESP32 <- TX del DFPlayer
#define DFPLAYER_RX_PIN   14   // ESP32 recibe desde el DFPlayer
#define DFPLAYER_TX_PIN   15   // ESP32 envia hacia el DFPlayer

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
