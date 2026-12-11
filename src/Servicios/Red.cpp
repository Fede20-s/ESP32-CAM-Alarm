/**
 * @file Red.cpp
 * @brief Conexion WiFi con las credenciales de config.h.
 */
#include "Red.h"
#include "ModuloWiFi.h"
#include "Parametros.h"
#include "config.h"

bool Red_Iniciar(void)
{
    return ModuloWiFi_Conectar(WIFI_SSID, WIFI_PASSWORD, WIFI_INTENTOS);
}

bool Red_Conectada(void)
{
    return ModuloWiFi_Conectado();
}

void Red_Reconectar(void)
{
    ModuloWiFi_Reconectar();
}
