/**
 * @file Alerta.h
 * @brief Alerta de visita: foto de la camara enviada por Telegram.
 */
#pragma once

#include <stdbool.h>

/** @brief Iniciar la camara. @return false si fallo. */
bool Alerta_Iniciar(void);

/**
 * @brief Sacar una foto y enviarla por Telegram junto con las instrucciones.
 * @return true si la foto se envio.
 */
bool Alerta_Enviar(void);
