/**
 * @file Telegram.cpp
 * @brief Bot sobre UniversalTelegramBot y la API HTTPS de Telegram.
 */
#include "Telegram.h"
#include "Log.h"
#include "Parametros.h"
#include "config.h"
#include <ArduinoJson.h>
#include <HTTPClient.h>
#include <UniversalTelegramBot.h>
#include <WiFiClientSecure.h>

/** @brief Cliente HTTPS compartido por todos los pedidos a la API. */
static WiFiClientSecure     Telegram_Cliente;

/** @brief Bot de la biblioteca: se usa solo para enviar texto y fotos. */
static UniversalTelegramBot Telegram_Bot(BOT_TOKEN, Telegram_Cliente);

/** @brief update_id del proximo mensaje a pedir (los anteriores quedan leidos). */
static uint32_t Telegram_ProximoUpdate = 0;

// ── Envio de foto por bytes (sendPhotoByBinary usa callbacks) ──
static const uint8_t* Telegram_FotoDatos    = nullptr;
static size_t         Telegram_FotoLargo    = 0;
static size_t         Telegram_FotoEnviados = 0;

/** @brief Callback de sendPhotoByBinary: quedan bytes por enviar. */
static bool Telegram_FotoHayMasDatos()
{
    return Telegram_FotoEnviados < Telegram_FotoLargo;
}

/** @brief Callback de sendPhotoByBinary: siguiente byte de la foto. */
static byte Telegram_FotoSiguienteByte()
{
    return Telegram_FotoDatos[Telegram_FotoEnviados++];
}


// ════════════════════════════════════════════════════════════
//  PEDIDOS A LA API
// ════════════════════════════════════════════════════════════

/**
 * @brief Hacer un GET a un metodo de la API y devolver el cuerpo de la respuesta.
 * @param metodoYParametros Por ejemplo "getUpdates?offset=10".
 * @param[out] respuesta Cuerpo JSON; solo se escribe si retorna true.
 * @return false si no hubo respuesta HTTP 200.
 */
static bool Telegram_Pedir(const String& metodoYParametros, String& respuesta)
{
    String url = "https://api.telegram.org/bot";
    url += BOT_TOKEN;
    url += "/";
    url += metodoYParametros;

    HTTPClient http;
    http.begin(Telegram_Cliente, url);
    http.setTimeout(TELEGRAM_TIMEOUT_MS);
    int code = http.GET();
    if (code != HTTP_CODE_OK) {
        // No se registra la URL: contiene el token del bot
        Log_Printf("[TELEGRAM] HTTP error: %d\n", code);
        http.end();
        return false;
    }
    respuesta = http.getString();
    http.end();
    return true;
}

/**
 * @brief Pedir mensajes nuevos a getUpdates, filtrando solo los campos usados.
 * @param offset Primer update_id a pedir; -1 pide solo el ultimo.
 * @param limite Cantidad maxima de mensajes.
 * @param[out] doc Documento JSON donde queda la respuesta.
 * @return false si fallo el pedido o la respuesta no es valida.
 */
static bool Telegram_PedirActualizaciones(long offset, int limite, DynamicJsonDocument& doc)
{
    String respuesta;
    String parametros = "getUpdates?timeout=0&limit=";
    parametros += limite;
    parametros += "&offset=";
    parametros += offset;
    if (!Telegram_Pedir(parametros, respuesta)) {
        return false;
    }

    // Filtro: ArduinoJson descarta todo lo que no figure aca y ahorra memoria
    StaticJsonDocument<256> filtro;
    filtro["ok"] = true;
    JsonObject actualizacion = filtro["result"].createNestedObject();
    actualizacion["update_id"] = true;
    JsonObject mensaje = actualizacion.createNestedObject("message");
    mensaje["chat"]["id"]          = true;
    mensaje["from"]["first_name"]  = true;
    mensaje["text"]                = true;
    mensaje["voice"]["file_id"]    = true;
    mensaje["audio"]["file_id"]    = true;

    DeserializationError error = deserializeJson(doc, respuesta, DeserializationOption::Filter(filtro));
    if (error || !doc["ok"]) {
        Log_Printf("[TELEGRAM] getUpdates invalido: %s\n", error.c_str());
        return false;
    }
    return true;
}

/** @brief Convertir un valor JSON (texto o numero) a String. */
static String Telegram_ComoTexto(JsonVariantConst valor)
{
    if (valor.isNull()) {
        return "";
    }
    if (valor.is<const char*>()) {
        return valor.as<const char*>();
    }
    String texto;
    serializeJson(valor, texto);   // numeros, por ejemplo el chat_id
    return texto;
}

/** @brief Armar un Telegram_Mensaje a partir del objeto "message" de la API. */
static Telegram_Mensaje Telegram_Convertir(JsonObjectConst msg)
{
    Telegram_Mensaje m;
    m.chatId    = Telegram_ComoTexto(msg["chat"]["id"]);
    m.remitente = Telegram_ComoTexto(msg["from"]["first_name"]);
    m.texto     = Telegram_ComoTexto(msg["text"]);
    m.archivoId = "";
    m.tipo      = TELEGRAM_OTRO;

    if (!msg["voice"].isNull()) {
        m.tipo      = TELEGRAM_VOZ;
        m.archivoId = Telegram_ComoTexto(msg["voice"]["file_id"]);
    } else if (!msg["audio"].isNull()) {
        m.tipo      = TELEGRAM_AUDIO;
        m.archivoId = Telegram_ComoTexto(msg["audio"]["file_id"]);
    } else if (m.texto.length() > 0) {
        m.tipo = TELEGRAM_TEXTO;
    }
    return m;
}


// ════════════════════════════════════════════════════════════
//  FUNCIONES PUBLICAS
// ════════════════════════════════════════════════════════════

void Telegram_Iniciar(void)
{
    // HTTPS sin verificacion de certificado (suficiente para prototipo)
    Telegram_Cliente.setInsecure();

    // Descartar mensajes acumulados: offset=-1 devuelve solo el ultimo,
    // y pedir desde el siguiente marca todos como leidos.
    DynamicJsonDocument doc(TELEGRAM_JSON_BYTES);
    if (Telegram_PedirActualizaciones(-1, 1, doc)) {
        JsonArrayConst resultado = doc["result"];
        if (resultado.size() > 0) {
            Telegram_ProximoUpdate = resultado[0]["update_id"].as<uint32_t>() + 1;
        }
    }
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
    DynamicJsonDocument doc(TELEGRAM_JSON_BYTES);
    if (!Telegram_PedirActualizaciones(Telegram_ProximoUpdate, TELEGRAM_LIMITE, doc)) {
        return;
    }

    for (JsonObjectConst actualizacion : doc["result"].as<JsonArrayConst>()) {
        // Avanzar antes de atender: si el manejador falla, el mensaje no se repite
        Telegram_ProximoUpdate = actualizacion["update_id"].as<uint32_t>() + 1;

        JsonObjectConst msg = actualizacion["message"];
        if (msg.isNull()) {
            continue;   // mensaje editado, de canal, etc.
        }
        manejador(Telegram_Convertir(msg));
    }
}

bool Telegram_ChatAutorizado(const Telegram_Mensaje& mensaje)
{
    return mensaje.chatId == String(CHAT_ID);
}

String Telegram_ObtenerUrlArchivo(const String& archivoId)
{
    String respuesta;
    if (!Telegram_Pedir("getFile?file_id=" + archivoId, respuesta)) {
        return "";
    }

    DynamicJsonDocument doc(1024);
    if (deserializeJson(doc, respuesta) || !doc["ok"]) {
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
