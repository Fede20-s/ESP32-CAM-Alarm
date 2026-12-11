/**
 * @file Audio.h
 * @brief Audio recibido por Telegram: se guarda en la SD y se reproduce en el parlante.
 */
#pragma once

#include <Arduino.h>

/** @brief Iniciar el DFPlayer y la microSD. */
void Audio_Iniciar(void);

/**
 * @brief Descargar un archivo y guardarlo como AUDIO_RUTA en la SD.
 * @return true si se escribio al menos un byte.
 */
bool Audio_Descargar(const String& url);

/** @brief Reproducir el ultimo audio guardado. */
void Audio_Reproducir(void);
