/**
 * @file Log.cpp
 * @brief Consola de depuracion sobre Serial (UART0).
 */
#include "Log.h"
#include <Arduino.h>
#include <stdarg.h>

void Log_Iniciar(uint32_t baudios)
{
    Serial.begin(baudios);
}

void Log_Print(const char* texto)
{
    Serial.print(texto);
}

void Log_Println(const char* texto)
{
    Serial.println(texto);
}

void Log_Printf(const char* formato, ...)
{
    // Mismo criterio que Print::printf: buffer local y heap si no alcanza
    char local[64];
    va_list args;
    va_start(args, formato);
    va_list copia;
    va_copy(copia, args);
    int largo = vsnprintf(local, sizeof(local), formato, copia);
    va_end(copia);

    if (largo < 0) {
        va_end(args);
        return;
    }
    if ((size_t)largo < sizeof(local)) {
        Serial.write((const uint8_t*)local, largo);
        va_end(args);
        return;
    }

    char* buffer = (char*)malloc(largo + 1);
    if (buffer) {
        vsnprintf(buffer, largo + 1, formato, args);
        Serial.write((const uint8_t*)buffer, largo);
        free(buffer);
    }
    va_end(args);
}
