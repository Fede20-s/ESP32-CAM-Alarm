/**
 * @file Telegram.cpp
 * @brief Bot sobre UniversalTelegramBot y la API HTTPS de Telegram.
 */
#include "Telegram.h"
#include "Log.h"
#include "config.h"
#include <ArduinoJson.h>
#include <HTTPClient.h>
#include <UniversalTelegramBot.h>
#include <WiFiClientSecure.h>

static WiFiClientSecure     Telegram_Cliente;
static UniversalTelegramBot Telegram_Bot(BOT_TOKEN, Telegram_Cliente);

// ── Envio de foto por bytes (sendPhotoByBinary usa callbacks) ──
static const uint8_t* Telegram_FotoDatos    = nullptr;
static size_t         Telegram_FotoLargo    = 0;
static size_t         Telegram_FotoEnviados = 0;

static bool Telegram_FotoHayMasDatos()
{
    return Telegram_FotoEnviados < Telegram_FotoLargo;
}

static byte Telegram_FotoSiguienteByte()
{
    return Telegram_FotoDatos[Telegram_FotoEnviados++];
}

/**
 * @brief Obtener el file_id de una nota de voz o audio.
 * @details En UniversalTelegramBot V1.3.0, si el mensaje tiene adjunto
 * (hasDocument) el file_id viene en file_path. Si esta vacio, se intenta
 * parsear el JSON crudo que la biblioteca a veces deja en text.
 */
static String Telegram_ExtraerArchivoId(const telegramMessage& msg)
{
    String fileId = "";

    if (msg.hasDocument) {
        fileId = msg.file_path;
    }

    if (fileId.length() == 0 && msg.text.length() > 0) {
        DynamicJsonDocument doc(2048);
        if (!deserializeJson(doc, msg.text)) {
            if (doc.containsKey("file_id")) {
                fileId = doc["file_id"].as<String>();
            }
        }
    }
    return fileId;
}

void Telegram_Iniciar(void)
{
    // HTTPS sin verificacion de certificado (suficiente para prototipo)
    Telegram_Cliente.setInsecure();

    // Descartar mensajes acumulados
    Telegram_Bot.getUpdates(Telegram_Bot.last_message_received + 1);
}

void Telegram_EnviarMensaje(const char* texto)
{
    Telegram_Bot.sendMessage(CHAT_ID, texto, "");
}

bool Telegram_EnviarFoto(const uint8_t* datos, size_t largo)
{
    Telegram_FotoDatos    = datos;
    Telegram_FotoLargo    = largo;
    Telegram_FotoEnviados = 0;

    // Firma: (chat_id, contentType, fileSize, isMoreDataAvailable, getNextByte,
    //         getNextBuffer, getNextBufferLen)
    String resp = Telegram_Bot.sendPhotoByBinary(
        CHAT_ID,
        "image/jpeg",
        largo,
        Telegram_FotoHayMasDatos,
        Telegram_FotoSiguienteByte,
        nullptr,
        nullptr
    );

    Telegram_FotoDatos = nullptr;
    return resp.length() > 0;
}

void Telegram_AtenderMensajes(Telegram_Manejador manejador)
{
    int n = Telegram_Bot.getUpdates(Telegram_Bot.last_message_received + 1);
    while (n) {
        for (int i = 0; i < n; i++) {
            const telegramMessage& msg = Telegram_Bot.messages[i];

            Telegram_Mensaje mensaje;
            mensaje.chatId    = msg.chat_id;
            mensaje.remitente = msg.from_name;
            mensaje.tipo      = msg.type;
            mensaje.texto     = msg.text;
            if (msg.type == "voice" || msg.type == "audio") {
                mensaje.archivoId = Telegram_ExtraerArchivoId(msg);
            }

            manejador(mensaje);
        }
        n = Telegram_Bot.getUpdates(Telegram_Bot.last_message_received + 1);
    }
}

bool Telegram_ChatAutorizado(const Telegram_Mensaje& mensaje)
{
    return mensaje.chatId == String(CHAT_ID);
}

String Telegram_ObtenerUrlArchivo(const String& archivoId)
{
    String url = "https://api.telegram.org/bot";
    url += BOT_TOKEN;
    url += "/getFile?file_id=";
    url += archivoId;

    HTTPClient http;
    http.begin(Telegram_Cliente, url);
    int code = http.GET();

    if (code != HTTP_CODE_OK) {
        Log_Printf("[GETFILE] HTTP error: %d\n", code);
        http.end();
        return "";
    }

    String payload = http.getString();
    http.end();

    DynamicJsonDocument doc(1024);
    if (deserializeJson(doc, payload) || !doc["ok"]) {
        Log_Println("[GETFILE] JSON error");
        return "";
    }

    String filePath = doc["result"]["file_path"].as<String>();
    String urlDesc  = "https://api.telegram.org/file/bot";
    urlDesc += BOT_TOKEN;
    urlDesc += "/";
    urlDesc += filePath;

    Log_Printf("[GETFILE] path: %s\n", filePath.c_str());
    return urlDesc;
}
