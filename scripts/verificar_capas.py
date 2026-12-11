#!/usr/bin/env python3
"""Control de capas por los #include propios:
Aplicacion -> Servicios -> Dispositivos -> HAL.

Configuracion (pines y parametros) y Comun (Log) se pueden usar desde cualquier capa.
Unica excepcion: el servicio Sistema usa HAL_Sistema (tiempo y reinicio).

Uso: python3 scripts/verificar_capas.py   (desde la raiz del proyecto)
"""
from pathlib import Path
import re
import sys

SRC = Path(__file__).resolve().parent.parent / "src"
COMUNES = {"Configuracion", "Comun", "include"}
CAPAS = {
    "Aplicacion":   {"Servicios"},
    "Servicios":    {"Servicios", "Dispositivos"},
    "Dispositivos": {"Dispositivos", "HAL"},
    "HAL":          {"HAL"},
}
EXCEPCIONES = {("Sistema.cpp", "HAL_Sistema.h")}

# Encabezados propios y la capa a la que pertenecen
propietario = {h.name: h.parent.name for h in SRC.glob("*/*.h")}
propietario["config.h"] = "include"

errores = []
revisados = 0
for capa, permitidas in CAPAS.items():
    for archivo in sorted((SRC / capa).glob("*.[ch]*")):
        for numero, linea in enumerate(archivo.read_text().splitlines(), 1):
            m = re.match(r'\s*#\s*include\s*"([^"]+)"', linea)
            if not m or m[1] not in propietario:
                continue  # bibliotecas externas o del framework
            revisados += 1
            destino = propietario[m[1]]
            if destino == capa or destino in COMUNES or destino in permitidas:
                continue
            if (archivo.name, m[1]) in EXCEPCIONES:
                continue
            errores.append(f"{capa}/{archivo.name}:{numero}: {capa} no puede incluir "
                           f"\"{m[1]}\" de {destino}")

if errores:
    print("\n".join(errores), file=sys.stderr)
    sys.exit(1)
print(f"Capas correctas: {revisados} inclusiones propias revisadas.")
