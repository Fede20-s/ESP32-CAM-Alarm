/**
 * @file HAL_SD.cpp
 * @brief Implementacion sobre SD_MMC.
 */
#include "HAL_SD.h"
#include <SD_MMC.h>

bool HAL_SD_Montar(void)
{
    return SD_MMC.begin();
}

bool HAL_SD_Existe(const char* ruta)
{
    return SD_MMC.exists(ruta);
}

bool HAL_SD_CrearDirectorio(const char* ruta)
{
    return SD_MMC.mkdir(ruta);
}

File HAL_SD_AbrirEscritura(const char* ruta)
{
    return SD_MMC.open(ruta, FILE_WRITE);
}
