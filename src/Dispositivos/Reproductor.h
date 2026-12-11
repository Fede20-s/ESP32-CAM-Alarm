/**
 * @file Reproductor.h
 * @brief Modulo DFPlayer Mini: reproduce MP3 de su propia microSD por el parlante.
 */
#pragma once

#include <stdbool.h>
#include <stdint.h>

/**
 * @brief Abrir la UART del DFPlayer y fijar el volumen.
 * @return false si el modulo no responde (SD o cableado).
 */
bool Reproductor_Iniciar(void);

/** @brief Reproducir la pista /CC/PPP.mp3 (carpeta y pista numeradas). */
void Reproductor_Reproducir(uint8_t carpeta, uint8_t pista);
