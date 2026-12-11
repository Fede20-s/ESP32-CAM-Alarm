# ESP32-CAM-Alarm

Alarma "inteligente" con ESP32-CAM: al presionar el pulsador saca una foto de la
persona y la envía a Telegram. Desde Telegram se le puede responder con una nota de
voz, que se descarga a la microSD y se reproduce por un parlante con un DFPlayer Mini.

## Hardware

| Componente        | Conexión                                                    |
|-------------------|-------------------------------------------------------------|
| ESP32-CAM         | AI-Thinker, cámara OV2640, con PSRAM                        |
| Pulsador          | GPIO 13 ↔ GND (pull-up interno)                             |
| DFPlayer Mini     | GPIO 15 (TX) → RX del DFPlayer (divisor 1 kΩ / 2 kΩ)        |
|                   | GPIO 14 (RX) ← TX del DFPlayer                              |
| Parlante          | SPK1 / SPK2 del DFPlayer                                    |
| microSD (ESP32)   | Ranura de la ESP32-CAM: guarda el audio en `/01/001.mp3`    |
| ESP32-CAM-MB      | Programadora USB (CH340): 5 V, UART0 y reset automático     |

El conjunto se alimenta por el USB de la ESP32-CAM-MB, que también se usa para grabar
el firmware y ver la consola. El DFPlayer toma 5 V de la misma línea: usar un cargador
o puerto de al menos 2 A.

![Diagrama en bloques](docs/diagramas/fig_bloques.svg)

![Esquemático de conexiones](docs/diagramas/fig_esquematico.svg)

Los pines se cambian en [`src/Configuracion/Pines.h`](src/Configuracion/Pines.h) y
los tiempos, volumen y rutas en [`src/Configuracion/Parametros.h`](src/Configuracion/Parametros.h).

## Arquitectura en capas

![Arquitectura en capas](docs/diagramas/fig_capas.svg)

```
┌──────────────────────────────────────────────────────────────┐
│ Aplicacion    main.cpp: setup/loop, comandos del bot         │
├──────────────────────────────────────────────────────────────┤
│ Servicios     Alerta · Audio · Telegram · Timbre · Red ·     │
│               Sistema                                        │
├──────────────────────────────────────────────────────────────┤
│ Dispositivos  Camara · Reproductor (DFPlayer) · MemoriaSD ·  │
│               Pulsador · ModuloWiFi                          │
├──────────────────────────────────────────────────────────────┤
│ HAL           HAL_Camara · HAL_UART · HAL_SD · HAL_GPIO ·    │
│               HAL_WiFi · HAL_Sistema                         │
├──────────────────────────────────────────────────────────────┤
│ Arduino-ESP32 / ESP-IDF                                      │
└──────────────────────────────────────────────────────────────┘
   Transversales: Configuracion (Pines, Parametros), Comun (Log), include/config.h
```

| Capa             | Responsabilidad                                                                 |
|------------------|---------------------------------------------------------------------------------|
| **Aplicacion**   | Qué hace la alarma: arranque, lazo principal y respuesta a cada mensaje. No conoce pines ni bibliotecas. |
| **Servicios**    | Funcionalidades completas que combinan dispositivos: enviar la alerta con foto, descargar y reproducir audio, hablar con el bot, antirrebote, conexión a la red. |
| **Dispositivos** | Un módulo por componente físico (cámara, DFPlayer, SD, pulsador, WiFi): sabe cómo está conectado y cómo configurarlo. |
| **HAL**          | Única capa que llama directamente al core Arduino-ESP32 / ESP-IDF (`pinMode`, `Serial2`, `esp_camera`, `SD_MMC`, `WiFi`, `ESP.restart`...). |

Reglas:

- Cada capa usa solo la de abajo: Aplicacion → Servicios → Dispositivos → HAL.
- Un servicio puede usar otros servicios (por ejemplo, `Alerta` usa `Telegram`).
- `Configuracion`, `Log` y `config.h` se pueden usar desde cualquier capa.
- Excepción: el servicio `Sistema` (tiempo y reinicio) usa directamente `HAL_Sistema`.
- Las bibliotecas de protocolo (HTTP, `UniversalTelegramBot`, `ArduinoJson`) se usan
  en Servicios; el driver `DFPlayerMini_Fast` en el dispositivo `Reproductor`.

Para comprobar que se respetan las capas:

```sh
python3 scripts/verificar_capas.py
```

## Diagramas de flujo

Arranque y lazo principal:

![Flujo de setup y loop](docs/diagramas/fig_flujo_principal.svg)

Atención de un mensaje de Telegram:

![Flujo de procesarMensaje](docs/diagramas/fig_flujo_mensajes.svg)

Los diagramas están en [`docs/diagramas/`](docs/diagramas) y se regeneran con:

```sh
python3 scripts/diagramas.py        # SVG; también PNG si está instalado cairosvg
```

Cada módulo sigue la convención `Modulo_Funcion()` (por ejemplo `Camara_Capturar`,
`Telegram_EnviarFoto`), con su `.h` documentado en formato Doxygen.

## Estructura

```
├── include/
│   └── config.example.h     plantilla de credenciales (copiar a config.h)
├── src/
│   ├── Aplicacion/          main.cpp
│   ├── Servicios/           Alerta, Audio, Telegram, Timbre, Red, Sistema
│   ├── Dispositivos/        Camara, Reproductor, MemoriaSD, Pulsador, ModuloWiFi
│   ├── HAL/                 HAL_Camara, HAL_UART, HAL_SD, HAL_GPIO, HAL_WiFi, HAL_Sistema
│   ├── Configuracion/       Pines.h, Parametros.h
│   └── Comun/               Log
├── docs/diagramas/           bloques, esquemático, capas y flujos (SVG)
├── scripts/
│   ├── verificar_capas.py   control de dependencias entre capas
│   └── diagramas.py         genera docs/diagramas/
└── platformio.ini
```

## Puesta en marcha

1. Copiar la plantilla de credenciales y completarla:
   ```sh
   cp include/config.example.h include/config.h
   ```
   - `BOT_TOKEN`: hablar con [@BotFather](https://t.me/BotFather) → `/newbot`.
   - `CHAT_ID`: hablar con [@userinfobot](https://t.me/userinfobot).

   `include/config.h` está en `.gitignore`: no se sube al repositorio.
2. Con la ESP32-CAM montada en la ESP32-CAM-MB y conectada por USB, compilar y grabar:
   ```sh
   pio run -t upload
   pio device monitor
   ```
   La MB pone la placa en modo de grabación sola; si no lo hace, mantener presionado
   su botón IO0 al comenzar la carga.

## Uso

| Acción                              | Resultado                                         |
|-------------------------------------|---------------------------------------------------|
| Presionar el pulsador               | Llega una foto a Telegram con instrucciones       |
| Enviar una nota de voz o audio      | Se guarda en la SD y se reproduce en el parlante  |
| `/reproducir`                       | Repite el último audio guardado                   |
| Cualquier otro texto                | El bot responde con la ayuda                      |

Solo se atienden mensajes del `CHAT_ID` configurado.

## Limitaciones conocidas

Puntos detectados al documentar el proyecto, pendientes de corregir:

1. **Conflicto de pines con la microSD.** `SD_MMC.begin()` monta la tarjeta en modo de
   4 bits, que usa IO2, IO4, IO12, IO13 (D3), IO14 (CLK) e IO15 (CMD): los mismos pines
   del pulsador y de la UART del DFPlayer. Propuesta: montar en 1 bit
   (`SD_MMC.begin("/sdcard", true)`, usa solo IO2, IO14 e IO15), pasar la TX hacia el
   DFPlayer a IO12 y dejar IO13 para el pulsador.
2. **El DFPlayer lee su propia microSD.** El audio se descarga a la tarjeta de la
   ESP32-CAM, pero el DFPlayer reproduce desde la de su ranura, así que el archivo no
   le llega. Propuesta: reproducir desde el ESP32 con un DAC I2S (por ejemplo
   MAX98357A), o usar el DFPlayer solo para mensajes pregrabados.
3. **Formato de las notas de voz.** Telegram las envía en OGG/Opus y el DFPlayer
   decodifica MP3, WAV y WMA; renombrar el archivo a `.mp3` no alcanza. Los audios
   enviados como MP3 sí son compatibles.
