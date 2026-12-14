"""
Genera el informe tecnico del proyecto en Word (.docx).

Uso:
    pip install python-docx cairosvg
    python3 scripts/informe.py [salida.docx]

Por defecto escribe Informe_Arquitectura_ESP32_Alarma.docx en la raiz del
repositorio; .gitignore excluye los .docx porque el informe se guarda en Google
Drive, no en Git. Las figuras
salen de docs/diagramas/*.svg (generadas con scripts/diagramas.py), que se
convierten a PNG en una carpeta temporal para insertarlas en el documento.
Para cambiar el contenido del informe, editar los textos de este script y
volver a ejecutarlo.
"""
import re
import sys
import tempfile
from pathlib import Path

import cairosvg
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

RAIZ = Path(__file__).resolve().parent.parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "Informe_Arquitectura_ESP32_Alarma.docx"

# Figuras: SVG del repositorio convertidos a PNG (Word no inserta SVG sin PNG de respaldo)
FIG = tempfile.mkdtemp(prefix="informe_fig_")
for svg in (RAIZ / "docs" / "diagramas").glob("*.svg"):
    cairosvg.svg2png(url=str(svg), write_to=f"{FIG}/{svg.stem}.png", scale=2)

NAVY = RGBColor(0x1F, 0x4E, 0x79)
BLUE = RGBColor(0x2E, 0x75, 0xB6)
TEXT = RGBColor(0x26, 0x26, 0x26)
GRAYT = RGBColor(0x59, 0x59, 0x59)
FONT = "Calibri"

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2.2)
sec.top_margin, sec.bottom_margin = Cm(2.2), Cm(2.0)

st = doc.styles["Normal"]
st.font.name = FONT
st.font.size = Pt(11)
st.font.color.rgb = TEXT
st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
st.paragraph_format.space_after = Pt(6)
st.paragraph_format.line_spacing = 1.12

for lvl, size, color, before in ((1, 16, NAVY, 18), (2, 13, BLUE, 12), (3, 11.5, NAVY, 10)):
    h = doc.styles[f"Heading {lvl}"]
    h.font.name = FONT
    h.font.size = Pt(size)
    h.font.bold = True
    h.font.color.rgb = color
    h.element.rPr.rFonts.set(qn("w:ascii"), FONT)
    h.element.rPr.rFonts.set(qn("w:hAnsi"), FONT)
    h.paragraph_format.space_before = Pt(before)
    h.paragraph_format.space_after = Pt(6)
    h.paragraph_format.keep_with_next = True


def shade(cell, hex_color):
    """Pintar el fondo de una celda (color en hexadecimal, sin #)."""
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def borders(table, color="9DB9D3"):
    """Bordes finos en todas las celdas de una tabla."""
    tblPr = table._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "4")
        e.set(qn("w:space"), "0")
        e.set(qn("w:color"), color)
        b.append(e)
    # tblBorders va antes de tblLayout / tblCellMar / tblLook
    look = tblPr.find(qn("w:tblLook"))
    if look is not None:
        look.addprevious(b)
    else:
        tblPr.append(b)


def fijar_anchos(t, widths):
    """Fijar el ancho de cada columna en cm (Word y LibreOffice lo respetan)."""
    t.autofit = False
    grid = t._tbl.tblGrid
    for gc, w in zip(grid.findall(qn("w:gridCol")), widths):
        gc.set(qn("w:w"), str(int(Cm(w).twips)))
    for row in t.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Cm(w)


def runs(p, text, size=None, color=None, bold=False, italic=False, mono=False):
    """Agregar texto con **negrita** y `codigo` simples."""
    for part in re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", text):
        if not part:
            continue
        b, m = bold, mono
        if part.startswith("**"):
            part, b = part[2:-2], True
        elif part.startswith("`"):
            part, m = part[1:-1], True
        r = p.add_run(part)
        r.bold = b
        r.italic = italic
        if size:
            r.font.size = Pt(size)
        if color:
            r.font.color.rgb = color
        if m:
            r.font.name = "Consolas"
            r._element.rPr.rFonts.set(qn("w:hAnsi"), "Consolas")
            if not size:
                r.font.size = Pt(10)
    return p


def para(text, **kw):
    """Agregar un parrafo de texto normal."""
    return runs(doc.add_paragraph(), text, **kw)


def bullets(items):
    """Agregar una lista con viñetas."""
    for it in items:
        runs(doc.add_paragraph(style="List Bullet"), it)


def table(header, rows, widths=None, size=9.5):
    """Agregar una tabla con encabezado azul y filas alternadas."""
    t = doc.add_table(rows=1, cols=len(header))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    borders(t)
    for i, h in enumerate(header):
        c = t.rows[0].cells[i]
        shade(c, "1F4E79")
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        runs(p, h, size=size, color=RGBColor(0xFF, 0xFF, 0xFF), bold=True)
    for k, row in enumerate(rows):
        cells = t.add_row().cells
        for i, v in enumerate(row):
            if k % 2 == 1:
                shade(cells[i], "EAF1F8")
            runs(cells[i].paragraphs[0], v, size=size)
    if not widths:
        widths = [16.6 / len(header)] * len(header)
    fijar_anchos(t, widths)
    for row in t.rows:
        for c in row.cells:
            for p in c.paragraphs:
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.space_before = Pt(2)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def caja(titulo, lineas, fill="EAF1F8", mono=False):
    """Agregar un recuadro destacado (notas) o de codigo si mono=True."""
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    borders(t, "2E75B6")
    c = t.rows[0].cells[0]
    shade(c, fill)
    fijar_anchos(t, [16.6])
    p = c.paragraphs[0]
    if titulo:
        runs(p, titulo, bold=True, color=NAVY, size=10.5)
        p = c.add_paragraph()
    for i, ln in enumerate(lineas):
        if i:
            p = c.add_paragraph()
        p.paragraph_format.space_after = Pt(1 if mono else 3)
        if mono:
            r = p.add_run(ln)
            r.font.name = "Consolas"
            r._element.rPr.rFonts.set(qn("w:hAnsi"), "Consolas")
            r.font.size = Pt(9)
        else:
            runs(p, ln, size=10)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def figura(nombre, ancho, pie):
    """Insertar una figura centrada (PNG de FIG) con su epigrafe."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(f"{FIG}/{nombre}.png", width=Cm(ancho))
    c = doc.add_paragraph()
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    runs(c, pie, size=9.5, color=GRAYT, italic=True)


def campo(p, instr):
    """Insertar un campo de Word, por ejemplo PAGE o NUMPAGES."""
    r = p.add_run()
    a = OxmlElement("w:fldChar"); a.set(qn("w:fldCharType"), "begin"); r._r.append(a)
    r2 = p.add_run()
    i = OxmlElement("w:instrText"); i.set(qn("xml:space"), "preserve"); i.text = instr; r2._r.append(i)
    r3 = p.add_run()
    b = OxmlElement("w:fldChar"); b.set(qn("w:fldCharType"), "end"); r3._r.append(b)
    for r in (r, r2, r3):
        r.font.size = Pt(8.5)
        r.font.color.rgb = GRAYT


# ── Portada ─────────────────────────────────────────────────
for _ in range(6):
    doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
runs(p, "INFORME TÉCNICO DE ARQUITECTURA DE SOFTWARE", size=12, color=BLUE, bold=True)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
runs(p, "Sistema de Alarma Inteligente", size=30, color=NAVY, bold=True)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
runs(p, "ESP32-CAM + Telegram Bot + amplificador I2S MAX98357A", size=15, color=BLUE)
for _ in range(8):
    doc.add_paragraph()
for t in ("Autor: Peretti Federico Ariel", "Repositorio: github.com/Fede20-s/ESP32-CAM-Alarm",
          "Fecha: Diciembre 2026", "Versión: 3.0.0"):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2)
    runs(p, t, size=11.5, color=TEXT)

# Seccion de contenido con encabezado y pie
body = doc.add_section(WD_SECTION.NEW_PAGE)
sec.different_first_page_header_footer = True
body.different_first_page_header_footer = False
body.header.is_linked_to_previous = False
body.footer.is_linked_to_previous = False
hp = body.header.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
runs(hp, "Informe Técnico | Sistema de Alarma Inteligente ESP32-CAM | v3.0.0 | Diciembre 2026",
     size=8.5, color=GRAYT)
fp = body.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
runs(fp, "github.com/Fede20-s/ESP32-CAM-Alarm  |  Página ", size=8.5, color=GRAYT)
campo(fp, "PAGE")
runs(fp, " de ", size=8.5, color=GRAYT)
campo(fp, "NUMPAGES")

H = doc.add_heading

# ── 1 ───────────────────────────────────────────────────────
H("1. Resumen ejecutivo", 1)
para("Este informe describe el hardware y la arquitectura de software del sistema de alarma inteligente "
     "desarrollado sobre la placa ESP32-CAM. Al presionar un pulsador, la placa toma una foto y la envía por "
     "Telegram. Desde Telegram se puede responder con una nota de voz o un archivo de audio, que la placa "
     "reproduce por un parlante a través de un amplificador I2S MAX98357A.")
para("La versión 3.0.0 cambia la etapa de audio. El DFPlayer Mini y la microSD se reemplazan por el "
     "MAX98357A: el audio ya no se descarga a una tarjeta, sino que se recibe por streaming desde Telegram y "
     "se decodifica en el propio ESP32, incluido el formato OGG/Opus de las notas de voz. Con este cambio se "
     "resuelven las tres limitaciones que documentaba la versión 2.0.0. El firmware conserva la arquitectura "
     "en cuatro capas (Aplicación, Servicios, Dispositivos y HAL).")
caja("Datos clave del proyecto", [
    "**Plataforma:** ESP32-CAM AI-Thinker (Xtensa LX6 de doble núcleo, 240 MHz, 520 KB de SRAM + 4 MB de PSRAM) sobre una ESP32-CAM-MB",
    "**Audio:** MAX98357A (DAC + amplificador clase D) por I2S; decodificación MP3, AAC y OGG/Opus en el ESP32",
    "**Framework:** Arduino sobre PlatformIO (espressif32@6.5.0)",
    "**Comunicación:** WiFi 802.11 b/g/n, HTTPS contra la API de bots de Telegram",
    "**Firmware:** 4 capas, 15 módulos .h/.cpp más main.cpp, convención `Modulo_Funcion()` y documentación Doxygen",
    "**Uso de memoria (compilación de la v3.0.0):** 16,5 % de RAM y 42,2 % de Flash",
])

H("1.1 Cambios respecto de la versión 2.0.0", 2)
table(["Aspecto", "Versión 2.0.0", "Versión 3.0.0"], [
    ["Etapa de audio", "DFPlayer Mini por UART2 + parlante", "MAX98357A por I2S + parlante"],
    ["Almacenamiento del audio", "Descarga a /01/001.mp3 en la microSD de la ESP32-CAM",
     "Ninguno: streaming desde el enlace de Telegram"],
    ["Formatos de audio", "MP3, WAV, WMA (las notas de voz OGG/Opus no se podían reproducir)",
     "OGG/Opus, MP3, AAC, Vorbis y FLAC, decodificados en el ESP32"],
    ["Pines", "SD_MMC de 4 bits en conflicto con el pulsador y la UART",
     "IO14, IO15 e IO2 para I2S; IO13 libre para el pulsador; microSD sin usar"],
    ["Lectura de mensajes", "getUpdates de UniversalTelegramBot (no informaba las notas de voz)",
     "getUpdates propio con filtro de ArduinoJson; tipos TEXTO, VOZ, AUDIO y OTRO"],
    ["/reproducir", "Repetía el archivo de la microSD", "Repite el último enlace mientras siga vigente (hasta 1 h)"],
    ["Pulsador durante el audio", "—", "Corta el audio y saca la foto"],
    ["Cámara", "camera_config_t sin inicializar",
     "Inicializada en cero, GRAB_LATEST y ubicación del buffer explícita"],
    ["Módulos", "Reproductor, MemoriaSD, HAL_UART, HAL_SD, Audio", "Amplificador y Voz"],
], [3.4, 6.2, 7.0])

# ── 2 ───────────────────────────────────────────────────────
H("2. Hardware del sistema", 1)
para("El hardware está compuesto por una placa ESP32-CAM AI-Thinker con su cámara OV2640, un módulo "
     "amplificador MAX98357A, un parlante de 4 a 8 Ω, un pulsador de activación y una placa programadora "
     "ESP32-CAM-MB, que también alimenta el conjunto desde un puerto USB de 5 V.")
H("2.1 Diagrama en bloques", 2)
para("La Figura 1 muestra los bloques físicos del sistema y cómo se comunican. La ESP32-CAM es el centro: lee "
     "el pulsador, maneja la cámara integrada, decodifica el audio y lo envía por I2S al MAX98357A, y se "
     "conecta por WiFi a la API de Telegram, donde el usuario recibe la foto y envía las notas de voz. La "
     "ESP32-CAM-MB, montada debajo de la placa, aporta la alimentación y el enlace USB para programar y ver la "
     "consola.")
figura("fig_bloques", 16.4, "Figura 1. Diagrama en bloques del sistema.")

H("2.2 Componentes y justificación de la elección", 2)
H("ESP32-CAM AI-Thinker", 3)
para("Placa de desarrollo basada en el microcontrolador ESP32 de Espressif. Integra WiFi, Bluetooth, una "
     "cámara OV2640, 4 MB de PSRAM y una ranura para microSD en un módulo compacto y de bajo costo.")
table(["Característica", "Valor"], [
    ["Procesador", "Xtensa LX6 de doble núcleo"], ["Frecuencia", "Hasta 240 MHz"], ["SRAM", "520 KB"],
    ["PSRAM", "4 MB"], ["WiFi", "IEEE 802.11 b/g/n"], ["Bluetooth", "BLE y Bluetooth clásico"],
    ["Cámara", "OV2640 integrada"], ["Periféricos usados", "Cámara (DVP + SCCB), I2S, GPIO, WiFi"],
    ["Alimentación", "5 V"],
], [6, 10])
para("**Justificación de la elección**", color=NAVY)
bullets([
    "Integra cámara y WiFi en una sola placa.",
    "Tiene bajo costo frente a alternativas como una Raspberry Pi.",
    "Su capacidad alcanza para capturar imágenes JPEG, mantener comunicaciones HTTPS y decodificar audio Opus o MP3 en software.",
    "Incluye un periférico I2S que permite sacar audio digital sin un reproductor externo.",
    "Es compatible con el framework Arduino y PlatformIO, y tiene amplia documentación y soporte de la comunidad.",
])

H("Cámara OV2640", 3)
para("Sensor de imagen CMOS de 2 megapíxeles incorporado en la ESP32-CAM.")
table(["Característica", "Valor"], [
    ["Resolución máxima", "1600 × 1200 px (UXGA)"],
    ["Resolución usada", "800 × 600 (SVGA) con PSRAM; 640 × 480 (VGA) sin PSRAM"],
    ["Formato de salida", "JPEG comprimido por el propio sensor"],
    ["Interfaz de imagen", "Paralela de 8 bits (DVP), con señales PCLK, VSYNC y HREF"],
    ["Interfaz de control", "SCCB (compatible con I2C), para configurar el sensor"],
    ["Modo de captura", "CAMERA_GRAB_LATEST: siempre el cuadro más reciente"],
], [6, 10])
para("**Función en el sistema:** captura una foto cuando se presiona el pulsador. La imagen se envía por "
     "Telegram para que el usuario verifique el evento a distancia.")
para("**Justificación de la elección**", color=NAVY)
bullets([
    "Viene integrada en la ESP32-CAM, lo que reduce costo, cableado, consumo y complejidad del diseño.",
    "Entrega la imagen ya comprimida en JPEG, lo que disminuye el uso de memoria y el ancho de banda al transmitirla.",
])

H("Amplificador MAX98357A", 3)
para("Módulo que combina un DAC y un amplificador clase D. Recibe el audio digital por I2S y entrega la señal "
     "amplificada directamente al parlante, sin filtro de salida.")
table(["Característica", "Valor"], [
    ["Alimentación", "2,5 V a 5,5 V (se usa 5 V)"],
    ["Entrada", "I2S (BCLK, LRC, DIN), de 8 a 96 kHz"],
    ["Salida", "Clase D en puente, parlante de 4 a 8 Ω"],
    ["Potencia", "Hasta 3,2 W sobre 4 Ω a 5 V"],
    ["Ganancia", "9 dB con GAIN sin conectar (ajustable de 3 a 15 dB)"],
    ["Canal", "Con SD sin conectar mezcla izquierdo y derecho (mono)"],
], [6, 10])
para("**Función en el sistema:** convierte en sonido el audio que el ESP32 decodifica a partir de las notas de "
     "voz y los audios recibidos por Telegram.")
para("**Justificación de la elección**", color=NAVY)
bullets([
    "Reemplaza a la vez al DFPlayer Mini y a la microSD: el ESP32 decodifica el audio y no hace falta guardarlo.",
    "Permite reproducir las notas de voz de Telegram (OGG/Opus), que el DFPlayer no decodificaba.",
    "Usa solo tres pines digitales, y libera los de la microSD que entraban en conflicto con el pulsador.",
    "Es eficiente (clase D), pequeño, de bajo costo y no necesita componentes externos.",
])

H("Pulsador de activación", 3)
para("Pulsador normalmente abierto conectado entre IO13 y GND. La entrada usa la resistencia pull-up interna "
     "del ESP32.")
table(["Característica", "Valor"], [
    ["Estado en reposo", "Nivel lógico alto (pull-up interno)"],
    ["Al presionar", "Nivel bajo: el pin queda conectado a GND"],
    ["Detección", "Lectura digital con antirrebote por software de 500 ms (servicio Timbre)"],
], [6, 10])
para("**Justificación de la elección**", color=NAVY)
bullets([
    "Simula la detección de un evento durante el desarrollo y simplifica las pruebas.",
    "En versiones futuras puede reemplazarse por sensores de movimiento (PIR) o de apertura (magnéticos), sin cambiar más que el dispositivo Pulsador y su pin.",
])

H("Parlante", 3)
para("Parlante de 4 a 8 Ω y hasta 3 W conectado a la salida OUT+ / OUT− del MAX98357A.")
para("**Función en el sistema:** reproduce los mensajes de voz enviados por el usuario a través de Telegram.")
para("**Justificación de la elección:** es compatible con la salida del amplificador y es una solución "
     "económica y sencilla. Como la salida es en puente, ninguno de los dos terminales debe ir a masa.")

H("Placa programadora ESP32-CAM-MB", 3)
para("Placa base que se encastra debajo de la ESP32-CAM. Incorpora un conversor USB-serie CH340, un conector "
     "micro-USB y los botones de reset e IO0.")
table(["Característica", "Valor"], [
    ["Conversión", "USB ↔ UART0 (U0TXD / U0RXD)"],
    ["Alimentación", "5 V desde el USB hacia la ESP32-CAM y el MAX98357A"],
    ["Programación", "Reinicio y entrada al modo de grabación automáticos"],
    ["Consola", "Salida del módulo Log a 115200 bps por el mismo USB"],
], [6, 10])
para("**Justificación de la elección**", color=NAVY)
bullets([
    "No hace falta un conversor USB-TTL externo ni puentear IO0 a GND a mano para grabar.",
    "Con un solo cable USB se alimenta la placa, se graba el firmware y se lee la consola.",
    "Como el amplificador toma 5 V de la misma línea, conviene un cargador o puerto USB de al menos 2 A: la cámara, el WiFi y el audio tienen picos de consumo simultáneos.",
])

H("2.3 Resumen de interfaces y pines", 2)
table(["Componente", "Interfaz", "Pines ESP32", "Función"], [
    ["ESP32-CAM AI-Thinker", "—", "—", "Controlador principal con WiFi, cámara y PSRAM integradas"],
    ["Cámara OV2640", "Paralela 8 bits + SCCB", "Integrados (Pines.h)",
     "Foto JPEG: SVGA calidad 10 con PSRAM, VGA calidad 12 sin PSRAM"],
    ["Pulsador NA", "GPIO digital", "IO13 (pull-up interno)", "Dispara la alarma; activo en nivel bajo"],
    ["MAX98357A", "I2S", "IO14 (BCLK), IO15 (LRC), IO2 (DIN)", "DAC y amplificador del audio decodificado"],
    ["Parlante", "Analógica", "OUT+ / OUT− del MAX98357A", "Salida de audio, 4 a 8 Ω y hasta 3 W"],
    ["ESP32-CAM-MB", "USB ↔ UART0", "5V, GND, U0TXD, U0RXD, IO0, RST", "Alimentación, programación y consola"],
], [3.4, 3.2, 4.4, 5.6])
para("La ranura microSD de la ESP32-CAM no se usa. Sus pines (IO2, IO4, IO12, IO13, IO14 e IO15) quedan "
     "libres, y por eso se pueden asignar al pulsador y al bus I2S.")

H("2.4 Esquemático de conexiones", 2)
para("La Figura 2 muestra el conexionado. La ESP32-CAM-MB entrega los 5 V del USB a la ESP32-CAM, y el "
     "MAX98357A toma la alimentación de esa misma línea, con masa común. Las tres líneas I2S van directo del "
     "ESP32 al amplificador, sin resistencias: el MAX98357A acepta niveles lógicos de 3,3 V. El pulsador "
     "conecta IO13 a masa y usa el pull-up interno.")
figura("fig_esquematico", 16.6, "Figura 2. Esquemático de conexiones. J1 es la ESP32-CAM-MB: aporta los 5 V y "
       "el enlace USB ↔ UART0 para grabar y ver la consola.")
table(["Desde", "Hacia", "Señal / nota"], [
    ["ESP32-CAM-MB, 5 V del USB", "ESP32-CAM 5V, MAX98357A VIN", "Alimentación"],
    ["ESP32-CAM-MB, GND", "ESP32-CAM GND, MAX98357A GND, S1", "Masa común"],
    ["ESP32-CAM-MB, CH340", "ESP32-CAM U0TXD, U0RXD, IO0, RST", "Programación y consola (encastre directo)"],
    ["ESP32-CAM IO14", "MAX98357A BCLK", "Reloj de bit I2S (I2S_BCLK_PIN)"],
    ["ESP32-CAM IO15", "MAX98357A LRC", "Selección de canal / reloj de trama (I2S_LRC_PIN)"],
    ["ESP32-CAM IO2", "MAX98357A DIN", "Datos de audio (I2S_DOUT_PIN)"],
    ["ESP32-CAM IO13", "S1 → GND", "Pulsador, INPUT_PULLUP (PIN_BOTON)"],
    ["MAX98357A OUT+ / OUT−", "Parlante LS1", "Salida en puente; ningún terminal a masa"],
    ["MAX98357A SD y GAIN", "Sin conectar", "Mono (L+R)/2 y ganancia de 9 dB"],
], [4.6, 5.4, 6.6])
caja("Nota sobre IO2", [
    "IO2 es un pin de arranque: debe estar en bajo o flotante para que el ESP32 entre en modo de grabación. "
    "El DIN del MAX98357A es una entrada de alta impedancia, por lo que no debería impedirlo. Si la placa no "
    "entra en modo de grabación con el amplificador conectado, desconectar DIN mientras se graba.",
])

# ── 3 ───────────────────────────────────────────────────────
H("3. Arquitectura de software en capas", 1)
para("El firmware se organiza en cuatro capas. Cada una usa solo la inmediatamente inferior, de modo que un "
     "cambio de hardware o de biblioteca queda contenido en una sola capa. El reemplazo del DFPlayer por el "
     "MAX98357A en esta versión es un ejemplo: cambiaron el dispositivo de audio, su servicio, los pines y una "
     "línea de main.cpp. La Figura 3 muestra los módulos de cada capa y sus dependencias.")
H("3.1 Visión general", 2)
figura("fig_capas", 16.6, "Figura 3. Arquitectura en capas y dependencias entre módulos. La flecha naranja es "
       "la única excepción permitida.")
table(["Capa", "Responsabilidad", "Módulos"], [
    ["Aplicación", "Qué hace la alarma: arranque, lazo principal y respuesta a cada mensaje. No conoce pines ni bibliotecas.", "main.cpp"],
    ["Servicios", "Funcionalidades completas: enviar la alerta con foto, reproducir los audios recibidos, hablar con el bot, antirrebote y conexión a la red.", "Alerta, Voz, Telegram, Timbre, Red, Sistema"],
    ["Dispositivos", "Un módulo por componente físico: sabe cómo está conectado y cómo configurarlo.", "Camara, Amplificador, Pulsador, ModuloWiFi"],
    ["HAL", "Única capa que llama directamente al núcleo Arduino-ESP32 / ESP-IDF.", "HAL_Camara, HAL_GPIO, HAL_WiFi, HAL_Sistema"],
], [2.8, 8.4, 5.4])

H("3.2 Reglas de dependencia", 2)
bullets([
    "Cada capa usa solo la de abajo: Aplicación → Servicios → Dispositivos → HAL.",
    "Un servicio puede usar otros servicios; por ejemplo, Alerta usa Telegram para enviar la foto.",
    "Configuracion (Pines.h, Parametros.h), Comun/Log e include/config.h se pueden usar desde cualquier capa.",
    "Única excepción: el servicio Sistema (tiempo y reinicio) usa directamente HAL_Sistema, porque no hay un dispositivo físico de por medio.",
    "Las bibliotecas de protocolo (HTTPClient, UniversalTelegramBot, ArduinoJson) se usan en Servicios; ESP32-audioI2S, que maneja el periférico I2S y los decodificadores, en el dispositivo Amplificador.",
])
para("Las reglas se comprueban con un script que recorre los #include propios de cada carpeta y falla si alguno "
     "apunta a una capa no permitida. Sobre el código actual informa 50 inclusiones revisadas y ningún error:")
caja(None, ["$ python3 scripts/verificar_capas.py", "Capas correctas: 50 inclusiones propias revisadas."],
     fill="F2F2F2", mono=True)

H("3.3 Capa HAL", 2)
para("Envuelve el núcleo del ESP32 con funciones mínimas. Si se migra a ESP-IDF puro o a otra placa, solo se "
     "reescribe esta capa. Con la salida del DFPlayer y la microSD desaparecen HAL_UART y HAL_SD.")
table(["Módulo", "Funciones", "Envuelve"], [
    ["HAL_Camara", "HAL_Camara_Iniciar, _Sensor, _Capturar, _Liberar", "esp_camera_init, esp_camera_fb_get / fb_return"],
    ["HAL_GPIO", "HAL_GPIO_ConfigurarEntradaPullUp, HAL_GPIO_Leer", "pinMode, digitalRead"],
    ["HAL_WiFi", "HAL_WiFi_Iniciar, _Conectado, _Reconectar, _IP", "WiFi (modo estación)"],
    ["HAL_Sistema", "HAL_Sistema_Millis, _Esperar, _Reiniciar, _HayPSRAM", "millis, delay, ESP.restart, psramFound"],
], [3.2, 7.0, 6.4])

H("3.4 Capa Dispositivos", 2)
para("Cada módulo representa un componente físico y conoce su conexionado a través de Pines.h.")
table(["Módulo", "Funciones", "Detalle"], [
    ["Camara", "Camara_Iniciar, Camara_Capturar, Camara_Liberar",
     "Configura la OV2640 con los pines AI-Thinker; resolución, buffers y su ubicación según haya PSRAM; modo GRAB_LATEST. Ajusta balance de blancos, exposición y ganancia automáticos."],
    ["Amplificador", "Amplificador_Iniciar, _ReproducirUrl, _Detener, _Reproduciendo, _Procesar",
     "MAX98357A con ESP32-audioI2S: pines I2S y volumen (18 de 21). Abre una URL HTTPS, detecta el formato y decodifica por bloques. Reenvía los mensajes de la biblioteca al Log."],
    ["Pulsador", "Pulsador_Iniciar, Pulsador_EstaPresionado", "Entrada con pull-up, activa en nivel bajo, sin antirrebote."],
    ["ModuloWiFi", "ModuloWiFi_Conectar, _Conectado, _Reconectar", "Conecta esperando hasta N intentos de 500 ms e informa la IP por consola."],
], [2.8, 5.2, 8.6])

H("3.5 Capa Servicios", 2)
table(["Servicio", "Usa", "Qué resuelve"], [
    ["Alerta", "Camara, Telegram", "Alerta_Enviar: captura la foto, la envía, libera el buffer y manda las instrucciones."],
    ["Voz", "Amplificador, Sistema", "Voz_Reproducir(url): reproduce y recuerda el enlace. Voz_RepetirUltima: lo vuelve a usar si tiene menos de 55 minutos. Voz_Detener, Voz_Reproduciendo, Voz_Procesar."],
    ["Telegram", "UniversalTelegramBot, HTTPClient, ArduinoJson", "Envío de texto y fotos; lectura de mensajes con getUpdates propio; filtro por CHAT_ID; URL de un archivo (getFile)."],
    ["Timbre", "Pulsador", "Antirrebote por tiempo: acepta una pulsación nueva solo si pasaron más de 500 ms."],
    ["Red", "ModuloWiFi", "Conexión con las credenciales de config.h, consulta de estado y reconexión."],
    ["Sistema", "HAL_Sistema", "Tiempo (millis), esperas y reinicio para la aplicación y los demás servicios."],
], [2.4, 4.4, 9.8])
para("El servicio de audio se llama Voz y no Audio porque ESP32-audioI2S ya define un archivo Audio.h, y los "
     "dos nombres chocaban al compilar. El servicio Telegram define su propio tipo de mensaje, independiente de "
     "la biblioteca del bot:")
caja(None, [
    "typedef enum { TELEGRAM_TEXTO, TELEGRAM_VOZ, TELEGRAM_AUDIO, TELEGRAM_OTRO } Telegram_Tipo;",
    "",
    "typedef struct {",
    "    String        chatId;     // chat que lo envió",
    "    String        remitente;  // nombre de quien lo envió",
    "    Telegram_Tipo tipo;       // clase de mensaje",
    "    String        texto;      // texto del mensaje",
    "    String        archivoId;  // file_id del audio (solo VOZ / AUDIO)",
    "} Telegram_Mensaje;",
], fill="F2F2F2", mono=True)

H("3.6 Capa Aplicación", 2)
para("main.cpp solo incluye servicios. setup() inicia los servicios en orden y reinicia la placa si falla la "
     "cámara o el WiFi; si falla el audio, sigue funcionando sin él. loop() atiende el decodificador en cada "
     "vuelta, atiende el pulsador y consulta Telegram cada 2 s sin bloquear, salvo mientras suena un audio. "
     "Cada mensaje recibido pasa por procesarMensaje(), que delega en atenderTexto() o atenderAudio() según su "
     "tipo. El detalle está en los diagramas de flujo de la sección 4.")

H("3.7 Módulos transversales y convenciones", 2)
table(["Módulo", "Contenido"], [
    ["Configuracion/Pines.h", "Pulsador (IO13), bus I2S (BCLK IO14, LRC IO15, DOUT IO2) y los 16 pines de la cámara OV2640."],
    ["Configuracion/Parametros.h", "Baudios de consola (115200), volumen (18 de 21), validez del enlace de audio (55 min), intentos de WiFi (30), poll de Telegram (2000 ms), límite (5) y timeout (8000 ms) de getUpdates, tamaño del JSON (4096 bytes) y antirrebote (500 ms)."],
    ["Comun/Log", "Log_Iniciar, Log_Print, Log_Println y Log_Printf sobre la consola serie."],
    ["include/config.h", "WIFI_SSID, WIFI_PASSWORD, BOT_TOKEN y CHAT_ID. Está en .gitignore; se parte de config.example.h."],
], [4.6, 12])
bullets([
    "**Nombres:** cada función pública lleva el nombre de su módulo como prefijo (Camara_Capturar, Voz_Reproducir); las variables internas son static y también llevan prefijo (Telegram_Bot, Amplificador_Audio).",
    "**Documentación:** cada .h está comentado en formato Doxygen (@brief, @param, @return, @pre).",
    "**Compilación:** platformio.ini agrega cada carpeta de capa como ruta de inclusión (-Isrc/HAL, -Isrc/Servicios, etc.).",
])

# ── 4 ───────────────────────────────────────────────────────
H("4. Funcionamiento", 1)
H("4.1 Arranque y lazo principal", 2)
para("La Figura 4 muestra setup() y loop(). El lazo no usa esperas bloqueantes: en cada vuelta le da tiempo al "
     "decodificador de audio y compara el tiempo actual con la última pulsación aceptada y con la última "
     "consulta a Telegram. El pulsador tiene prioridad: si suena un audio, lo corta y saca la foto. Mientras "
     "suena un audio no se consulta Telegram, porque cada consulta HTTPS demora y cortaría la reproducción. Si "
     "se pierde el WiFi, intenta reconectar en lugar de consultar.")
figura("fig_flujo_principal", 13.0, "Figura 4. Diagrama de flujo del arranque (setup) y del lazo principal (loop).")
H("4.2 Atención de un mensaje de Telegram", 2)
para("La Figura 5 muestra procesarMensaje(). Primero descarta los mensajes de chats no autorizados; después "
     "distingue entre texto (comando /reproducir o ayuda) y notas de voz o audio. Para estas, pide a la API "
     "getFile el enlace de descarga y empieza a reproducirlo por streaming. Cada error se le informa al usuario "
     "por Telegram.")
figura("fig_flujo_mensajes", 15.0, "Figura 5. Diagrama de flujo de la atención de un mensaje.")
H("4.3 Secuencia de datos", 2)
table(["Paso", "Módulo / función", "Descripción"], [
    ["1", "Timbre_Presionado()", "Detecta IO13 en bajo, con antirrebote de 500 ms"],
    ["2", "Alerta_Enviar() → Camara_Capturar()", "Captura un JPEG en la PSRAM"],
    ["3", "Telegram_EnviarFoto()", "Envía la imagen byte a byte por HTTPS (sendPhotoByBinary)"],
    ["4", "Camara_Liberar()", "Devuelve el buffer al driver de la cámara"],
    ["5", "Telegram_AtenderMensajes()", "Cada 2 s pide hasta 5 mensajes nuevos a getUpdates y los convierte a Telegram_Mensaje"],
    ["6", "procesarMensaje() → atenderAudio()", "Valida el CHAT_ID y toma el file_id de la nota de voz o el audio"],
    ["7", "Telegram_ObtenerUrlArchivo()", "La API getFile convierte el file_id en una URL de descarga"],
    ["8", "Voz_Reproducir() → Amplificador_ReproducirUrl()", "Abre la URL, detecta el formato por el Content-Type y empieza a decodificar"],
    ["9", "Voz_Procesar() en cada vuelta de loop()", "Lee el siguiente bloque, lo decodifica y lo envía por I2S al MAX98357A"],
], [1.2, 6.0, 9.4])

# ── 5 ───────────────────────────────────────────────────────
H("5. Decisiones de diseño", 1)
H("5.1 Arquitectura en capas", 2)
para("Separar el firmware permite cambiar una pieza sin tocar las demás. El cambio de esta versión lo "
     "confirma: reemplazar todo el sistema de audio afectó al dispositivo de audio, a su servicio, a Pines.h y "
     "a una línea de main.cpp, sin tocar la cámara, el WiFi ni el pulsador. El costo es más archivos y algunas "
     "funciones de una línea, aceptable para un proyecto de este tamaño.")
H("5.2 Audio por streaming con MAX98357A", 2)
para("Se evaluaron tres caminos: mantener el DFPlayer y convertir el audio en un servidor intermedio, guardar "
     "el audio en la microSD y decodificarlo desde ahí, o decodificarlo en el ESP32 a medida que llega. Se "
     "eligió el último: no necesita servidor externo, no usa la microSD (cuyos pines chocaban con el pulsador) y "
     "la biblioteca ESP32-audioI2S ya incluye un decodificador Opus. A cambio, el audio depende de que el enlace "
     "de Telegram siga vigente y de que la conexión WiFi sea estable durante la reproducción.")
H("5.3 Lectura propia de getUpdates", 2)
para("UniversalTelegramBot V1.3.0 clasifica cada actualización como \"message\", \"channel_post\", etc., pero "
     "nunca informa que un mensaje trae una nota de voz, por lo que la versión anterior nunca las procesaba. El "
     "servicio Telegram ahora consulta getUpdates directamente y usa un filtro de ArduinoJson que conserva solo "
     "los campos necesarios (update_id, chat, remitente, texto y file_id de voice y audio), lo que limita la "
     "memoria usada. La biblioteca se sigue usando para enviar texto y fotos. Al iniciar se descartan los "
     "mensajes acumulados mientras la placa estaba apagada.")
H("5.4 Envío de la foto con callbacks", 2)
para("sendPhotoByBinary de UniversalTelegramBot no recibe un buffer: pide una función que indique si quedan "
     "datos y otra que devuelva el siguiente byte. El servicio Telegram guarda el puntero y el largo de la foto "
     "en variables static y las expone con Telegram_FotoHayMasDatos() y Telegram_FotoSiguienteByte(). Así la "
     "imagen se envía sin copiarla y el resto del sistema solo ve Telegram_EnviarFoto(datos, largo).")
H("5.5 Polling en lugar de webhooks", 2)
para("La placa no puede recibir conexiones entrantes desde Internet sin una IP pública y redirección de "
     "puertos, por lo que consulta a Telegram cada 2000 ms. Ese intervalo alcanza para una alarma domiciliaria "
     "y respeta los límites de la API. Mientras suena un audio el polling se suspende y los mensajes nuevos se "
     "atienden al terminar.")
H("5.6 Fotos y audios no se guardan en la placa", 2)
para("La foto se captura en la PSRAM, se envía y se libera enseguida; queda solo en el chat de Telegram. El "
     "audio tampoco se guarda: se reproduce desde el enlace de descarga, que Telegram mantiene vigente al menos "
     "una hora. Por eso /reproducir guarda solo el enlace y lo considera válido durante 55 minutos.")
H("5.7 Seguridad básica", 2)
para("Solo se atienden mensajes cuyo chat_id coincide con el CHAT_ID configurado. Las credenciales viven solo "
     "en include/config.h, que está en .gitignore; el repositorio incluye la plantilla config.example.h. Los "
     "registros de error no muestran las URL, porque contienen el token del bot. La conexión HTTPS usa "
     "setInsecure() (no verifica el certificado del servidor), suficiente para un prototipo.")

# ── 6 ───────────────────────────────────────────────────────
H("6. Bibliotecas y dependencias", 1)
table(["Biblioteca", "Versión", "Autor", "Usada en", "Función"], [
    ["UniversalTelegramBot", "V1.3.0", "witnessmenow", "Servicio Telegram", "Envío de mensajes y fotos"],
    ["ArduinoJson", "6.21.3", "Benoit Blanchon", "Servicio Telegram", "Parseo filtrado de getUpdates y getFile"],
    ["ESP32-audioI2S", "3.0.12", "schreibfaul1", "Dispositivo Amplificador", "I2S y decodificadores Opus, MP3, AAC, Vorbis, FLAC"],
    ["HTTPClient / WiFiClientSecure", "Framework", "Espressif / Arduino", "Servicio Telegram", "HTTPS contra la API"],
    ["esp_camera", "Framework", "Espressif", "HAL_Camara", "Driver de la OV2640"],
    ["WiFi", "Framework", "Espressif / Arduino", "HAL_WiFi", "Radio en modo estación"],
], [3.8, 1.9, 2.9, 3.4, 4.6])

# ── 7 ───────────────────────────────────────────────────────
H("7. Estructura del repositorio", 1)
caja(None, [
    "ESP32-CAM-Alarm/",
    "├── include/",
    "│   └── config.example.h     plantilla de credenciales (copiar a config.h)",
    "├── src/",
    "│   ├── Aplicacion/          main.cpp",
    "│   ├── Servicios/           Alerta, Voz, Telegram, Timbre, Red, Sistema",
    "│   ├── Dispositivos/        Camara, Amplificador, Pulsador, ModuloWiFi",
    "│   ├── HAL/                 HAL_Camara, HAL_GPIO, HAL_WiFi, HAL_Sistema",
    "│   ├── Configuracion/       Pines.h, Parametros.h",
    "│   └── Comun/               Log",
    "├── docs/diagramas/          bloques, esquemático, capas y flujos (SVG)",
    "├── scripts/",
    "│   ├── verificar_capas.py   control de dependencias entre capas",
    "│   └── diagramas.py         genera docs/diagramas/",
    "├── platformio.ini",
    "└── README.md",
], fill="F2F2F2", mono=True)

# ── 8 ───────────────────────────────────────────────────────
H("8. Uso de recursos del microcontrolador", 1)
table(["Recurso", "Disponible", "Utilizado", "Porcentaje"], [
    ["RAM (SRAM, estática)", "327.680 bytes", "54.212 bytes", "16,5 %"],
    ["Flash (programa)", "3.145.728 bytes", "1.328.681 bytes", "42,2 %"],
    ["PSRAM", "~4 MB", "Buffers de la foto y del audio", "Variable"],
], [4.6, 3.8, 4.8, 3.4])
para("Cifras de la compilación de la versión 3.0.0 con PlatformIO. Frente a la versión 1.0.0 (15,7 % de RAM y "
     "34,6 % de Flash), la Flash crece por los decodificadores de ESP32-audioI2S. La RAM de la tabla es solo la "
     "estática: el decodificador Opus y la conexión HTTPS del streaming reservan memoria al reproducir, lo que "
     "hay que confirmar en la placa (ver sección 9).")

# ── 9 ───────────────────────────────────────────────────────
H("9. Problemas resueltos y pruebas pendientes", 1)
H("9.1 Limitaciones de la versión 2.0.0 que quedan resueltas", 2)
table(["Limitación", "Cómo se resuelve en la 3.0.0"], [
    ["La microSD en modo de 4 bits ocupaba IO2, IO4, IO12, IO13, IO14 e IO15, los mismos pines del pulsador y de la UART del DFPlayer.",
     "La microSD ya no se monta: IO13 queda para el pulsador e IO14, IO15 e IO2 para el bus I2S."],
    ["El audio se descargaba a la microSD de la ESP32-CAM, pero el DFPlayer lee la de su propia ranura.",
     "No hay DFPlayer: el ESP32 decodifica el audio y lo envía directo al MAX98357A."],
    ["Las notas de voz llegan en OGG/Opus y el DFPlayer solo decodifica MP3, WAV y WMA.",
     "ESP32-audioI2S incluye un decodificador Opus."],
    ["UniversalTelegramBot no informaba las notas de voz, así que nunca se procesaban.",
     "Lectura propia de getUpdates que reconoce voice y audio."],
    ["camera_config_t quedaba con campos sin inicializar.",
     "Se inicializa en cero y se fijan grab_mode y fb_location."],
], [8.3, 8.3])
H("9.2 Pruebas pendientes en la placa", 2)
para("El firmware compila sin errores, pero todavía no se probó en hardware. Antes de dar el prototipo por "
     "terminado conviene verificar:")
caja("1. Decodificación de las notas de voz", [
    "ESP32-audioI2S elige el decodificador según el Content-Type que informa el servidor. Si Telegram sirve las "
    "notas de voz (.oga) como application/octet-stream en lugar de audio/ogg, la biblioteca no las reconocería. "
    "Se detecta en el monitor serie con un mensaje [AUDIO] ContentType ... not supported.",
])
caja("2. Memoria durante la reproducción", [
    "El decodificador Opus y la conexión TLS del streaming conviven con la conexión TLS del bot. Hay que "
    "comprobar que no falte memoria; los mensajes [AUDIO] del monitor serie informan la memoria libre al conectar.",
])
caja("3. Arranque con el amplificador conectado en IO2", [
    "Confirmar que la placa sigue entrando en modo de grabación. Si no lo hace, desconectar DIN mientras se graba.",
])
caja("4. Calidad y continuidad del audio", [
    "Verificar el volumen (AUDIO_VOLUMEN), que no haya cortes con WiFi débil y que el pulsador corte el audio "
    "y saque la foto como se espera.",
])

# ── 10 ──────────────────────────────────────────────────────
H("10. Posibles mejoras futuras", 1)
bullets([
    "Verificar el certificado de api.telegram.org con setCACert() en lugar de setInsecure().",
    "Atender Telegram durante la reproducción usando el segundo núcleo del ESP32 (una tarea de FreeRTOS para el audio).",
    "Servidor web embebido para configurar WiFi y token sin recompilar.",
    "Detección de movimiento con la cámara, como disparador adicional al pulsador.",
    "Varios destinatarios mediante una lista de CHAT_ID en config.h.",
    "Mensajes pregrabados (por ejemplo, \"en un momento lo atienden\") guardados en la Flash y reproducidos al presionar el pulsador.",
    "Ejecutar verificar_capas.py y la compilación en integración continua (GitHub Actions) en cada commit.",
    "Pruebas unitarias de los servicios en la PC (pio test -e native), reemplazando la HAL por dobles de prueba.",
])

# ── 11 ──────────────────────────────────────────────────────
H("11. Puesta en marcha y uso", 1)
for t in [
    "1. Copiar la plantilla: `cp include/config.example.h include/config.h` y completar WIFI_SSID, WIFI_PASSWORD, BOT_TOKEN (de @BotFather, comando /newbot) y CHAT_ID (de @userinfobot).",
    "2. Conectar la ESP32-CAM-MB por USB y grabar: `pio run -t upload`. La placa entra sola en modo de grabación; si no lo hace, mantener presionado el botón IO0 de la MB al comenzar la carga.",
    "3. Ver la consola: `pio device monitor` (115200 bps). Los mensajes [VOZ] y [AUDIO] muestran cada paso de la reproducción.",
    "4. Comprobar las capas después de cada cambio: `python3 scripts/verificar_capas.py`.",
]:
    para(t)
table(["Acción", "Resultado"], [
    ["Presionar el pulsador", "Llega una foto a Telegram con las instrucciones"],
    ["Enviar una nota de voz o un audio", "Se reproduce en el parlante por streaming"],
    ["/reproducir", "Repite el último audio, hasta una hora después de recibido"],
    ["Presionar el pulsador mientras suena un audio", "Corta el audio y saca la foto"],
    ["Cualquier otro texto", "El bot responde con la ayuda"],
], [7, 9.6])
para("Solo se atienden mensajes del CHAT_ID configurado.")

doc.save(OUT)
print(f"Informe generado en {OUT}")
