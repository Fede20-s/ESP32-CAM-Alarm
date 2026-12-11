/**
 * @file ModuloWiFi.cpp
 * @brief Conexion bloqueante con reintentos sobre el radio WiFi del ESP32.
 */
#include "ModuloWiFi.h"
#include "HAL_Sistema.h"
#include "HAL_WiFi.h"
#include "Log.h"

bool ModuloWiFi_Conectar(const char* ssid, const char* clave, int intentos)
{
    Log_Printf("[WIFI] Conectando a %s", ssid);
    HAL_WiFi_Iniciar(ssid, clave);

    int intento = 0;
    while (!HAL_WiFi_Conectado() && intento < intentos) {
        HAL_Sistema_Esperar(500);
        Log_Print(".");
        intento++;
    }
    if (!HAL_WiFi_Conectado()) {
        return false;
    }

    Log_Printf("\n[WIFI] IP: %s\n", HAL_WiFi_IP().c_str());
    return true;
}

bool ModuloWiFi_Conectado(void)
{
    return HAL_WiFi_Conectado();
}

void ModuloWiFi_Reconectar(void)
{
    HAL_WiFi_Reconectar();
}
