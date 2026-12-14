#!/usr/bin/env python3
"""Genera los diagramas del proyecto en docs/diagramas/ como SVG.

Diagramas:
    fig_bloques.svg          diagrama en bloques del sistema
    fig_capas.svg            arquitectura en capas del firmware
    fig_flujo_principal.svg  flujo de setup() y loop()
    fig_flujo_mensajes.svg   flujo de la atencion de un mensaje de Telegram
    fig_esquematico.svg      esquematico de conexiones

Uso: python3 scripts/diagramas.py [carpeta_salida]   (desde la raiz del proyecto)
Si esta instalado cairosvg (pip install cairosvg) tambien genera los PNG.
"""
import sys
from pathlib import Path

try:
    import cairosvg
except ImportError:
    cairosvg = None

RAIZ = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "docs" / "diagramas"
OUT.mkdir(parents=True, exist_ok=True)

NAVY, BLUE, LIGHT, GRAY, TEXT = "#1F4E79", "#2E75B6", "#D6E4F0", "#F2F2F2", "#404040"
ORANGE, LORANGE = "#C55A11", "#FBE5D6"
GREEN, LGREEN = "#38761D", "#E2EFDA"
DGRAY = "#7F7F7F"
FONT = "Arial, Liberation Sans, sans-serif"


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class SVG:
    def __init__(self, w, h):
        self.w, self.h, self.items = w, h, []

    def add(self, s):
        self.items.append(s)

    def text(self, x, y, t, size=13, color=TEXT, weight="normal", anchor="middle", italic=False):
        style = ' font-style="italic"' if italic else ""
        self.add(f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" fill="{color}" '
                 f'font-weight="{weight}" text-anchor="{anchor}"{style}>{esc(t)}</text>')

    def lines(self, x, y, ls, size=13, color=TEXT, weight="normal", anchor="middle", gap=None):
        """Primera linea en negrita (titulo), las demas mas chicas."""
        gap = gap or size + 3
        y0 = y - (len(ls) - 1) * gap / 2 + size * 0.35
        for i, l in enumerate(ls):
            w = weight if i == 0 else "normal"
            s = size if i == 0 else size - 2
            c = color if (i == 0 or color == "#FFFFFF") else TEXT
            self.text(x, y0 + i * gap, l, s, c, w, anchor)

    def rect(self, x, y, w, h, fill="#fff", stroke=NAVY, sw=1.5, rx=6, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" '
                 f'stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def box(self, cx, cy, w, h, ls, fill="#fff", stroke=NAVY, color=TEXT, size=13, rx=6, dash=None, weight="bold"):
        self.rect(cx - w / 2, cy - h / 2, w, h, fill, stroke, 1.5, rx, dash)
        self.lines(cx, cy, ls, size, color, weight)

    def diamond(self, cx, cy, w, h, ls, fill=LIGHT, stroke=NAVY, size=12):
        pts = f"{cx},{cy - h/2} {cx + w/2},{cy} {cx},{cy + h/2} {cx - w/2},{cy}"
        self.add(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>')
        self.lines(cx, cy, ls, size, TEXT, "bold", gap=size + 2)

    def path(self, pts, color=TEXT, sw=1.5, arrow=True, dash=None, both=False):
        d = "M " + " L ".join(f"{x},{y}" for x, y in pts)
        mk = f' marker-end="url(#a{color[1:]})"' if arrow else ""
        if both:
            mk += f' marker-start="url(#s{color[1:]})"'
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}"{mk}{ds}/>')

    def dot(self, x, y, color=TEXT):
        self.add(f'<circle cx="{x}" cy="{y}" r="3.5" fill="{color}"/>')

    def save(self, name, scale=2.5):
        markers = ""
        for c in (TEXT, NAVY, BLUE, ORANGE, GREEN, DGRAY):
            k = c[1:]
            markers += (f'<marker id="a{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
                        f'orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
                        f'<marker id="s{k}" viewBox="0 0 10 10" refX="1" refY="5" markerWidth="7" markerHeight="7" '
                        f'orient="auto"><path d="M10,0 L0,5 L10,10 z" fill="{c}"/></marker>')
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
               f'viewBox="0 0 {self.w} {self.h}"><defs>{markers}</defs>'
               f'<rect width="100%" height="100%" fill="#FFFFFF"/>' + "".join(self.items) + "</svg>\n")
        (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")
        if cairosvg:
            cairosvg.svg2png(bytestring=svg.encode(), write_to=str(OUT / f"{name}.png"), scale=scale)


# ════════════════════════════════════════════════════════════
#  1. Diagrama en bloques del sistema
# ════════════════════════════════════════════════════════════
def bloques():
    s = SVG(1000, 550)
    s.add('<g transform="translate(0,-70)">')
    # Placa ESP32-CAM
    s.rect(330, 110, 300, 320, LIGHT, NAVY, 2, 10)
    s.text(480, 138, "ESP32-CAM (AI-Thinker)", 16, NAVY, "bold")
    s.box(480, 200, 240, 58, ["ESP32 (Xtensa LX6, 240 MHz)", "firmware en capas · WiFi integrado"], "#fff")
    s.box(410, 290, 120, 54, ["Cámara", "OV2640"], "#fff")
    s.box(550, 290, 120, 54, ["Decodificador", "Opus / MP3 (software)"], "#fff", size=12)
    s.box(480, 380, 240, 46, ["PSRAM 4 MB", "foto JPEG y buffers de audio"], "#fff", size=12)
    s.path([(410, 263), (410, 231)], NAVY, both=True)
    s.path([(550, 263), (550, 231)], NAVY, both=True)
    s.path([(357, 380), (345, 380), (345, 200), (357, 200)], NAVY, both=True)

    # Pulsador
    s.box(130, 200, 170, 60, ["Pulsador", "timbre / alarma"], "#fff")
    s.path([(215, 200), (328, 200)], TEXT)
    s.text(272, 191, "GPIO 13", 12, BLUE, "bold")

    # Amplificador I2S y parlante
    s.box(130, 330, 170, 74, ["MAX98357A", "DAC + amplificador", "clase D, I2S"], "#fff")
    s.path([(328, 330), (217, 330)], TEXT)
    s.text(272, 300, "I2S", 12, BLUE, "bold")
    s.text(272, 318, "IO14 BCLK · IO15 LRC", 10, BLUE)
    s.text(272, 348, "IO2 DIN", 10, BLUE)
    s.box(130, 460, 170, 54, ["Parlante", "4–8 Ω · ≤ 3 W"], "#fff")
    s.path([(130, 367), (130, 431)], TEXT)
    s.text(140, 404, "salida +/−", 11, BLUE, "bold", "start")

    # Programadora ESP32-CAM-MB y alimentacion
    s.box(480, 545, 230, 62, ["ESP32-CAM-MB", "USB ↔ UART0 (CH340) · 5 V", "reset automático al programar"],
          GRAY, DGRAY, size=12)
    s.path([(480, 514), (480, 432)], DGRAY, dash="6,4", both=True)
    s.path([(365, 545), (30, 545), (30, 330), (43, 330)], DGRAY, dash="6,4")
    s.text(492, 470, "5 V + UART0", 12, DGRAY, "bold", "start")
    s.text(40, 538, "5 V", 12, DGRAY, "bold", "start")
    s.box(800, 545, 160, 62, ["PC o cargador USB", "5 V ≥ 2 A", "programación + Log"], GRAY, DGRAY, size=12)
    s.path([(718, 545), (597, 545)], DGRAY, dash="6,4", both=True)
    s.text(657, 537, "USB", 12, DGRAY, "bold")

    # Red / nube
    s.box(800, 110, 160, 54, ["Router WiFi", "802.11 b/g/n"], "#fff")
    s.path([(632, 160), (690, 160), (690, 110), (718, 110)], TEXT, both=True)
    s.text(660, 150, "WiFi", 12, BLUE, "bold")
    s.box(800, 230, 160, 62, ["Telegram Bot API", "api.telegram.org"], "#fff", rx=24)
    s.path([(800, 139), (800, 197)], TEXT, both=True)
    s.text(812, 165, "HTTPS (Internet)", 12, BLUE, "bold", anchor="start")
    s.text(812, 181, "foto · audio por streaming", 10, BLUE, anchor="start")
    s.box(800, 350, 160, 62, ["App Telegram", "usuario (CHAT_ID)"], "#fff")
    s.path([(800, 263), (800, 317)], TEXT, both=True)
    s.text(812, 285, "foto y avisos ↓", 11, BLUE, "bold", anchor="start")
    s.text(812, 300, "notas de voz ↑", 11, BLUE, "bold", anchor="start")
    s.add('</g>')
    s.save("fig_bloques")


# ════════════════════════════════════════════════════════════
#  2. Arquitectura en capas
# ════════════════════════════════════════════════════════════
def capas():
    s = SVG(1130, 660)
    X0, W = 20, 870
    slot = lambda i: X0 + 90 + 120 * i
    bw, bh = 108, 52

    def etiqueta(texto, cy, color=NAVY, size=12):
        s.add(f'<text transform="translate({X0 + 20},{cy}) rotate(-90)" font-family="{FONT}" font-size="{size}" '
              f'fill="{color}" font-weight="bold" text-anchor="middle">{texto}</text>')

    for t, y, h in (("APLICACIÓN", 20, 100), ("SERVICIOS", 130, 120), ("DISPOSITIVOS", 260, 120), ("HAL", 390, 120)):
        s.rect(X0, y, W, h if t == "APLICACIÓN" else h - 10, "#E8F0F8", BLUE, 1.2, 8)
        etiqueta(t, y + (h - 10) / 2)
    s.rect(X0, 520, W, 120, GRAY, DGRAY, 1.2, 8)
    etiqueta("FRAMEWORK", 580, "#595959", 11)

    s.box(470, 70, 580, 52, ["main.cpp", "setup() · loop() · procesarMensaje() · atenderTexto() · atenderAudio()"],
          NAVY, NAVY, "#FFFFFF")
    s.path([(470, 96), (470, 133)], NAVY)

    servicios = {"Alerta": (0, "foto → Telegram"), "Telegram": (1, "bot, getUpdates"), "Voz": (2, "streaming"),
                 "Timbre": (4, "antirrebote"), "Red": (5, "conexión"), "Sistema": (6, "tiempo, reinicio")}
    for n, (i, t) in servicios.items():
        s.box(slot(i), 185, bw, bh, [n, t], "#fff")
    dispositivos = {"Camara": (0, "OV2640"), "Amplificador": (2, "MAX98357A"),
                    "Pulsador": (4, "GPIO 13"), "ModuloWiFi": (5, "estación")}
    for n, (i, t) in dispositivos.items():
        s.box(slot(i), 315, bw, bh, [n, t], "#fff")
    hal = {"HAL_Camara": (0, "esp_camera"), "HAL_GPIO": (4, "pinMode/Read"),
           "HAL_WiFi": (5, "WiFi"), "HAL_Sistema": (6, "millis, ESP")}
    for n, (i, t) in hal.items():
        s.box(slot(i), 445, bw, bh, [n, t], "#fff", size=12)

    s.box(slot(1) - 20, 548, 180, 40, ["UniversalTelegramBot", "ArduinoJson · HTTPClient"], "#fff", DGRAY, size=11)
    s.box(slot(2) + 10, 548, 110, 40, ["ESP32-audioI2S", "I2S + Opus/MP3"], "#fff", DGRAY, size=11)
    s.box((slot(0) + slot(6)) / 2, 608, slot(6) - slot(0) + 108, 36,
          ["Núcleo Arduino-ESP32 / ESP-IDF: esp_camera · I2S · WiFi · GPIO · ESP"], "#fff", DGRAY, size=12)

    s.path([(slot(0) + bw / 2, 185), (slot(1) - bw / 2 - 2, 185)], BLUE)   # Alerta -> Telegram
    for i in (0, 2, 4, 5):
        s.path([(slot(i), 211), (slot(i), 287)], NAVY)
    for i in (0, 4, 5):
        s.path([(slot(i), 341), (slot(i), 417)], NAVY)
    s.path([(slot(2), 341), (slot(2) + 10, 526)], DGRAY, dash="6,4")      # Amplificador -> ESP32-audioI2S
    s.text(slot(2) + 12, 400, "biblioteca", 10, DGRAY, italic=True, anchor="start")
    s.path([(slot(6), 211), (slot(6), 417)], ORANGE, dash="6,4")          # Sistema -> HAL_Sistema
    s.text(slot(6) + 6, 300, "excepción", 11, ORANGE, "bold", "start")
    s.path([(slot(1), 211), (slot(1), 526)], DGRAY, dash="6,4")           # Telegram -> bibliotecas
    for i in (0, 4, 5, 6):
        s.path([(slot(i), 471), (slot(i), 588)], DGRAY)
    s.path([(slot(2) + 10, 568), (slot(2) + 10, 588)], DGRAY)

    s.rect(910, 20, 200, 620, LGREEN, GREEN, 1.5, 8)
    s.text(1010, 46, "TRANSVERSALES", 13, GREEN, "bold")
    s.text(1010, 64, "usables desde cualquier capa", 11, GREEN, italic=True)
    s.box(1010, 150, 170, 90, ["Configuracion/", "Pines.h", "Parametros.h", "tiempos, volumen, rutas"], "#fff", GREEN)
    s.box(1010, 300, 170, 70, ["Comun/Log", "consola serie", "Log_Printf()"], "#fff", GREEN)
    s.box(1010, 445, 170, 80, ["include/config.h", "WiFi + BOT_TOKEN", "+ CHAT_ID", "(fuera de Git)"], "#fff", GREEN)
    s.text(1010, 575, "Control automático:", 12, GREEN, "bold")
    s.text(1010, 593, "scripts/", 11, TEXT)
    s.text(1010, 609, "verificar_capas.py", 11, TEXT)
    s.save("fig_capas")


# ════════════════════════════════════════════════════════════
#  3. Diagrama de flujo: arranque y lazo principal
# ════════════════════════════════════════════════════════════
def terminal(s, cx, cy, t, w=200):
    s.box(cx, cy, w, 40, [t], NAVY, NAVY, "#FFFFFF", rx=20)


def flujo_principal():
    s = SVG(900, 1270)
    C, PW, PH = 330, 300, 48

    def proc(cy, ls, fill="#fff"):
        s.box(C, cy, PW, PH, ls, fill, size=12)

    def down(y1, y2, x=C):
        s.path([(x, y1), (x, y2)])

    def si(x, y):
        s.text(x, y, "sí", 12, GREEN, "bold", "start")

    def no(x, y):
        s.text(x, y, "no", 12, ORANGE, "bold")

    s.text(C, 24, "setup()", 15, NAVY, "bold")
    terminal(s, C, 55, "Inicio (encendido / reset)", 240)
    down(75, 98)
    proc(122, ["Log_Iniciar(115200)", "consola serie"])
    down(146, 166)
    proc(190, ["Timbre_Iniciar()", "GPIO 13 con pull-up"])
    down(214, 234)
    proc(258, ["Voz_Iniciar()", "MAX98357A por I2S (IO14, IO15, IO2)"])
    down(282, 302)
    s.diamond(C, 340, 250, 74, ["Alerta_Iniciar()", "¿cámara OK?"])
    s.path([(C + 125, 340), (640, 340), (640, 365)]); no(C + 150, 332)
    s.box(640, 392, 220, 54, ["Esperar 5 s", "Sistema_Reiniciar()"], LORANGE, ORANGE, size=12)
    si(C + 10, 395)
    down(377, 412)
    s.diamond(C, 450, 250, 74, ["Red_Iniciar()", "¿WiFi conectado?"])
    s.path([(C + 125, 450), (640, 450), (640, 477)]); no(C + 150, 442)
    s.text(648, 468, "30 intentos × 500 ms", 11, TEXT, anchor="start", italic=True)
    s.box(640, 500, 220, 46, ["Sistema_Reiniciar()"], LORANGE, ORANGE, size=12)
    si(C + 10, 505)
    down(487, 522)
    proc(546, ["Telegram_Iniciar()", "HTTPS + descartar mensajes viejos"])
    down(570, 590)
    proc(614, ["Enviar \"Alarma en línea!\""])

    # loop()
    s.rect(30, 660, 840, 600, "#FAFCFE", BLUE, 1.2, 10, dash="8,5")
    s.text(C + 16, 684, "loop() — se repite sin bloquear (tiempos con millis)", 14, NAVY, "bold", "start")
    down(638, 707)
    s.dot(C, 712, NAVY)
    down(712, 728)
    s.box(C, 750, PW, 44, ["Voz_Procesar()", "avanza el audio · ahora = Sistema_Millis()"], "#fff", size=12)
    down(772, 790)
    s.diamond(C, 830, 290, 80, ["Timbre_Presionado()", "¿botón y > 500 ms?"])
    s.path([(C + 145, 830), (640, 830), (640, 852)]); s.text(C + 165, 822, "sí", 12, GREEN, "bold")
    s.box(640, 884, 240, 62, ["Alerta_Enviar()", "corta el audio si suena,", "foto JPEG a Telegram"], LIGHT, size=12)
    s.path([(640, 915), (640, 940), (C + 4, 940)])
    s.text(C + 10, 890, "no", 12, ORANGE, "bold", "start")
    down(870, 935)
    s.dot(C, 940)
    down(940, 958)
    s.diamond(C, 990, 250, 64, ["¿suena un audio?"], size=12)
    s.path([(C - 125, 990), (84, 990)]); s.text(C - 145, 982, "sí", 12, GREEN, "bold")
    s.text(C - 220, 1010, "no consultar Telegram", 10, TEXT, italic=True)
    s.text(C + 10, 1040, "no", 12, ORANGE, "bold", "start")
    down(1022, 1042)
    s.diamond(C, 1082, 290, 80, ["¿pasaron 2000 ms", "desde el último poll?"])
    s.path([(C - 145, 1082), (84, 1082)]); no(C - 165, 1074)
    si(C + 10, 1138)
    down(1122, 1152)
    s.diamond(C, 1182, 230, 60, ["¿Red_Conectada()?"], size=12)
    s.path([(C - 115, 1182), (180, 1182), (180, 1207)]); no(C - 132, 1174)
    s.path([(C + 115, 1182), (600, 1182), (600, 1207)]); s.text(C + 132, 1174, "sí", 12, GREEN, "bold")
    s.box(180, 1226, 170, 36, ["Red_Reconectar()"], LORANGE, ORANGE, size=12)
    s.box(600, 1226, 340, 36, ["Telegram_AtenderMensajes(procesarMensaje) → Fig. 5"], LIGHT, size=12)
    # Retornos al inicio del loop
    s.path([(95, 1226), (80, 1226), (80, 712), (C - 4, 712)])
    s.dot(80, 990); s.dot(80, 1082)
    s.path([(770, 1226), (850, 1226), (850, 712), (C + 4, 712)])
    s.save("fig_flujo_principal")


# ════════════════════════════════════════════════════════════
#  4. Diagrama de flujo: atencion de un mensaje
# ════════════════════════════════════════════════════════════
def flujo_mensajes():
    s = SVG(920, 900)
    C = 330

    def si(x, y):
        s.text(x, y, "sí", 12, GREEN, "bold", "start")

    def no(x, y):
        s.text(x, y, "no", 12, ORANGE, "bold")

    def aviso(cx, cy, ls, h=44, w=190):
        s.box(cx, cy, w, h, ls, LORANGE, ORANGE, size=12)

    terminal(s, C, 40, "procesarMensaje(msg)", 230)
    s.path([(C, 60), (C, 82)])
    s.diamond(C, 122, 270, 80, ["Telegram_ChatAutorizado()", "¿CHAT_ID correcto?"])
    s.path([(C + 135, 122), (790, 122), (790, 146)]); no(C + 160, 114)
    aviso(790, 170, ["Ignorar el mensaje", "(solo se registra en Log)"])
    si(C + 10, 177)
    s.path([(C, 162), (C, 192)])
    s.diamond(C, 232, 220, 80, ["¿tipo de", "mensaje?"])

    # Rama texto
    TX = 150
    s.path([(C - 110, 232), (TX, 232), (TX, 278)])
    s.text(TX + 40, 224, "TEXTO", 12, BLUE, "bold")
    s.diamond(TX, 320, 200, 80, ["¿texto ==", "/reproducir?"], size=12)
    si(TX + 10, 374)
    s.path([(TX, 360), (TX, 392)])
    s.diamond(TX, 436, 230, 88, ["Voz_RepetirUltima()", "¿hay audio de", "menos de 1 hora?"], size=12)
    s.path([(TX, 480), (TX, 494), (95, 494), (95, 510)])
    s.text(TX + 8, 492, "sí", 12, GREEN, "bold", "start")
    s.box(95, 536, 150, 48, ["Avisar", "\"Reproduciendo…\""], LIGHT, size=12)
    s.path([(TX + 115, 436), (290, 436), (290, 512)]); s.text(282, 428, "no", 12, ORANGE, "bold")
    aviso(255, 536, ["No hay audio", "para repetir"], 44, 150)
    s.path([(TX + 100, 320), (380, 320), (380, 690)])
    s.text(TX + 125, 312, "no", 12, ORANGE, "bold")
    s.box(380, 718, 180, 52, ["Enviar texto de ayuda", "(comandos disponibles)"], "#fff", size=12)

    # Rama voz / audio
    AX = 590
    s.path([(C + 110, 232), (AX, 232), (AX, 258)])
    s.text(C + 125, 224, "VOZ / AUDIO", 12, BLUE, "bold", "start")
    s.diamond(AX, 298, 220, 80, ["¿hay", "file_id?"], size=12)
    s.path([(AX + 110, 298), (800, 298), (800, 322)]); no(AX + 130, 290)
    aviso(800, 346, ["Avisar que no se", "pudo procesar"], 44, 170)
    si(AX + 10, 352)
    s.path([(AX, 338), (AX, 366)])
    s.box(AX, 392, 250, 50, ["Telegram_ObtenerUrlArchivo()", "API getFile → enlace de descarga"], "#fff", size=12)
    s.path([(AX, 417), (AX, 440)])
    s.diamond(AX, 476, 200, 70, ["¿URL válida?"], size=12)
    s.path([(AX + 100, 476), (800, 476), (800, 498)]); no(AX + 120, 468)
    aviso(800, 520, ["Avisar error", "al obtener el audio"], 44, 170)
    si(AX + 10, 526)
    s.path([(AX, 511), (AX, 538)])
    s.box(AX, 568, 250, 58, ["Avisar \"Reproduciendo…\"", "Voz_Reproducir(url): streaming,", "Opus/MP3 decodificado en el ESP32"],
          LIGHT, size=12)
    s.path([(AX, 597), (AX, 620)])
    s.diamond(AX, 656, 200, 70, ["¿empezó a sonar?"], size=12)
    s.path([(AX + 100, 656), (800, 656), (800, 678)]); no(AX + 120, 648)
    aviso(800, 700, ["Avisar que no se", "pudo reproducir"], 44, 170)
    si(AX + 10, 706)

    # Uniones hacia el fin
    FY = 800
    s.path([(95, 560), (95, FY), (C - 4, FY)])
    s.path([(255, 558), (255, FY)], arrow=False)
    s.path([(380, 744), (380, FY)], arrow=False)
    s.path([(AX, 691), (AX, FY), (C + 4, FY)])
    s.path([(885, 170), (900, 170), (900, FY), (AX, FY)], arrow=False)
    for y in (346, 520, 700):
        s.path([(885, y), (900, y)], arrow=False)
    s.dot(255, FY); s.dot(380, FY); s.dot(AX, FY)
    s.path([(C, FY), (C, FY + 22)])
    terminal(s, C, FY + 44, "Fin: vuelve a Telegram_AtenderMensajes", 320)
    s.save("fig_flujo_mensajes")


# ════════════════════════════════════════════════════════════
#  5. Esquematico de conexiones
# ════════════════════════════════════════════════════════════
def esquematico():
    s = SVG(1100, 720)
    RED, BLK = "#C00000", "#262626"
    V5, GND = 70, 640  # rieles

    s.path([(60, V5), (1040, V5)], RED, 2.5, arrow=False)
    s.text(50, V5 + 5, "+5 V", 13, RED, "bold", "end")
    s.path([(60, GND), (1040, GND)], BLK, 2.5, arrow=False)
    s.text(50, GND + 5, "GND", 13, BLK, "bold", "end")

    # Alimentacion: 5 V del USB a traves de la ESP32-CAM-MB
    s.box(130, 355, 130, 90, ["J1", "ESP32-CAM-MB", "5 V del USB", "(≥ 2 A)"], GRAY, DGRAY, size=12)
    s.path([(130, 310), (130, V5)], RED, 2, arrow=False); s.dot(130, V5, RED)
    s.path([(130, 400), (130, GND)], BLK, 2, arrow=False); s.dot(130, GND, BLK)
    s.text(140, 300, "+", 14, RED, "bold", "start")
    s.text(140, 418, "−", 14, BLK, "bold", "start")

    # MAX98357A
    MX, MY, MW, MH = 330, 190, 170, 320
    s.rect(MX, MY, MW, MH, LIGHT, NAVY, 2, 6)
    s.text(MX + MW / 2, MY + 24, "U2  MAX98357A", 14, NAVY, "bold")
    s.text(MX + MW / 2, MY + 42, "(DAC + amp. I2S)", 11, TEXT)
    pines_mx = {"VIN": 250, "LRC": 310, "BCLK": 350, "DIN": 390, "GAIN": 425, "SD": 455, "GND": 485}
    for n, y in pines_mx.items():
        sin_conexion = n in ("GAIN", "SD")
        s.path([(MX + MW, y), (MX + MW + 25, y)], DGRAY if sin_conexion else BLK, 1.5, arrow=False)
        s.text(MX + MW - 8, y + 4, n, 12, DGRAY if sin_conexion else TEXT, "bold", "end")
        if sin_conexion:
            s.path([(MX + MW + 19, y - 6), (MX + MW + 31, y + 6)], DGRAY, 1.5, arrow=False)
            s.path([(MX + MW + 19, y + 6), (MX + MW + 31, y - 6)], DGRAY, 1.5, arrow=False)
    s.text(MX + MW + 36, 445, "sin conectar", 10, DGRAY, italic=True, anchor="start")
    s.text(MX + MW + 36, 458, "(mono, 9 dB)", 10, DGRAY, italic=True, anchor="start")
    for n, y in {"OUT+": 330, "OUT−": 410}.items():
        s.path([(MX - 25, y), (MX, y)], BLK, 1.5, arrow=False)
        s.text(MX + 8, y + 4, n, 12, TEXT, "bold", "start")

    # Parlante
    SX = 255
    s.path([(MX - 25, 330), (SX, 330), (SX, 352)], BLK, 1.5, arrow=False)
    s.path([(MX - 25, 410), (SX, 410), (SX, 388)], BLK, 1.5, arrow=False)
    s.add(f'<rect x="{SX - 8}" y="352" width="16" height="36" fill="#fff" stroke="{BLK}" stroke-width="1.5"/>')
    s.add(f'<polygon points="{SX - 8},352 {SX - 30},336 {SX - 30},404 {SX - 8},388" fill="#fff" '
          f'stroke="{BLK}" stroke-width="1.5"/>')
    s.text(SX - 20, 430, "LS1", 12, TEXT, "bold")
    s.text(SX - 20, 446, "4–8 Ω ≤ 3 W", 11, TEXT)

    s.path([(MX + MW + 25, 250), (560, 250), (560, V5)], RED, 2, arrow=False); s.dot(560, V5, RED)
    s.path([(MX + MW + 25, 485), (540, 485), (540, GND)], BLK, 2, arrow=False); s.dot(540, GND, BLK)

    # ESP32-CAM
    EX, EY, EW, EH = 760, 170, 190, 400
    s.rect(EX, EY, EW, EH, LIGHT, NAVY, 2, 6)
    s.text(EX + EW / 2, EY + 24, "U1  ESP32-CAM", 14, NAVY, "bold")
    s.text(EX + EW / 2, EY + 42, "(AI-Thinker)", 11, TEXT)
    for n, y in {"5V": 210, "IO15": 310, "IO14": 350, "IO2": 390, "IO13": 440, "GND": 530}.items():
        s.path([(EX - 25, y), (EX, y)], BLK, 1.5, arrow=False)
        s.text(EX + 8, y + 4, n, 12, TEXT, "bold", "start")
    s.text(EX + 56, 318, "I2S LRC", 10, BLUE, anchor="start")
    s.text(EX + 56, 358, "I2S BCLK", 10, BLUE, anchor="start")
    s.text(EX + 56, 398, "I2S DOUT", 10, BLUE, anchor="start")
    s.text(EX + 56, 448, "pull-up int.", 10, BLUE, anchor="start")
    s.text(EX + EW / 2, 485, "OV2640 integrada;", 11, TEXT, italic=True)
    s.text(EX + EW / 2, 500, "microSD sin usar", 11, TEXT, italic=True)
    for n, y in {"U0TXD": 260, "U0RXD": 300, "IO0": 340, "GND": 380}.items():
        s.path([(EX + EW, y), (EX + EW + 25, y)], DGRAY, 1.5, arrow=False)
        s.text(EX + EW - 8, y + 4, n, 12, "#595959", "bold", "end")
        s.path([(EX + EW + 25, y), (1000, y)], DGRAY, 1.2, arrow=False, dash="4,3")
    s.box(1040, 320, 84, 150, ["J1", "ESP32-CAM-", "MB (CH340)", "USB↔UART0", "reset e IO0", "automáticos"],
          GRAY, DGRAY, size=11)

    s.path([(EX - 25, 210), (700, 210), (700, V5)], RED, 2, arrow=False); s.dot(700, V5, RED)
    s.path([(EX - 25, 530), (720, 530), (720, GND)], BLK, 2, arrow=False); s.dot(720, GND, BLK)

    # Bus I2S: ESP32 -> MAX98357A
    for (y_esp, y_mx) in ((310, 310), (350, 350), (390, 390)):
        s.path([(EX - 25, y_esp), (MX + MW + 25, y_mx)], BLUE, 1.8, arrow=False)

    # Pulsador IO13 -> GND
    PX = 650
    s.path([(EX - 25, 440), (PX, 440), (PX, 480)], BLK, 1.5, arrow=False)
    s.dot(PX, 480, BLK); s.dot(PX, 520, BLK)
    s.path([(PX - 14, 476), (PX - 6, 522)], BLK, 1.8, arrow=False)
    s.path([(PX - 24, 500), (PX - 10, 500)], BLK, 1.5, arrow=False)
    s.path([(PX - 24, 492), (PX - 24, 508)], BLK, 1.5, arrow=False)
    s.text(PX + 12, 496, "S1", 12, TEXT, "bold", "start")
    s.text(PX + 12, 512, "pulsador NA", 11, TEXT, anchor="start")
    s.path([(PX, 520), (PX, GND)], BLK, 1.5, arrow=False); s.dot(PX, GND, BLK)

    # Nota
    s.rect(300, 660, 650, 52, LIGHT, BLUE, 1.5, 6)
    s.text(625, 681, "IO2 es pin de arranque: el DIN del MAX98357A es de alta impedancia y no impide grabar.",
           12, NAVY, "bold")
    s.text(625, 699, "Si la placa no entra en modo de grabación, desconectar DIN mientras se graba.", 12, NAVY)
    s.save("fig_esquematico")


if __name__ == "__main__":
    bloques()
    capas()
    flujo_principal()
    flujo_mensajes()
    esquematico()
    print(f"Diagramas generados en {OUT}" + (" (SVG y PNG)" if cairosvg else " (SVG)"))
