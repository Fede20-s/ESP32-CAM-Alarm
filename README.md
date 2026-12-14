# ESP32-CAM-Alarm

Alarma "inteligente" con ESP32-CAM: al presionar el pulsador saca una foto de la
persona y la envía a Telegram. Desde Telegram se le puede responder con una nota de
voz o un audio, que la placa reproduce por un parlante con un amplificador I2S
MAX98357A. El audio llega por streaming y se decodifica en el ESP32: no se guarda en
la placa.

## Hardware

| Componente        | Conexión                                                    |
|-------------------|-------------------------------------------------------------|
| ESP32-CAM         | AI-Thinker, cámara OV2640, con PSRAM                        |
| Pulsador          | GPIO 13 ↔ GND (pull-up interno)                             |
| MAX98357A         | GPIO 14 → BCLK · GPIO 15 → LRC · GPIO 2 → DIN               |
|                   | VIN a 5 V, GND a GND; SD y GAIN sin conectar (mono, 9 dB)   |
| Parlante          | 4 a 8 Ω, hasta 3 W, a la salida +/− del MAX98357A           |
| ESP32-CAM-MB      | Programadora USB (CH340): 5 V, UART0 y reset automático     |

El conjunto se alimenta por el USB de la ESP32-CAM-MB, que también se usa para grabar
el firmware y ver la consola. El MAX98357A toma 5 V de la misma línea: usar un cargador
o puerto de al menos 2 A. La microSD de la ESP32-CAM no se usa; sus pines quedan libres
para el pulsador y el bus I2S.

GPIO 2 es pin de arranque. El DIN del MAX98357A es una entrada de alta impedancia y no
debería impedir la grabación; si la placa no entra en modo de grabación, desconectar
DIN mientras se graba.

![Diagrama en bloques](docs/diagramas/fig_bloques.svg)

![Esquemático de conexiones](docs/diagramas/fig_esquematico.svg)

Los pines se cambian en [`src/Configuracion/Pines.h`](src/Configuracion/Pines.h) y
los tiempos y el volumen en [`src/Configuracion/Parametros.h`](src/Configuracion/Parametros.h).

## Arquitectura en capas

![Arquitectura en capas](docs/diagramas/fig_capas.svg)

```
┌──────────────────────────────────────────────────────────────┐
│ Aplicacion    main.cpp: setup/loop, comandos del bot         │
├──────────────────────────────────────────────────────────────┤
│ Servicios     Alerta · Voz · Telegram · Timbre · Red ·       │
│               Sistema                                        │
├──────────────────────────────────────────────────────────────┤
│ Dispositivos  Camara · Amplificador (MAX98357A) · Pulsador · │
│               ModuloWiFi                                     │
├──────────────────────────────────────────────────────────────┤
│ HAL           HAL_Camara · HAL_GPIO · HAL_WiFi · HAL_Sistema │
├──────────────────────────────────────────────────────────────┤
│ Arduino-ESP32 / ESP-IDF                                      │
└──────────────────────────────────────────────────────────────┘
   Transversales: Configuracion (Pines, Parametros), Comun (Log), include/config.h
```

| Capa             | Responsabilidad                                                                 |
|------------------|---------------------------------------------------------------------------------|
| **Aplicacion**   | Qué hace la alarma: arranque, lazo principal y respuesta a cada mensaje. No conoce pines ni bibliotecas. |
| **Servicios**    | Funcionalidades completas que combinan dispositivos: enviar la alerta con foto, reproducir los audios recibidos, hablar con el bot, antirrebote, conexión a la red. |
| **Dispositivos** | Un módulo por componente físico (cámara, amplificador, pulsador, WiFi): sabe cómo está conectado y cómo configurarlo. |
| **HAL**          | Única capa que llama directamente al core Arduino-ESP32 / ESP-IDF (`pinMode`, `esp_camera`, `WiFi`, `millis`, `ESP.restart`...). |

Reglas:

- Cada capa usa solo la de abajo: Aplicacion → Servicios → Dispositivos → HAL.
- Un servicio puede usar otros servicios (por ejemplo, `Alerta` usa `Telegram`).
- `Configuracion`, `Log` y `config.h` se pueden usar desde cualquier capa.
- Excepción: el servicio `Sistema` (tiempo y reinicio) usa directamente `HAL_Sistema`.
- Las bibliotecas de protocolo (HTTP, `UniversalTelegramBot`, `ArduinoJson`) se usan
  en Servicios; `ESP32-audioI2S` (I2S y decodificadores) en el dispositivo `Amplificador`.
- El servicio de audio se llama `Voz` y no `Audio` porque `ESP32-audioI2S` ya tiene
  un `Audio.h`.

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

## Informe técnico

El informe completo (hardware, justificación de componentes, arquitectura, flujos,
decisiones de diseño y pruebas pendientes) está en
[`docs/Informe_Arquitectura_ESP32_Alarma.docx`](docs/Informe_Arquitectura_ESP32_Alarma.docx).
Se genera con sus figuras a partir de `docs/diagramas/`:

```sh
pip install python-docx cairosvg
python3 scripts/informe.py
```

Para cambiar el informe se editan los textos de `scripts/informe.py` y se vuelve a
ejecutar; si cambiaron los diagramas, primero correr `scripts/diagramas.py`.

## Convenciones

Cada módulo sigue la convención `Modulo_Funcion()` (por ejemplo `Camara_Capturar`,
`Telegram_EnviarFoto`), con su `.h` documentado en formato Doxygen.

## Estructura

```
├── include/
│   └── config.example.h     plantilla de credenciales (copiar a config.h)
├── src/
│   ├── Aplicacion/          main.cpp
│   ├── Servicios/           Alerta, Voz, Telegram, Timbre, Red, Sistema
│   ├── Dispositivos/        Camara, Amplificador, Pulsador, ModuloWiFi
│   ├── HAL/                 HAL_Camara, HAL_GPIO, HAL_WiFi, HAL_Sistema
│   ├── Configuracion/       Pines.h, Parametros.h
│   └── Comun/               Log
├── docs/
│   ├── diagramas/           bloques, esquemático, capas y flujos (SVG)
│   └── Informe_Arquitectura_ESP32_Alarma.docx   informe técnico
├── scripts/
│   ├── verificar_capas.py   control de dependencias entre capas
│   ├── diagramas.py         genera docs/diagramas/
│   └── informe.py           genera el informe técnico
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
| Enviar una nota de voz o audio      | Se reproduce en el parlante                       |
| `/reproducir`                       | Repite el último audio, hasta una hora después    |
| Presionar el pulsador mientras suena| Corta el audio y saca la foto                     |
| Cualquier otro texto                | El bot responde con la ayuda                      |

Solo se atienden mensajes del `CHAT_ID` configurado.

### Qué pasa con las fotos y los audios

- **Fotos:** se capturan en la PSRAM, se envían a Telegram y se liberan enseguida. No
  se guardan en la placa; quedan en el chat de Telegram hasta que se borren.
- **Audios:** no se guardan en la placa. Se reproducen por streaming desde el enlace de
  descarga de Telegram, que dura al menos una hora; por eso `/reproducir` solo funciona
  dentro de ese plazo.
- **Mientras suena un audio** la placa no consulta Telegram, para no cortar la
  reproducción: los mensajes que lleguen se atienden al terminar.

## Pendiente de probar en la placa

El firmware compila (RAM 16,5 %, Flash 42,2 %), pero todavía no se probó en hardware:

1. **Decodificación Opus.** Que las notas de voz de Telegram suenen bien. La biblioteca
   detecta el formato por el `Content-Type` que envía Telegram (`audio/ogg`); si en el
   monitor serie aparece `[AUDIO] ContentType ... not supported`, hay que ajustarlo.
2. **Memoria.** El decodificador Opus y la conexión HTTPS del streaming usan bastante
   RAM; los mensajes `[AUDIO]` del monitor serie muestran la memoria libre al conectar.
3. **Arranque con GPIO 2.** Que la placa siga entrando en modo de grabación con el
   MAX98357A conectado.

Para el diagnóstico, mirar el monitor serie (`pio device monitor`) al enviar una nota
de voz: los mensajes `[VOZ]` y `[AUDIO]` muestran cada paso.
