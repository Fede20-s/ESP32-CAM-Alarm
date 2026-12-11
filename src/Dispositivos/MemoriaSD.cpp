/**
 * @file MemoriaSD.cpp
 * @brief microSD sobre el bus SDMMC.
 */
#include "MemoriaSD.h"
#include "HAL_SD.h"
#include "Log.h"

bool MemoriaSD_Iniciar(const char* directorio)
{
    if (!HAL_SD_Montar()) {
        Log_Println("[SD] Error al montar SD");
        return false;
    }

    Log_Println("[SD] SD OK");
    if (!HAL_SD_Existe(directorio)) {
        HAL_SD_CrearDirectorio(directorio);
        Log_Printf("[SD] Carpeta %s creada\n", directorio);
    }
    return true;
}

File MemoriaSD_AbrirEscritura(const char* ruta)
{
    return HAL_SD_AbrirEscritura(ruta);
}
