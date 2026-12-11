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

Los pines se cambian en [`src/Configuracion/Pines.h`](src/Configuracion/Pines.h) y
los tiempos, volumen y rutas en [`src/Configuracion/Parametros.h`](src/Configuracion/Parametros.h).

## Arquitectura en capas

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
├── scripts/verificar_capas.py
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
2. Compilar y grabar con PlatformIO:
   ```sh
   pio run -t upload
   pio device monitor
   ```

## Uso

| Acción                              | Resultado                                         |
|-------------------------------------|---------------------------------------------------|
| Presionar el pulsador               | Llega una foto a Telegram con instrucciones       |
| Enviar una nota de voz o audio      | Se guarda en la SD y se reproduce en el parlante  |
| `/reproducir`                       | Repite el último audio guardado                   |
| Cualquier otro texto                | El bot responde con la ayuda                      |

Solo se atienden mensajes del `CHAT_ID` configurado.
