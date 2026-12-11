/**
 * @file main.cpp
 * @brief Alarma inteligente ESP32-CAM + Telegram + DFPlayer Mini.
 * @details Al presionar el pulsador envia una foto a Telegram. Las notas de voz
 * que se respondan por Telegram se descargan a la SD y se reproducen en el
 * parlante. Esta capa solo usa servicios: no conoce pines, bibliotecas ni hardware.
 */
#include "Alerta.h"
#include "Audio.h"
#include "Log.h"
#include "Parametros.h"
#include "Red.h"
#include "Sistema.h"
#include "Telegram.h"
#include "Timbre.h"

/** @brief Momento (ms) de la ultima consulta a Telegram. */
static unsigned long ultimoPoll = 0;


// ════════════════════════════════════════════════════════════
//  PROCESAMIENTO DE MENSAJES TELEGRAM
// ════════════════════════════════════════════════════════════

/** @brief Responder a un mensaje de texto (comandos). */
static void atenderTexto(const Telegram_Mensaje& msg)
{
    if (msg.texto == "/reproducir") {
        Telegram_EnviarMensaje("Reproduciendo ultimo audio...");
        Audio_Reproducir();
    } else {
        Telegram_EnviarMensaje(
            "Envia una nota de voz para reproducirla en el speaker.\n"
            "/reproducir para repetir el ultimo audio guardado.");
    }
}

/** @brief Descargar una nota de voz o audio y reproducirla. */
static void atenderAudio(const Telegram_Mensaje& msg)
{
    if (msg.archivoId.length() == 0) {
        Log_Println("[BOT] No se pudo obtener file_id");
        Telegram_EnviarMensaje(
            "Recibi el audio pero no pude procesarlo.\n"
            "Intenta enviarlo como ARCHIVO de audio (no nota de voz).");
        return;
    }

    Log_Printf("[BOT] file_id: %s\n", msg.archivoId.c_str());
    Telegram_EnviarMensaje("Descargando audio...");

    String urlAudio = Telegram_ObtenerUrlArchivo(msg.archivoId);
    if (urlAudio.length() == 0) {
        Telegram_EnviarMensaje("Error al obtener URL del audio");
        return;
    }

    if (!Audio_Descargar(urlAudio)) {
        Telegram_EnviarMensaje("Error al guardar audio en SD");
        return;
    }

    Sistema_Esperar(300);
    Log_Println("[PLAYER] Reproduciendo...");
    Audio_Reproducir();
    Telegram_EnviarMensaje("Reproduciendo en el speaker!");
}

/** @brief Manejador de cada mensaje recibido por el bot. */
static void procesarMensaje(const Telegram_Mensaje& msg)
{
    Log_Printf("[BOT] De %s | tipo: %s | texto: %s\n",
        msg.remitente.c_str(), msg.tipo.c_str(), msg.texto.c_str());

    if (!Telegram_ChatAutorizado(msg)) {
        Log_Println("[BOT] Chat no autorizado");
        return;
    }

    if (msg.tipo == "message") {
        atenderTexto(msg);
    } else if (msg.tipo == "voice" || msg.tipo == "audio") {
        atenderAudio(msg);
    }
}


// ════════════════════════════════════════════════════════════
//  SETUP
// ════════════════════════════════════════════════════════════

void setup()
{
    Log_Iniciar(CONSOLA_BAUDIOS);
    Log_Println("\n[BOOT] Iniciando alarma...");

    Timbre_Iniciar();
    Audio_Iniciar();

    if (!Alerta_Iniciar()) {
        Log_Println("[BOOT] Fallo en camara — reiniciando");
        Sistema_Esperar(5000);
        Sistema_Reiniciar();
    }

    if (!Red_Iniciar()) {
        Log_Println("\n[WIFI] Fallo — reiniciando");
        Sistema_Reiniciar();
    }

    Telegram_Iniciar();

    Log_Println("[BOOT] Listo.");
    Telegram_EnviarMensaje("Alarma en linea!");
}


// ════════════════════════════════════════════════════════════
//  LOOP
// ════════════════════════════════════════════════════════════

void loop()
{
    unsigned long ahora = Sistema_Millis();

    // Pulsador: foto a Telegram
    if (Timbre_Presionado(ahora)) {
        Log_Println("[BOTON] Presionado");
        Alerta_Enviar();
    }

    // Polling a Telegram
    if (ahora - ultimoPoll > TELEGRAM_POLL_MS) {
        ultimoPoll = ahora;

        if (!Red_Conectada()) {
            Red_Reconectar();
            return;
        }

        Telegram_AtenderMensajes(procesarMensaje);
    }
}
