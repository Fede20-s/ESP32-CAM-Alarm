/**
 * @file Alerta.cpp
 * @brief Captura con la camara y envio por Telegram.
 */
#include "Alerta.h"
#include "Camara.h"
#include "Log.h"
#include "Telegram.h"

bool Alerta_Iniciar(void)
{
    return Camara_Iniciar();
}

bool Alerta_Enviar(void)
{
    Camara_Foto foto;
    if (!Camara_Capturar(&foto)) {
        Telegram_EnviarMensaje("Error al capturar imagen");
        return false;
    }

    bool enviada = Telegram_EnviarFoto(foto.datos, foto.largo);
    Camara_Liberar();

    if (enviada) {
        Log_Println("[TELEGRAM] Foto enviada OK");
        Telegram_EnviarMensaje(
            "Alerta activada!\n"
            "Responde con una nota de voz para reproducirla en el speaker.\n"
            "O escribe /reproducir para repetir el ultimo audio.");
        return true;
    }

    Log_Println("[TELEGRAM] Error al enviar foto");
    return false;
}
