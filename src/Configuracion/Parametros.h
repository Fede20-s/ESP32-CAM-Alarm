/**
 * @file Parametros.h
 * @brief Parametros de funcionamiento de la alarma.
 */
#pragma once

// ---------- Consola ----------
#define CONSOLA_BAUDIOS      115200

// ---------- DFPlayer ----------
#define DFPLAYER_BAUDIOS     9600
#define DFPLAYER_VOLUMEN     25    // 0-30

// ---------- Audio ----------
// El DFPlayer organiza los archivos en carpetas numeradas (/01/, /02/, ...).
// El audio descargado se guarda en la SD como /01/001.mp3
#define AUDIO_CARPETA        1
#define AUDIO_PISTA          1
#define AUDIO_DIRECTORIO     "/01"
#define AUDIO_RUTA           "/01/001.mp3"

// ---------- WiFi ----------
#define WIFI_INTENTOS        30    // intentos de 500 ms al arrancar

// ---------- Comportamiento ----------
// Intervalo de polling a Telegram (ms): no bajar de 1000 para no ser bloqueado
#define TELEGRAM_POLL_MS     2000

// Tiempo minimo entre fotos (antirrebote del pulsador, ms)
#define DEBOUNCE_MS          500

// Timeout para la descarga de audio (ms)
#define DESCARGA_TIMEOUT_MS  15000
