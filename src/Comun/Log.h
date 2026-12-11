/**
 * @file Log.h
 * @brief Mensajes de depuracion por la consola serie (USB).
 * @details Modulo transversal: lo puede usar cualquier capa.
 */
#pragma once

#include <stdint.h>

/** @brief Abrir la consola serie. */
void Log_Iniciar(uint32_t baudios);

/** @brief Escribir texto sin salto de linea. */
void Log_Print(const char* texto);

/** @brief Escribir texto seguido de un salto de linea. */
void Log_Println(const char* texto = "");

/** @brief Escribir texto con formato estilo printf. */
void Log_Printf(const char* formato, ...);
