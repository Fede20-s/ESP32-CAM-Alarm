/**
 * @file Amplificador.h
 * @brief Amplificador I2S MAX98357A con el parlante.
 * @details Reproduce audio desde una URL: la biblioteca ESP32-audioI2S descarga
 *          el archivo por streaming, lo decodifica en el ESP32 (MP3, AAC, WAV,
 *          OGG/Opus, Vorbis, FLAC) y envia las muestras por I2S al MAX98357A.
 */
#pragma once
#include <stdbool.h>

/**
 * @brief Configurar el bus I2S con los pines de Pines.h y fijar el volumen.
 * @return false si los pines no son validos para I2S.
 */
bool Amplificador_Iniciar(void);

/**
 * @brief Empezar a reproducir un archivo de audio remoto.
 * @details No bloquea: la reproduccion avanza con Amplificador_Procesar().
 *          Si ya habia un audio sonando, lo corta.
 * @param url Direccion http/https del archivo.
 * @return false si no se pudo conectar con el servidor.
 */
bool Amplificador_ReproducirUrl(const char* url);

/** @brief Cortar la reproduccion en curso. */
void Amplificador_Detener(void);

/** @brief true mientras hay un audio sonando. */
bool Amplificador_Reproduciendo(void);

/**
 * @brief Avanzar la reproduccion: leer datos, decodificar y enviarlos por I2S.
 * @details Hay que llamarla en cada vuelta del loop; si pasa mucho tiempo
 *          entre llamadas el audio se corta.
 */
void Amplificador_Procesar(void);
