/**
 * @file Reproductor.cpp
 * @brief DFPlayer Mini sobre UART2 con la biblioteca DFPlayerMini_Fast.
 */
#include "Reproductor.h"
#include "HAL_UART.h"
#include "Log.h"
#include "Parametros.h"
#include "Pines.h"
#include <DFPlayerMini_Fast.h>

// Se llama 'Reproductor_Player' para no chocar con el namespace
// interno 'dfplayer' de DFPlayerMini_Fast
static DFPlayerMini_Fast Reproductor_Player;

bool Reproductor_Iniciar(void)
{
    Stream& uart = HAL_UART2_Iniciar(DFPLAYER_BAUDIOS, DFPLAYER_RX_PIN, DFPLAYER_TX_PIN);

    // Sin debug para no saturar la consola
    if (!Reproductor_Player.begin(uart, false)) {
        Log_Println("[PLAYER] Error — verificar SD y cableado del DFPlayer");
        return false;
    }

    Log_Println("[PLAYER] OK");
    Reproductor_Player.volume(DFPLAYER_VOLUMEN);
    return true;
}

void Reproductor_Reproducir(uint8_t carpeta, uint8_t pista)
{
    Reproductor_Player.playFolder(carpeta, pista);
}
