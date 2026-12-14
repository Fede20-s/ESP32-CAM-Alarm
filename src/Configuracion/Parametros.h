/**
 * @file Parametros.h
 * @brief Parametros de funcionamiento de la alarma.
 */
#pragma once

// ---------- Consola ----------
#define CONSOLA_BAUDIOS        115200

// ---------- Audio ----------
// Volumen del amplificador, de 0 (silencio) a 21 (maximo de ESP32-audioI2S)
#define AUDIO_VOLUMEN          18

// Telegram garantiza que el enlace de descarga de un archivo dura al menos
// 1 hora. /reproducir solo reintenta el ultimo audio dentro de este margen.
#define VOZ_VALIDEZ_URL_MS     (55UL * 60UL * 1000UL)

// ---------- WiFi ----------
#define WIFI_INTENTOS          30    // intentos de 500 ms al arrancar

// ---------- Telegram ----------
// Intervalo de consulta (ms): no bajar de 1000 para no ser bloqueado
#define TELEGRAM_POLL_MS       2000

// Maximo de mensajes que se piden en cada consulta a getUpdates
#define TELEGRAM_LIMITE        5

// Tiempo maximo de espera de cada pedido HTTPS a la API (ms)
#define TELEGRAM_TIMEOUT_MS    8000

// Memoria para el JSON de getUpdates ya filtrado (bytes)
#define TELEGRAM_JSON_BYTES    4096

// ---------- Pulsador ----------
// Tiempo minimo entre fotos (antirrebote del pulsador, ms)
#define DEBOUNCE_MS            500
