/**
 * @file Amplificador.cpp
 * @brief MAX98357A sobre I2S con la biblioteca ESP32-audioI2S.
 */
#include "Amplificador.h"
#include "Log.h"
#include "Parametros.h"
#include "Pines.h"
#include <Audio.h>   // ESP32-audioI2S (clase Audio)

/**
 * @brief Reproductor de la biblioteca: maneja I2S, red y decodificadores.
 * @details Usa el periferico I2S1: el driver de la camara ocupa el I2S0 del
 *          ESP32 para leer la OV2640 (modo camara), y la biblioteca toma
 *          I2S0 si no se le indica otro puerto.
 */
static Audio Amplificador_Audio(false, 3, I2S_NUM_1);

bool Amplificador_Iniciar(void)
{
    if (!Amplificador_Audio.setPinout(I2S_BCLK_PIN, I2S_LRC_PIN, I2S_DOUT_PIN)) {
        Log_Println("[AUDIO] Error al configurar los pines I2S");
        return false;
    }
    Amplificador_Audio.setVolume(AUDIO_VOLUMEN);
    Log_Println("[AUDIO] MAX98357A OK");
    return true;
}

bool Amplificador_ReproducirUrl(const char* url)
{
    // connecttohost() corta el audio anterior antes de abrir el nuevo
    if (!Amplificador_Audio.connecttohost(url)) {
        Log_Println("[AUDIO] No se pudo abrir el audio");
        return false;
    }
    return true;
}

void Amplificador_Detener(void)
{
    Amplificador_Audio.stopSong();
}

bool Amplificador_Reproduciendo(void)
{
    return Amplificador_Audio.isRunning();
}

void Amplificador_Procesar(void)
{
    Amplificador_Audio.loop();
}


// ════════════════════════════════════════════════════════════
//  CALLBACKS DE ESP32-audioI2S
//  La biblioteca declara estas funciones como "weak": si existen, las llama.
// ════════════════════════════════════════════════════════════

/** @brief Mensajes de estado de la biblioteca (formato, errores, conexion). */
void audio_info(const char* info)
{
    Log_Printf("[AUDIO] %s\n", info);
}

/** @brief El audio remoto termino de reproducirse. */
void audio_eof_stream(const char* info)
{
    Log_Printf("[AUDIO] Fin del audio: %s\n", info);
}
