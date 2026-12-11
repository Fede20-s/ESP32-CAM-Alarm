/**
 * @file Audio.cpp
 * @brief Descarga HTTP a la SD y reproduccion con el DFPlayer.
 */
#include "Audio.h"
#include "Log.h"
#include "MemoriaSD.h"
#include "Parametros.h"
#include "Reproductor.h"
#include "Sistema.h"
#include <HTTPClient.h>

void Audio_Iniciar(void)
{
    Reproductor_Iniciar();

    // La SD guarda el audio descargado (el DFPlayer necesita carpetas numeradas)
    MemoriaSD_Iniciar(AUDIO_DIRECTORIO);
}

bool Audio_Descargar(const String& url)
{
    Log_Printf("[DL] %s\n", url.c_str());

    HTTPClient http;
    http.begin(url);
    http.setTimeout(DESCARGA_TIMEOUT_MS);
    int code = http.GET();

    if (code != HTTP_CODE_OK) {
        Log_Printf("[DL] HTTP error: %d\n", code);
        http.end();
        return false;
    }

    int fileSize = http.getSize();
    Log_Printf("[DL] Tamano: %d bytes\n", fileSize);

    File f = MemoriaSD_AbrirEscritura(AUDIO_RUTA);
    if (!f) {
        Log_Println("[DL] No se pudo abrir archivo en SD");
        http.end();
        return false;
    }

    WiFiClient* stream = http.getStreamPtr();
    uint8_t buf[1024];
    int total = 0;
    unsigned long t0 = Sistema_Millis();

    while (http.connected() && (fileSize > 0 || fileSize == -1)) {
        size_t avail = stream->available();
        if (avail) {
            int n = stream->readBytes(buf, min((size_t)sizeof(buf), avail));
            f.write(buf, n);
            total += n;
            if (fileSize > 0) fileSize -= n;
        }
        if (Sistema_Millis() - t0 > DESCARGA_TIMEOUT_MS) {
            Log_Println("[DL] Timeout");
            break;
        }
        Sistema_Esperar(1);
    }

    f.close();
    http.end();
    Log_Printf("[DL] %d bytes escritos\n", total);
    return total > 0;
}

void Audio_Reproducir(void)
{
    Reproductor_Reproducir(AUDIO_CARPETA, AUDIO_PISTA);
}
