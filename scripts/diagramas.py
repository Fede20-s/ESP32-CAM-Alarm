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
    s.box(550, 290, 120, 54, ["microSD", "bus SDMMC"], "#fff")
    s.box(480, 380, 240, 46, ["PSRAM 4 MB", "buffer de la foto JPEG"], "#fff", size=12)
    s.path([(410, 263), (410, 231)], NAVY, both=True)
    s.path([(550, 263), (550, 231)], NAVY, both=True)
    s.path([(357, 380), (345, 380), (345, 200), (357, 200)], NAVY, both=True)

    # Pulsador
    s.box(130, 200, 170, 60, ["Pulsador", "timbre / alarma"], "#fff")
    s.path([(215, 200), (328, 200)], TEXT)
    s.text(272, 191, "GPIO 13", 12, BLUE, "bold")

    # DFPlayer y parlante
    s.box(130, 330, 170, 74, ["DFPlayer Mini", "decodificador MP3", "+ su propia microSD"], "#fff")
    s.path([(328, 318), (217, 318)], TEXT)
    s.path([(215, 345), (328, 345)], TEXT)
    s.text(272, 310, "IO15 → RX", 12, BLUE, "bold")
    s.text(272, 364, "IO14 ← TX", 12, BLUE, "bold")
    s.text(272, 288, "UART2 · 9600 bps", 11, TEXT, italic=True)
    s.box(130, 460, 170, 54, ["Parlante", "8 Ω · ≤ 3 W"], "#fff")
    s.path([(130, 367), (130, 431)], TEXT)
    s.text(140, 404, "SPK1 / SPK2", 11, BLUE, "bold", "start")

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
    s.text(812, 172, "HTTPS (Internet)", 12, BLUE, "bold", anchor="start")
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

    servicios = {"Alerta": (0, "foto → Telegram"), "Telegram": (1, "bot, mensajes"), "Audio": (2.5, "descarga + play"),
                 "Timbre": (4, "antirrebote"), "Red": (5, "conexión"), "Sistema": (6, "tiempo, reinicio")}
    for n, (i, t) in servicios.items():
        s.box(slot(i), 185, bw, bh, [n, t], "#fff")
    dispositivos = {"Camara": (0, "OV2640"), "Reproductor": (2, "DFPlayerMini_Fast"), "MemoriaSD": (3, "microSD"),
                    "Pulsador": (4, "GPIO 13"), "ModuloWiFi": (5, "estación")}
    for n, (i, t) in dispositivos.items():
        s.box(slot(i), 315, bw + (8 if i == 2 else 0), bh, [n, t], "#fff")
    hal = {"HAL_Camara": (0, "esp_camera"), "HAL_UART": (2, "Serial2"), "HAL_SD": (3, "SD_MMC"),
           "HAL_GPIO": (4, "pinMode/Read"), "HAL_WiFi": (5, "WiFi"), "HAL_Sistema": (6, "millis, ESP")}
    for n, (i, t) in hal.items():
        s.box(slot(i), 445, bw, bh, [n, t], "#fff", size=12)

    s.box(slot(1), 548, 200, 40, ["UniversalTelegramBot · ArduinoJson", "HTTPClient · WiFiClientSecure"],
          "#fff", DGRAY, size=11)
    s.box((slot(0) + slot(6)) / 2, 608, slot(6) - slot(0) + 108, 36,
          ["Núcleo Arduino-ESP32 / ESP-IDF: esp_camera · SD_MMC · Serial2 · WiFi · GPIO · ESP"], "#fff", DGRAY, size=12)

    s.path([(slot(0) + bw / 2, 185), (slot(1) - bw / 2 - 2, 185)], BLUE)   # Alerta -> Telegram
    s.path([(slot(0), 211), (slot(0), 287)], NAVY)
    s.path([(slot(2.5) - 10, 211), (slot(2), 287)], NAVY)
    s.path([(slot(2.5) + 10, 211), (slot(3), 287)], NAVY)
    for i in (4, 5):
        s.path([(slot(i), 211), (slot(i), 287)], NAVY)
    for i in (0, 2, 3, 4, 5):
        s.path([(slot(i), 341), (slot(i), 417)], NAVY)
    s.path([(slot(6), 211), (slot(6), 417)], ORANGE, dash="6,4")          # Sistema -> HAL_Sistema
    s.text(slot(6) + 6, 300, "excepción", 11, ORANGE, "bold", "start")
    s.path([(slot(1), 211), (slot(1), 526)], DGRAY, dash="6,4")           # Telegram -> bibliotecas
    for i in (0, 2, 3, 4, 5, 6):
        s.path([(slot(i), 471), (slot(i), 588)], DGRAY)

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
    s = SVG(900, 1190)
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
    proc(258, ["Audio_Iniciar()", "DFPlayer por UART2 + montar microSD, crear /01"])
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
    s.rect(30, 660, 840, 520, "#FAFCFE", BLUE, 1.2, 10, dash="8,5")
    s.text(C + 16, 684, "loop() — se repite sin bloquear (tiempos con millis)", 14, NAVY, "bold", "start")
    down(638, 707)
    s.dot(C, 712, NAVY)
    down(712, 728)
    s.box(C, 748, PW, 40, ["ahora = Sistema_Millis()"], "#fff", size=12)
    down(768, 790)
    s.diamond(C, 830, 290, 80, ["Timbre_Presionado()", "¿botón y > 500 ms?"])
    s.path([(C + 145, 830), (640, 830), (640, 855)]); s.text(C + 165, 822, "sí", 12, GREEN, "bold")
    s.box(640, 884, 230, 58, ["Alerta_Enviar()", "foto JPEG + instrucciones", "a Telegram"], LIGHT, size=12)
    s.path([(640, 913), (640, 940), (C + 4, 940)])
    s.text(C + 10, 890, "no", 12, ORANGE, "bold", "start")
    down(870, 935)
    s.dot(C, 940)
    down(940, 960)
    s.diamond(C, 1000, 290, 80, ["¿pasaron 2000 ms", "desde el último poll?"])
    s.path([(C - 145, 1000), (80, 1000), (80, 712), (C - 4, 712)]); no(C - 165, 992)
    si(C + 10, 1056)
    down(1040, 1072)
    s.diamond(C, 1102, 230, 60, ["¿Red_Conectada()?"], size=12)
    s.path([(C - 115, 1102), (180, 1102), (180, 1127)]); no(C - 132, 1094)
    s.path([(C + 115, 1102), (600, 1102), (600, 1127)]); s.text(C + 132, 1094, "sí", 12, GREEN, "bold")
    s.box(180, 1146, 170, 36, ["Red_Reconectar()"], LORANGE, ORANGE, size=12)
    s.path([(95, 1146), (80, 1146), (80, 1000)], arrow=False)
    s.dot(80, 1000)
    s.box(600, 1146, 340, 36, ["Telegram_AtenderMensajes(procesarMensaje) → Fig. 5"], LIGHT, size=12)
    s.path([(770, 1146), (850, 1146), (850, 712), (C + 4, 712)])
    s.save("fig_flujo_principal")


# ════════════════════════════════════════════════════════════
#  4. Diagrama de flujo: atencion de un mensaje
# ════════════════════════════════════════════════════════════
def flujo_mensajes():
    s = SVG(920, 980)
    C = 330

    def si(x, y):
        s.text(x, y, "sí", 12, GREEN, "bold", "start")

    def no(x, y):
        s.text(x, y, "no", 12, ORANGE, "bold")

    def error(cx, cy, ls, h=44):
        s.box(cx, cy, 190, h, ls, LORANGE, ORANGE, size=12)

    terminal(s, C, 40, "procesarMensaje(msg)", 230)
    s.path([(C, 60), (C, 82)])
    s.diamond(C, 122, 270, 80, ["Telegram_ChatAutorizado()", "¿CHAT_ID correcto?"])
    s.path([(C + 135, 122), (790, 122), (790, 146)]); no(C + 160, 114)
    error(790, 170, ["Ignorar el mensaje", "(solo se registra en Log)"])
    si(C + 10, 177)
    s.path([(C, 162), (C, 192)])
    s.diamond(C, 232, 220, 80, ["¿tipo de", "mensaje?"])

    # Rama texto ("message")
    TX = 150
    s.path([(C - 110, 232), (TX, 232), (TX, 278)])
    s.text(TX + 40, 224, "\"message\"", 12, BLUE, "bold")
    s.diamond(TX, 320, 200, 80, ["¿texto ==", "/reproducir?"], size=12)
    si(TX + 10, 374)
    s.path([(TX, 360), (TX, 398)])
    s.box(TX, 428, 210, 58, ["Avisar \"Reproduciendo…\"", "Audio_Reproducir()"], LIGHT, size=12)
    s.path([(TX + 100, 320), (310, 320), (310, 500)])
    s.text(TX + 125, 312, "no", 12, ORANGE, "bold")
    s.box(310, 530, 220, 56, ["Enviar texto de ayuda", "(comandos disponibles)"], "#fff", size=12)

    # Rama audio ("voice" / "audio")
    AX = 560
    s.path([(C + 110, 232), (AX, 232), (AX, 258)])
    s.text(C + 125, 224, "\"voice\" / \"audio\"", 12, BLUE, "bold", "start")
    s.diamond(AX, 298, 220, 80, ["¿se obtuvo", "el file_id?"], size=12)
    s.path([(AX + 110, 298), (790, 298), (790, 322)]); no(AX + 130, 290)
    error(790, 352, ["Avisar: reenviarlo", "como ARCHIVO de audio"], 56)
    si(AX + 10, 352)
    s.path([(AX, 338), (AX, 368)])
    s.box(AX, 396, 250, 52, ["Avisar \"Descargando audio…\"", "Telegram_ObtenerUrlArchivo()"], "#fff", size=12)
    s.path([(AX, 422), (AX, 446)])
    s.diamond(AX, 482, 200, 70, ["¿URL válida?"], size=12)
    s.path([(AX + 100, 482), (790, 482), (790, 504)]); no(AX + 120, 474)
    error(790, 526, ["Avisar error de URL"])
    si(AX + 10, 532)
    s.path([(AX, 517), (AX, 546)])
    s.box(AX, 574, 250, 54, ["Audio_Descargar(url)", "HTTP GET → /01/001.mp3 en la SD"], "#fff", size=12)
    s.path([(AX, 601), (AX, 626)])
    s.diamond(AX, 664, 220, 74, ["¿se escribió", "al menos 1 byte?"], size=12)
    s.path([(AX + 110, 664), (790, 664), (790, 688)]); no(AX + 130, 656)
    error(790, 710, ["Avisar error de SD"])
    si(AX + 10, 716)
    s.path([(AX, 701), (AX, 728)])
    s.box(AX, 760, 250, 62, ["Esperar 300 ms · Audio_Reproducir()", "Avisar \"Reproduciendo en el speaker!\""],
          LIGHT, size=12)

    # Uniones hacia el fin
    FY = 880
    s.path([(TX - 105, 428), (40, 428), (40, FY), (C - 4, FY)])
    s.path([(310, 558), (310, FY)], arrow=False)
    s.path([(AX, 791), (AX, FY), (C + 4, FY)])
    s.path([(885, 170), (900, 170), (900, FY), (AX, FY)], arrow=False)
    for y in (352, 526, 710):
        s.path([(885, y), (900, y)], arrow=False)
    s.dot(310, FY); s.dot(AX, FY)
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

    # DFPlayer Mini
    DX, DY, DW, DH = 300, 210, 170, 300
    s.rect(DX, DY, DW, DH, LIGHT, NAVY, 2, 6)
    s.text(DX + DW / 2, DY + 24, "U2  DFPlayer Mini", 14, NAVY, "bold")
    s.text(DX + DW / 2, DY + 42, "(MP3-TF-16P)", 11, TEXT)
    for n, y in {"VCC (1)": 270, "RX (2)": 310, "TX (3)": 370, "GND (7)": 470}.items():
        s.path([(DX + DW, y), (DX + DW + 25, y)], BLK, 1.5, arrow=False)
        s.text(DX + DW - 8, y + 4, n, 12, TEXT, "bold", "end")
    for n, y in {"SPK1 (6)": 330, "SPK2 (8)": 410}.items():
        s.path([(DX - 25, y), (DX, y)], BLK, 1.5, arrow=False)
        s.text(DX + 8, y + 4, n, 12, TEXT, "bold", "start")
    s.text(DX + DW / 2, DY + DH - 16, "ranura microSD propia", 11, TEXT, italic=True)

    # Parlante
    SX = 230
    s.path([(DX - 25, 330), (SX, 330), (SX, 352)], BLK, 1.5, arrow=False)
    s.path([(DX - 25, 410), (SX, 410), (SX, 388)], BLK, 1.5, arrow=False)
    s.add(f'<rect x="{SX - 8}" y="352" width="16" height="36" fill="#fff" stroke="{BLK}" stroke-width="1.5"/>')
    s.add(f'<polygon points="{SX - 8},352 {SX - 30},336 {SX - 30},404 {SX - 8},388" fill="#fff" '
          f'stroke="{BLK}" stroke-width="1.5"/>')
    s.text(SX - 20, 430, "LS1", 12, TEXT, "bold")
    s.text(SX - 20, 446, "8 Ω ≤ 3 W", 11, TEXT)

    s.path([(DX + DW + 25, 270), (520, 270), (520, V5)], RED, 2, arrow=False); s.dot(520, V5, RED)
    s.path([(DX + DW + 25, 470), (500, 470), (500, GND)], BLK, 2, arrow=False); s.dot(500, GND, BLK)

    # ESP32-CAM
    EX, EY, EW, EH = 760, 170, 190, 400
    s.rect(EX, EY, EW, EH, LIGHT, NAVY, 2, 6)
    s.text(EX + EW / 2, EY + 24, "U1  ESP32-CAM", 14, NAVY, "bold")
    s.text(EX + EW / 2, EY + 42, "(AI-Thinker)", 11, TEXT)
    for n, y in {"5V": 210, "IO15": 310, "IO14": 370, "IO13": 430, "GND": 530}.items():
        s.path([(EX - 25, y), (EX, y)], BLK, 1.5, arrow=False)
        s.text(EX + 8, y + 4, n, 12, TEXT, "bold", "start")
    s.text(EX + 60, 318, "UART2 TX", 10, BLUE, anchor="start")
    s.text(EX + 60, 378, "UART2 RX", 10, BLUE, anchor="start")
    s.text(EX + 60, 438, "pull-up int.", 10, BLUE, anchor="start")
    s.text(EX + EW / 2, 480, "OV2640 y microSD", 11, TEXT, italic=True)
    s.text(EX + EW / 2, 495, "integradas en la placa", 11, TEXT, italic=True)
    prog = {"U0TXD": 260, "U0RXD": 300, "IO0": 340, "GND": 380}
    for n, y in prog.items():
        s.path([(EX + EW, y), (EX + EW + 25, y)], DGRAY, 1.5, arrow=False)
        s.text(EX + EW - 8, y + 4, n, 12, "#595959", "bold", "end")
        s.path([(EX + EW + 25, y), (1000, y)], DGRAY, 1.2, arrow=False, dash="4,3")
    s.box(1040, 320, 84, 150, ["J1", "ESP32-CAM-", "MB (CH340)", "USB↔UART0", "reset e IO0", "automáticos"],
          GRAY, DGRAY, size=11)

    s.path([(EX - 25, 210), (700, 210), (700, V5)], RED, 2, arrow=False); s.dot(700, V5, RED)
    s.path([(EX - 25, 530), (720, 530), (720, GND)], BLK, 2, arrow=False); s.dot(720, GND, BLK)

    # IO15 -> R1 -> nodo -> RX del DFPlayer ; nodo -> R2 -> GND
    NX = 560
    m = (EX - 25 + NX) / 2
    s.path([(EX - 25, 310), (m + 22, 310)], BLK, 1.5, arrow=False)
    s.add(f'<rect x="{m - 22}" y="302" width="44" height="16" fill="#fff" stroke="{BLK}" stroke-width="1.5"/>')
    s.path([(m - 22, 310), (NX, 310)], BLK, 1.5, arrow=False)
    s.text(m, 296, "R1 1 kΩ", 11, TEXT, "bold")
    s.path([(NX, 310), (DX + DW + 25, 310)], BLUE, 1.8, arrow=False)
    s.dot(NX, 310, BLK)
    s.path([(NX, 310), (NX, 433)], BLK, 1.5, arrow=False)
    s.add(f'<rect x="{NX - 8}" y="433" width="16" height="44" fill="#fff" stroke="{BLK}" stroke-width="1.5"/>')
    s.path([(NX, 477), (NX, GND)], BLK, 1.5, arrow=False); s.dot(NX, GND, BLK)
    s.text(NX + 14, 459, "R2 2 kΩ", 11, TEXT, "bold", "start")

    # TX del DFPlayer -> IO14 (salta por encima de R2)
    s.path([(DX + DW + 25, 370), (NX - 8, 370)], BLUE, 1.8, arrow=False)
    s.add(f'<path d="M {NX - 8},370 A 8,8 0 0 1 {NX + 8},370" fill="none" stroke="{BLUE}" stroke-width="1.8"/>')
    s.path([(NX + 8, 370), (EX - 25, 370)], BLUE, 1.8, arrow=False)
    s.text(640, 362, "TX → IO14", 11, BLUE, "bold")

    # Pulsador IO13 -> GND
    PX = 650
    s.path([(EX - 25, 430), (PX, 430), (PX, 470)], BLK, 1.5, arrow=False)
    s.dot(PX, 470, BLK); s.dot(PX, 510, BLK)
    s.path([(PX - 14, 466), (PX - 6, 512)], BLK, 1.8, arrow=False)
    s.path([(PX - 24, 490), (PX - 10, 490)], BLK, 1.5, arrow=False)
    s.path([(PX - 24, 482), (PX - 24, 498)], BLK, 1.5, arrow=False)
    s.text(PX + 12, 486, "S1", 12, TEXT, "bold", "start")
    s.text(PX + 12, 502, "pulsador NA", 11, TEXT, anchor="start")
    s.path([(PX, 510), (PX, GND)], BLK, 1.5, arrow=False); s.dot(PX, GND, BLK)

    # Advertencia
    s.rect(300, 660, 650, 52, LORANGE, ORANGE, 1.5, 6)
    s.text(625, 681, "ATENCIÓN: IO13, IO14 e IO15 también son D3, CLK y CMD de la microSD integrada (bus SDMMC).",
           12, ORANGE, "bold")
    s.text(625, 699, "Con la SD montada en modo 4 bits hay conflicto con el pulsador y la UART2 (ver README).", 12, ORANGE)
    s.save("fig_esquematico")


if __name__ == "__main__":
    bloques()
    capas()
    flujo_principal()
    flujo_mensajes()
    esquematico()
    print(f"Diagramas generados en {OUT}" + (" (SVG y PNG)" if cairosvg else " (SVG)"))
