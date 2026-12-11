/**
 * @file Telegram.h
 * @brief Bot de Telegram: mensajes, fotos y archivos recibidos.
 * @details Todos los envios van al CHAT_ID de config.h.
 */
#pragma once

#include <Arduino.h>

/** @brief Mensaje recibido, independiente de la biblioteca del bot. */
typedef struct {
    String chatId;     /**< Chat que lo envio. */
    String remitente;  /**< Nombre de quien lo envio. */
    String tipo;       /**< "message", "voice", "audio", ... */
    String texto;      /**< Texto del mensaje. */
    String archivoId;  /**< file_id del adjunto (solo voice/audio; vacio si no se pudo obtener). */
} Telegram_Mensaje;

/** @brief Funcion que atiende cada mensaje recibido. */
typedef void (*Telegram_Manejador)(const Telegram_Mensaje& mensaje);

/**
 * @brief Preparar el cliente HTTPS y descartar mensajes acumulados.
 * @pre Red conectada.
 */
void Telegram_Iniciar(void);

/** @brief Enviar un mensaje de texto. */
void Telegram_EnviarMensaje(const char* texto);

/**
 * @brief Enviar una foto JPEG.
 * @return true si Telegram respondio.
 */
bool Telegram_EnviarFoto(const uint8_t* datos, size_t largo);

/** @brief Leer los mensajes nuevos y pasar cada uno al manejador. */
void Telegram_AtenderMensajes(Telegram_Manejador manejador);

/** @brief true si el mensaje viene del CHAT_ID autorizado. */
bool Telegram_ChatAutorizado(const Telegram_Mensaje& mensaje);

/**
 * @brief Obtener la URL de descarga de un archivo enviado al bot.
 * @return URL completa, o cadena vacia si fallo.
 */
String Telegram_ObtenerUrlArchivo(const String& archivoId);
