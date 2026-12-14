/**
 * @file main.cpp
 * @brief Alarma inteligente ESP32-CAM + Telegram + amplificador MAX98357A.
 * @details Al presionar el pulsador envia una foto a Telegram. Las notas de voz
 * y audios que se respondan por Telegram se reproducen en el parlante por
 * streaming, sin guardarlos en la placa. Esta capa solo usa servicios: no
 * conoce pines, bibliotecas ni hardware.
 */
#include "Alerta.h"
#include "Log.h"
#include "Parametros.h"
#include "Red.h"
#include "Sistema.h"
#include "Telegram.h"
#include "Timbre.h"
#include "Voz.h"

/** @brief Momento (ms) de la ultima consulta a Telegram. */
static unsigned long ultimoPoll = 0;


// ════════════════════════════════════════════════════════════
//  PROCESAMIENTO DE MENSAJES TELEGRAM
// ════════════════════════════════════════════════════════════

/** @brief Responder a un mensaje de texto (comandos). */
static void atenderTexto(const Telegram_Mensaje& msg)
{
    if (msg.texto == "/reproducir") {
        if (Voz_RepetirUltima()) {
            Telegram_EnviarMensaje("Reproduciendo el ultimo audio...");
        } else {
            Telegram_EnviarMensaje(
                "No hay un audio para repetir: Telegram mantiene cada audio "
                "disponible solo durante una hora. Envia uno nuevo.");
        }
    } else {
        Telegram_EnviarMensaje(
            "Envia una nota de voz o un audio para reproducirlo en el parlante.\n"
            "/reproducir repite el ultimo audio (hasta una hora despues).");
    }
}

/** @brief Reproducir una nota de voz o un archivo de audio. */
static void atenderAudio(const Telegram_Mensaje& msg)
{
    if (msg.archivoId.length() == 0) {
        Log_Println("[BOT] Audio sin file_id");
        Telegram_EnviarMensaje("Recibi el audio pero no pude procesarlo.");
        return;
    }

    Log_Printf("[BOT] file_id: %s\n", msg.archivoId.c_str());
    String urlAudio = Telegram_ObtenerUrlArchivo(msg.archivoId);
    if (urlAudio.length() == 0) {
        Telegram_EnviarMensaje("Error al obtener el audio de Telegram");
        return;
    }

    // Se avisa antes de reproducir: mientras suena no se consulta Telegram
    Telegram_EnviarMensaje("Reproduciendo en el parlante!");
    if (!Voz_Reproducir(urlAudio)) {
        Telegram_EnviarMensaje("No se pudo reproducir el audio");
    }
}

/** @brief Manejador de cada mensaje recibido por el bot. */
static void procesarMensaje(const Telegram_Mensaje& msg)
{
    Log_Printf("[BOT] De %s | tipo: %d | texto: %s\n",
        msg.remitente.c_str(), (int)msg.tipo, msg.texto.c_str());

    if (!Telegram_ChatAutorizado(msg)) {
        Log_Println("[BOT] Chat no autorizado");
        return;
    }

    switch (msg.tipo) {
        case TELEGRAM_TEXTO:
            atenderTexto(msg);
            break;
        case TELEGRAM_VOZ:
        case TELEGRAM_AUDIO:
            atenderAudio(msg);
            break;
        default:
            break;   // fotos, stickers, etc.: se ignoran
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

    if (!Voz_Iniciar()) {
        Log_Println("[BOOT] Sin audio: revisar pines I2S");
    }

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
    // El audio necesita atencion en cada vuelta para no cortarse
    Voz_Procesar();

    unsigned long ahora = Sistema_Millis();

    // Pulsador: la foto tiene prioridad sobre el audio en curso
    if (Timbre_Presionado(ahora)) {
        Log_Println("[BOTON] Presionado");
        if (Voz_Reproduciendo()) {
            Voz_Detener();
        }
        Alerta_Enviar();
    }

    // Mientras suena un audio no se consulta Telegram: cada consulta HTTPS
    // demora y cortaria la reproduccion.
    if (Voz_Reproduciendo()) {
        return;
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
