/**
 * @file Voz.h
 * @brief Mensajes de voz recibidos por Telegram, reproducidos en el parlante.
 * @details El audio no se guarda en la placa: se reproduce por streaming desde
 *          el enlace de descarga de Telegram. Para repetirlo se vuelve a pedir
 *          ese enlace, que Telegram mantiene valido al menos una hora.
 *          (Se llama Voz y no Audio para no chocar con Audio.h de ESP32-audioI2S.)
 */
#pragma once
#include <Arduino.h>

/** @brief Iniciar el amplificador. @return false si fallo. */
bool Voz_Iniciar(void);

/**
 * @brief Reproducir un audio remoto y recordarlo para Voz_RepetirUltima().
 * @param url Enlace de descarga del archivo (Telegram_ObtenerUrlArchivo()).
 * @return false si no se pudo empezar a reproducir.
 */
bool Voz_Reproducir(const String& url);

/**
 * @brief Volver a reproducir el ultimo audio recibido.
 * @return false si no hay audio previo o su enlace ya vencio (VOZ_VALIDEZ_URL_MS).
 */
bool Voz_RepetirUltima(void);

/** @brief Cortar el audio en curso. */
void Voz_Detener(void);

/** @brief true mientras hay un audio sonando. */
bool Voz_Reproduciendo(void);

/** @brief Avanzar la reproduccion. Llamar en cada vuelta del loop. */
void Voz_Procesar(void);
