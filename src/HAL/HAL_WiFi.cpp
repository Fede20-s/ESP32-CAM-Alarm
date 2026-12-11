/**
 * @file HAL_WiFi.cpp
 * @brief Implementacion sobre la clase WiFi del core Arduino-ESP32.
 */
#include "HAL_WiFi.h"
#include <WiFi.h>

void HAL_WiFi_Iniciar(const char* ssid, const char* clave)
{
    WiFi.begin(ssid, clave);
}

bool HAL_WiFi_Conectado(void)
{
    return WiFi.status() == WL_CONNECTED;
}

void HAL_WiFi_Reconectar(void)
{
    WiFi.reconnect();
}

String HAL_WiFi_IP(void)
{
    return WiFi.localIP().toString();
}
