// ============================================================
//  main.cpp  -  Alarma Inteligente ESP32-CAM + Telegram + DFPlayer
//  Framework: Arduino (PlatformIO)
// ============================================================

#include <Arduino.h>
#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <HTTPClient.h>
#include "esp_camera.h"
#include <UniversalTelegramBot.h>
#include <ArduinoJson.h>
#include <DFPlayerMini_Fast.h>
#include <SD_MMC.h>
#include "config.h"

// ── Objetos globales ─────────────────────────────────────────
// Objeto renombrado 'player' para evitar conflicto con el namespace
// interno 'dfplayer' que tiene DFPlayerMini_Fast
WiFiClientSecure clienteSeguro;
UniversalTelegramBot bot(BOT_TOKEN, clienteSeguro);
DFPlayerMini_Fast  player;

// ── Buffer para envio de foto por chunks (requerido por sendPhotoByBinary) ──
camera_fb_t*  fotoBuffer   = nullptr;
int           fotoBytesEnviados = 0;

bool isMoreDataAvailable() {
    return (fotoBuffer->len - fotoBytesEnviados) > 0;
}

byte getNextByte() {
    return fotoBuffer->buf[fotoBytesEnviados++];
}

// ── Estado interno ───────────────────────────────────────────
unsigned long ultimoBoton = 0;
unsigned long ultimoPoll  = 0;

// ── Pines camara AI-Thinker ESP32-CAM ────────────────────────
#define PWDN_GPIO_NUM     32
#define RESET_GPIO_NUM    -1
#define XCLK_GPIO_NUM      0
#define SIOD_GPIO_NUM     26
#define SIOC_GPIO_NUM     27
#define Y9_GPIO_NUM       35
#define Y8_GPIO_NUM       34
#define Y7_GPIO_NUM       39
#define Y6_GPIO_NUM       36
#define Y5_GPIO_NUM       21
#define Y4_GPIO_NUM       19
#define Y3_GPIO_NUM       18
#define Y2_GPIO_NUM        5
#define VSYNC_GPIO_NUM    25
#define HREF_GPIO_NUM     23
#define PCLK_GPIO_NUM     22


// ════════════════════════════════════════════════════════════
//  CAMARA
// ════════════════════════════════════════════════════════════

bool iniciarCamara() {
    camera_config_t config;
    config.ledc_channel  = LEDC_CHANNEL_0;
    config.ledc_timer    = LEDC_TIMER_0;
    config.pin_d0        = Y2_GPIO_NUM;
    config.pin_d1        = Y3_GPIO_NUM;
    config.pin_d2        = Y4_GPIO_NUM;
    config.pin_d3        = Y5_GPIO_NUM;
    config.pin_d4        = Y6_GPIO_NUM;
    config.pin_d5        = Y7_GPIO_NUM;
    config.pin_d6        = Y8_GPIO_NUM;
    config.pin_d7        = Y9_GPIO_NUM;
    config.pin_xclk      = XCLK_GPIO_NUM;
    config.pin_pclk      = PCLK_GPIO_NUM;
    config.pin_vsync     = VSYNC_GPIO_NUM;
    config.pin_href      = HREF_GPIO_NUM;
    config.pin_sccb_sda  = SIOD_GPIO_NUM;  // nombre actualizado (sin deprecation)
    config.pin_sccb_scl  = SIOC_GPIO_NUM;
    config.pin_pwdn      = PWDN_GPIO_NUM;
    config.pin_reset     = RESET_GPIO_NUM;
    config.xclk_freq_hz  = 20000000;
    config.pixel_format  = PIXFORMAT_JPEG;

    if (psramFound()) {
        config.frame_size   = FRAMESIZE_SVGA;
        config.jpeg_quality = 10;
        config.fb_count     = 2;
    } else {
        config.frame_size   = FRAMESIZE_VGA;
        config.jpeg_quality = 12;
        config.fb_count     = 1;
    }

    esp_err_t err = esp_camera_init(&config);
    if (err != ESP_OK) {
        Serial.printf("[CAM] Error al iniciar: 0x%x\n", err);
        return false;
    }

    sensor_t* s = esp_camera_sensor_get();
    s->set_whitebal(s, 1);
    s->set_awb_gain(s, 1);
    s->set_exposure_ctrl(s, 1);
    s->set_gain_ctrl(s, 1);

    Serial.println("[CAM] OK");
    return true;
}

bool capturarYEnviarFoto() {
    Serial.println("[CAM] Capturando...");

    fotoBuffer = esp_camera_fb_get();
    if (!fotoBuffer) {
        Serial.println("[CAM] Error al capturar");
        bot.sendMessage(CHAT_ID, "Error al capturar imagen", "");
        return false;
    }

    Serial.printf("[CAM] %u bytes\n", fotoBuffer->len);
    fotoBytesEnviados = 0;

    // sendPhotoByBinary requiere callbacks byte a byte
    // Firma: (chat_id, contentType, fileSize, isMoreDataAvail, getNextByte, nullptr, nullptr)
    String resp = bot.sendPhotoByBinary(
        CHAT_ID,
       "image/jpeg",
        fotoBuffer->len,
        isMoreDataAvailable,
        getNextByte,   // pos 5: GetNextByte
        nullptr,       // pos 6: GetNextBuffer (no usado)
        nullptr        // pos 7: getFileLength (no usado)
    );

    esp_camera_fb_return(fotoBuffer);
    fotoBuffer = nullptr;

    if (resp.length() > 0) {
        Serial.println("[TELEGRAM] Foto enviada OK");
        bot.sendMessage(CHAT_ID,
            "Alerta activada!\n"
            "Responde con una nota de voz para reproducirla en el speaker.\n"
            "O escribe /reproducir para repetir el ultimo audio.",
            "");
        return true;
    }

    Serial.println("[TELEGRAM] Error al enviar foto");
    return false;
}


// ════════════════════════════════════════════════════════════
//  DESCARGA DE AUDIO DESDE TELEGRAM
// ════════════════════════════════════════════════════════════

String obtenerUrlArchivo(const String& fileId) {
    String url = "https://api.telegram.org/bot";
    url += BOT_TOKEN;
    url += "/getFile?file_id=";
    url += fileId;

    HTTPClient http;
    http.begin(clienteSeguro, url);
    int code = http.GET();

    if (code != HTTP_CODE_OK) {
        Serial.printf("[GETFILE] HTTP error: %d\n", code);
        http.end();
        return "";
    }

    String payload = http.getString();
    http.end();

    DynamicJsonDocument doc(1024);
    if (deserializeJson(doc, payload) || !doc["ok"]) {
        Serial.println("[GETFILE] JSON error");
        return "";
    }

    String filePath = doc["result"]["file_path"].as<String>();
    String urlDesc  = "https://api.telegram.org/file/bot";
    urlDesc += BOT_TOKEN;
    urlDesc += "/";
    urlDesc += filePath;

    Serial.printf("[GETFILE] path: %s\n", filePath.c_str());
    return urlDesc;
}

bool descargarEnSD(const String& url, const String& ruta) {
    Serial.printf("[DL] %s\n", url.c_str());

    HTTPClient http;
    http.begin(url);
    http.setTimeout(DESCARGA_TIMEOUT_MS);
    int code = http.GET();

    if (code != HTTP_CODE_OK) {
        Serial.printf("[DL] HTTP error: %d\n", code);
        http.end();
        return false;
    }

    int fileSize = http.getSize();
    Serial.printf("[DL] Tamano: %d bytes\n", fileSize);

    File f = SD_MMC.open(ruta, FILE_WRITE);
    if (!f) {
        Serial.println("[DL] No se pudo abrir archivo en SD");
        http.end();
        return false;
    }

    WiFiClient* stream = http.getStreamPtr();
    uint8_t buf[1024];
    int total = 0;
    unsigned long t0 = millis();

    while (http.connected() && (fileSize > 0 || fileSize == -1)) {
        size_t avail = stream->available();
        if (avail) {
            int n = stream->readBytes(buf, min((size_t)sizeof(buf), avail));
            f.write(buf, n);
            total += n;
            if (fileSize > 0) fileSize -= n;
        }
        if (millis() - t0 > DESCARGA_TIMEOUT_MS) {
            Serial.println("[DL] Timeout");
            break;
        }
        delay(1);
    }

    f.close();
    http.end();
    Serial.printf("[DL] %d bytes escritos\n", total);
    return total > 0;
}


// ════════════════════════════════════════════════════════════
//  PROCESAMIENTO DE MENSAJES TELEGRAM
// ════════════════════════════════════════════════════════════

void procesarMensaje(const telegramMessage& msg) {
    Serial.printf("[BOT] De %s | tipo: %s | texto: %s\n",
        msg.from_name.c_str(), msg.type.c_str(), msg.text.c_str());

    if (msg.chat_id != String(CHAT_ID)) {
        Serial.println("[BOT] Chat no autorizado");
        return;
    }

    // Comando de texto
    if (msg.type == "message") {
        if (msg.text == "/reproducir") {
            bot.sendMessage(CHAT_ID, "Reproduciendo ultimo audio...", "");
            player.playFolder(AUDIO_CARPETA, AUDIO_PISTA);
        } else {
            bot.sendMessage(CHAT_ID,
                "Envia una nota de voz para reproducirla en el speaker.\n"
                "/reproducir para repetir el ultimo audio guardado.", "");
        }
        return;
    }

    // Nota de voz o audio adjunto
    // En UniversalTelegramBot v1.3.0, msg.hasDocument=true y el file_id
    // viene en msg.file_path cuando el mensaje tiene adjunto
    if (msg.type == "voice" || msg.type == "audio") {
        String fileId = "";

        // file_path contiene el file_id en esta version de la libreria
        if (msg.hasDocument) {
            fileId = msg.file_path;
        }

        // Fallback: buscar en el texto del JSON si file_path esta vacio
        // La libreria pone datos extra en msg.text para mensajes no-texto
        if (fileId.length() == 0 && msg.text.length() > 0) {
            // Intentar parsear el JSON crudo que a veces viene en msg.text
            DynamicJsonDocument doc(2048);
            if (!deserializeJson(doc, msg.text)) {
                if (doc.containsKey("file_id")) {
                    fileId = doc["file_id"].as<String>();
                }
            }
        }

        if (fileId.length() == 0) {
            Serial.println("[BOT] No se pudo obtener file_id");
            bot.sendMessage(CHAT_ID,
                "Recibi el audio pero no pude procesarlo.\n"
                "Intenta enviarlo como ARCHIVO de audio (no nota de voz).",
                "");
            return;
        }

        Serial.printf("[BOT] file_id: %s\n", fileId.c_str());
        bot.sendMessage(CHAT_ID, "Descargando audio...", "");

        String urlAudio = obtenerUrlArchivo(fileId);
        if (urlAudio.length() == 0) {
            bot.sendMessage(CHAT_ID, "Error al obtener URL del audio", "");
            return;
        }

        // Guardar en SD como /01/001.mp3 (DFPlayer necesita carpetas numeradas)
        bool ok = descargarEnSD(urlAudio, "/01/001.mp3");
        if (!ok) {
            bot.sendMessage(CHAT_ID, "Error al guardar audio en SD", "");
            return;
        }

        delay(300);
        Serial.println("[PLAYER] Reproduciendo...");
        player.playFolder(AUDIO_CARPETA, AUDIO_PISTA);
        bot.sendMessage(CHAT_ID, "Reproduciendo en el speaker!", "");
    }
}


// ════════════════════════════════════════════════════════════
//  SETUP
// ════════════════════════════════════════════════════════════

void setup() {
    Serial.begin(115200);
    Serial.println("\n[BOOT] Iniciando alarma...");

    // Pulsador con pull-up interno (LOW cuando presionado)
    pinMode(PIN_BOTON, INPUT_PULLUP);

    // DFPlayer en Serial2 (sin debug para no saturar el Serial principal)
    Serial2.begin(9600, SERIAL_8N1, DFPLAYER_RX_PIN, DFPLAYER_TX_PIN);
    if (!player.begin(Serial2, false)) {
        Serial.println("[PLAYER] Error — verificar SD y cableado del DFPlayer");
    } else {
        Serial.println("[PLAYER] OK");
        player.volume(DFPLAYER_VOLUMEN);
    }

    // SD card para guardar el audio descargado
    if (!SD_MMC.begin()) {
        Serial.println("[SD] Error al montar SD");
    } else {
        Serial.println("[SD] SD OK");
        if (!SD_MMC.exists("/01")) {
            SD_MMC.mkdir("/01");
            Serial.println("[SD] Carpeta /01 creada");
        }
    }

    // Camara
    if (!iniciarCamara()) {
        Serial.println("[BOOT] Fallo en camara — reiniciando");
        delay(5000);
        ESP.restart();
    }

    // WiFi
    Serial.printf("[WIFI] Conectando a %s", WIFI_SSID);
    WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
    int intentos = 0;
    while (WiFi.status() != WL_CONNECTED && intentos < 30) {
        delay(500);
        Serial.print(".");
        intentos++;
    }
    if (WiFi.status() != WL_CONNECTED) {
        Serial.println("\n[WIFI] Fallo — reiniciando");
        ESP.restart();
    }
    Serial.printf("\n[WIFI] IP: %s\n", WiFi.localIP().toString().c_str());

    // HTTPS sin verificacion de cert (suficiente para prototipo)
    clienteSeguro.setInsecure();

    // Descartar mensajes acumulados
    bot.getUpdates(bot.last_message_received + 1);

    Serial.println("[BOOT] Listo.");
    bot.sendMessage(CHAT_ID, "Alarma en linea!", "");
}


// ════════════════════════════════════════════════════════════
//  LOOP
// ════════════════════════════════════════════════════════════

void loop() {
    unsigned long ahora = millis();

    // Pulsador
    if (digitalRead(PIN_BOTON) == LOW && (ahora - ultimoBoton) > DEBOUNCE_MS) {
        ultimoBoton = ahora;
        Serial.println("[BOTON] Presionado");
        capturarYEnviarFoto();
    }

    // Polling Telegram
    if (ahora - ultimoPoll > TELEGRAM_POLL_MS) {
        ultimoPoll = ahora;

        if (WiFi.status() != WL_CONNECTED) {
            WiFi.reconnect();
            return;
        }

        int n = bot.getUpdates(bot.last_message_received + 1);
        while (n) {
            for (int i = 0; i < n; i++) {
                procesarMensaje(bot.messages[i]);
            }
            n = bot.getUpdates(bot.last_message_received + 1);
        }
    }

    // Estado del DFPlayer (DFPlayerMini_Fast usa isPlaying())
    // No usamos available()/readType() — esa es la API de DFRobotDFPlayerMini
    // Esta libreria solo expone player.isPlaying() para saber si sigue sonando
}