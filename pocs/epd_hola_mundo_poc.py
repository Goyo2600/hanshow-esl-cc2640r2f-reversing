#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#
# epd_hola_mundo_poc.py  -  PoC del PIPELINE DE DISPLAY de la ESL
# ============================================================================
# QUE HACE
#   1) Decodifica la imagen REAL almacenada en el slot de display del dump
#      (slot 0, flash 0xF000) con el formato del firmware (SSD1675B, 122x250,
#      1 bpp, 16 B/fila) -> PNG. Esto VALIDA el formato con datos reales: la
#      etiqueta se ve correctamente (producto, codigo de barras, precio).
#   2) Renderiza "Hola mundo" a pantalla completa EN ESE MISMO FORMATO nativo
#      -> PNG de previsualizacion + buffer del plano + bytes del slot.
#   3) Round-trip: vuelve a decodificar el plano que generamos, para probar
#      que el empaquetado es correcto.
#
# ALCANCE / LIMITES  (importante)
#   Esto produce el CONTENIDO de display (un bitmap en el formato del panel) y
#   lo visualiza. NO es una imagen desplegable:
#     - No se cifra con ninguna clave de transporte (ni real ni ficticia).
#     - No se empaqueta en la sesion RF tipo 0x40 / opcodes gfx que la entrega.
#     - No se transmite a ningun dispositivo.
#   Cambiar la pantalla de una ESL real requiere la clave de transporte real y
#   la entrega por RF; ese end-to-end se reserva a la demostracion controlada
#   ante el fabricante (bajo divulgacion coordinada), no a este PoC.
#
# USO
#   <venv>/bin/python epd_hola_mundo_poc.py
#   (requiere Pillow; salidas PNG/BIN en el scratchpad)
# ============================================================================

import struct, os
from PIL import Image, ImageDraw, ImageFont

BASE = ""
OUT  = "./"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# --- geometria del panel (del IDB / datasheet DEPG0213, SSD1675B) ---
W, H      = 122, 250          # columnas x filas (resolucion FIJA)
ROWBYTES  = (W + 7) // 8      # 16 bytes/fila (122 bits + 6 de padding)
PLANE     = ROWBYTES * H      # 4000 B por plano
SLOT0     = 0xF000            # slot de display 0 en flash
HDR_LEN   = 6                 # img_slot_hdr_t: type,buf,crc16(2),state,mode

def crc16_ccitt(data, crc=0):
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if (crc & 0x8000) else (crc << 1) & 0xFFFF
    return crc

# ---------------------------------------------------------------------------
# empaquetado <-> imagen. Convencion del firmware (validada con slot0):
#   bit almacenado 1 = blanco, 0 = negro. MSB-first dentro de cada byte.
# ---------------------------------------------------------------------------
def plane_to_image(plane):
    img = Image.new("1", (W, H), 1)
    px = img.load()
    for y in range(H):
        for x in range(W):
            bit = (plane[y * ROWBYTES + (x >> 3)] >> (7 - (x & 7))) & 1
            px[x, y] = bit
    return img

def image_to_plane(img):   # img en modo "1", tamaño WxH
    px = img.load()
    out = bytearray(PLANE)
    for y in range(H):
        for x in range(W):
            if px[x, y]:                       # blanco -> bit 1
                out[y * ROWBYTES + (x >> 3)] |= (1 << (7 - (x & 7)))
    return bytes(out)

# ---------------------------------------------------------------------------
def step1_validate_real_slot():
    flash = open(BASE + "flash_original.bin", "rb").read()
    hdr = flash[SLOT0:SLOT0 + HDR_LEN]
    plane = flash[SLOT0 + HDR_LEN: SLOT0 + HDR_LEN + PLANE]
    print("[1] Slot 0 real (0xF000): type=%d buf=%d crc16=%#06x state=%d mode=%d"
          % (hdr[0], hdr[1], hdr[2] | hdr[3] << 8, hdr[4], hdr[5]))
    img = plane_to_image(plane)
    # orientacion de lectura: la etiqueta se guarda girada 90°
    img.rotate(-90, expand=True).resize((H * 2, W * 2)).save(OUT + "real_slot0.png")
    print("    -> %sreal_slot0.png (etiqueta real; valida el formato)" % OUT)

# ---------------------------------------------------------------------------
def step2_render_hola_mundo():
    # lienzo en orientacion de LECTURA (apaisado 250x122), luego se gira al panel
    cw, ch = H, W                         # 250 x 122
    canvas = Image.new("1", (cw, ch), 1)  # fondo blanco
    d = ImageDraw.Draw(canvas)
    lines = ["Hola", "mundo"]

    # ajusta el tamaño de fuente para llenar la pantalla
    def fit():
        for size in range(ch, 8, -2):
            fnt = ImageFont.truetype(FONT, size)
            widths, total_h = [], 0
            for ln in lines:
                b = d.textbbox((0, 0), ln, font=fnt)
                widths.append(b[2] - b[0]); total_h += (b[3] - b[1])
            if max(widths) <= cw - 6 and total_h <= ch - 6:
                return fnt
        return ImageFont.truetype(FONT, 10)

    fnt = fit()
    # dibuja centrado, dos lineas
    ys, gaps = [], 6
    heights = [d.textbbox((0, 0), ln, font=fnt)[3] - d.textbbox((0, 0), ln, font=fnt)[1] for ln in lines]
    total = sum(heights) + gaps * (len(lines) - 1)
    y = (ch - total) // 2
    for ln, hh in zip(lines, heights):
        b = d.textbbox((0, 0), ln, font=fnt)
        x = (cw - (b[2] - b[0])) // 2 - b[0]
        d.text((x, y - b[1]), ln, font=fnt, fill=0)   # negro
        y += hh + gaps

    canvas.resize((cw * 2, ch * 2)).save(OUT + "hola_mundo_preview.png")
    print("[2] 'Hola mundo' renderizado a pantalla completa (fuente %dpx)" % fnt.size)
    print("    -> %shola_mundo_preview.png (orientacion de lectura)" % OUT)

    # gira a orientacion de panel (122x250) y empaqueta
    panel = canvas.rotate(90, expand=True)     # -> 122 x 250
    assert panel.size == (W, H), panel.size
    plane = image_to_plane(panel)

    # round-trip de verificacion
    back = plane_to_image(plane)
    ok = (back.tobytes() == panel.tobytes())
    back.rotate(-90, expand=True).resize((H * 2, W * 2)).save(OUT + "hola_mundo_roundtrip.png")
    print("    round-trip empaquetado->decodificado: %s" % ("OK" if ok else "MISMATCH"))

    # construye bytes del slot (type=1 BW, como slot0). CRC = crc16_ccitt del plano
    crc = crc16_ccitt(plane)
    hdr = bytes([0x01, 0x00, crc & 0xFF, crc >> 8, 0x02, 0x01])   # type,buf,crc16,state,mode
    slot = hdr + plane
    open(OUT + "hola_mundo_slot.bin", "wb").write(slot)
    print("    -> %shola_mundo_slot.bin (%d B: 6 hdr + %d plano BW)" % (OUT, len(slot), PLANE))
    print("       header: type=1 buf=0 crc16=%#06x(plano) state=2 mode=1" % crc)
    print("    NOTA: el crc16 guardado en el slot real cubre el payload RX (no el")
    print("          plano); aqui no se pasa por la via RF, por eso no se reproduce.")

# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("=" * 74)
    print("PoC pipeline de display ESL (SSD1675B 122x250) — contenido 'Hola mundo'")
    print("=" * 74)
    step1_validate_real_slot()
    print()
    step2_render_hola_mundo()
    print("\n" + "=" * 74)
    print("Genera el CONTENIDO de pantalla y lo valida contra el formato real.")
    print("NO cifra, NO empaqueta para RF, NO entrega: no es desplegable contra")
    print("hardware. El cambio sobre una ESL real queda para la demo controlada")
    print("ante el fabricante (clave real + entrega RF), bajo divulgacion coordinada.")
    print("=" * 74)
