/**
 * @file Voz.cpp
 * @brief Reproduccion por streaming y recuerdo del ultimo audio.
 */
#include "Voz.h"
#include "Amplificador.h"
#include "Log.h"
#include "Parametros.h"
#include "Sistema.h"

/** @brief Enlace del ultimo audio reproducido (vacio si no hubo ninguno). */
static String Voz_UltimaUrl = "";

/** @brief Momento (ms) en que se obtuvo Voz_UltimaUrl. */
static unsigned long Voz_UltimaUrlMs = 0;

bool Voz_Iniciar(void)
{
    return Amplificador_Iniciar();
}

bool Voz_Reproducir(const String& url)
{
    Voz_UltimaUrl   = url;
    Voz_UltimaUrlMs = Sistema_Millis();
    Log_Println("[VOZ] Reproduciendo audio recibido");
    return Amplificador_ReproducirUrl(url.c_str());
}

bool Voz_RepetirUltima(void)
{
    if (Voz_UltimaUrl.length() == 0) {
        Log_Println("[VOZ] No hay audio para repetir");
        return false;
    }
    if (Sistema_Millis() - Voz_UltimaUrlMs > VOZ_VALIDEZ_URL_MS) {
        Log_Println("[VOZ] El enlace del ultimo audio vencio");
        Voz_UltimaUrl = "";
        return false;
    }
    Log_Println("[VOZ] Repitiendo el ultimo audio");
    return Amplificador_ReproducirUrl(Voz_UltimaUrl.c_str());
}

void Voz_Detener(void)
{
    Amplificador_Detener();
}

bool Voz_Reproduciendo(void)
{
    return Amplificador_Reproduciendo();
}

void Voz_Procesar(void)
{
    Amplificador_Procesar();
}
