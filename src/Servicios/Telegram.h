/**
 * @file Telegram.h
 * @brief Bot de Telegram: mensajes, fotos y archivos recibidos.
 * @details Todos los envios van al CHAT_ID de config.h. Los envios usan
 *          UniversalTelegramBot; la lectura de mensajes consulta getUpdates
 *          directamente, porque esa biblioteca no informa las notas de voz.
 */
#pragma once
#include <Arduino.h>

/** @brief Clase de mensaje recibido. */
typedef enum {
    TELEGRAM_TEXTO,   /**< Mensaje de texto o comando. */
    TELEGRAM_VOZ,     /**< Nota de voz (OGG/Opus). */
    TELEGRAM_AUDIO,   /**< Archivo de audio (MP3, M4A, ...). */
    TELEGRAM_OTRO     /**< Foto, sticker, documento u otro: no se atiende. */
} Telegram_Tipo;

/** @brief Mensaje recibido, independiente de la biblioteca del bot. */
typedef struct {
    String        chatId;     /**< Chat que lo envio. */
    String        remitente;  /**< Nombre de quien lo envio. */
    Telegram_Tipo tipo;       /**< Clase de mensaje. */
    String        texto;      /**< Texto del mensaje (vacio si no es texto). */
    String        archivoId;  /**< file_id del audio (solo TELEGRAM_VOZ / TELEGRAM_AUDIO). */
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

/**
 * @brief Leer los mensajes nuevos y pasar cada uno al manejador.
 * @details Pide hasta TELEGRAM_LIMITE mensajes por vez a getUpdates y marca
 *          como leidos los que procesa.
 */
void Telegram_AtenderMensajes(Telegram_Manejador manejador);

/** @brief true si el mensaje viene del CHAT_ID autorizado. */
bool Telegram_ChatAutorizado(const Telegram_Mensaje& mensaje);

/**
 * @brief Obtener la URL de descarga de un archivo enviado al bot (API getFile).
 * @return URL completa, o cadena vacia si fallo.
 */
String Telegram_ObtenerUrlArchivo(const String& archivoId);
