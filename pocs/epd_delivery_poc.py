#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#
# epd_delivery_poc.py  -  PoC EDUCATIVA del proceso de entrega de imagen a la EPD
# ============================================================================
# Recorre el camino del §12.6 (firmware-architecture.md) sobre el dump
# NO PROVISIONADO, con una clave AES IMAGINARIA, en emulacion Unicorn.
#
#   RF (clase 0x40)        -> [TRANSPORTE AES]  Python (modela el CRYPTO HW)
#   descifrado en el nodo  -> [AES decrypt]     Python, clave imaginaria
#   stream gfx opcode 3    -> framing cabecera 19B + payload (formato del fw)
#   PUERTA DE ACEPTACION   -> [epd_image_load_xor_verify_crc] UNICORN (codigo real)
#   persistencia en slot   -> layout de nv_image_slot_store_new (validado vs slot0)
#   del slot al PNG        -> decodificacion (formato SSD1675B 122x250)
#
# QUE ES REAL (ejecutado del firmware en Unicorn):
#   - crc16_ccitt (0xCA4C): CRC de integridad de la imagen, tal cual lo hace el fw.
#   - epd_image_load_xor_verify_crc (0x47FC): la puerta de aceptacion por CRC.
#     Se demuestra ACEPTA la imagen con CRC correcto y RECHAZA si se altera.
#
# QUE SE MODELA EN PYTHON (y por que):
#   - El AES de transporte: usa el periferico CRYPTO (0x40024000), que Unicorn no
#     emula; se reproduce con AES-128-ECB (el modo que usa el fw) y clave imaginaria.
#   - El plumbing NV/gfx con estado (buffers, mascara de slots, gzip, delta XOR):
#     se usa modo 0 (imagen completa, sin gzip, sin delta) y se ensambla el slot
#     en Python segun el layout que escribe nv_image_slot_store_new.
#
# POR QUE NO ES DESPLEGABLE:
#   Dump NO provisionado + clave IMAGINARIA + sin framing RF real (beacon/poll/
#   sesion) ni transmision. El resultado solo "vale" para un equipo con esta clave
#   imaginaria; no sirve contra unidades de campo. Es material didactico.
#
# USO:  <venv>/bin/python epd_delivery_poc.py
# ============================================================================

import struct
from unicorn import *
from unicorn.arm_const import *
from Crypto.Cipher import AES
from PIL import Image, ImageDraw, ImageFont, ImageOps

BASE = ""
OUT  = "./"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

flash = open(BASE + "flash_original.bin", "rb").read()
rom   = open(BASE + "rom_original.bin", "rb").read()
ram0  = open(BASE + "ram_original.bin", "rb").read()

# -------- clave AES IMAGINARIA (solo demo) --------
FAKE_KEY = bytes.fromhex("0f1e2d3c4b5a69788796a5b4c3d2e1f0")

# -------- geometria del panel (IDB / datasheet) --------
W, H = 122, 250
ROWBYTES = (W + 7) // 8        # 16
PLANE = ROWBYTES * H           # 4000

# -------- direcciones de firmware (IDB) --------
CRC16      = 0xCA4C            # crc16_ccitt(crc, ptr, len) -> r0
EPD_LOAD   = 0x47FC            # epd_image_load_xor_verify_crc(dst, ctx, hdr) -> r0
GPRAM      = 0x11000000        # CACHE/scratch (off_4944=0x11001800 cae aqui)
SCRATCH    = 0x20006000        # region libre para buffers de trabajo
SENTINEL   = 0xFFFFFFF0

# ===========================================================================
# arnes Unicorn para invocar funciones reales del firmware
# ===========================================================================
def fw_call(ea, args, writes=None, retval=True):
    uc = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    def mmap(a, n): uc.mem_map(a, (n + 0xFFF) & ~0xFFF)
    mmap(0, len(flash));        uc.mem_write(0, flash)
    mmap(0x10000000, len(rom)); uc.mem_write(0x10000000, rom)
    mmap(GPRAM, 0x2000)
    mmap(0x20000000, len(ram0)); uc.mem_write(0x20000000, ram0)
    mmap(SCRATCH, 0x4000)
    for addr, data in (writes or {}).items():
        uc.mem_write(addr, data)
    uc.reg_write(UC_ARM_REG_SP, 0x20004C00)
    uc.reg_write(UC_ARM_REG_LR, SENTINEL)
    for i, v in enumerate(args):
        uc.reg_write([UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3][i], v)
    def hk(uc, a, s, u):
        if a == SENTINEL: uc.emu_stop()
    uc.hook_add(UC_HOOK_CODE, hk)
    try:
        uc.emu_start(ea | 1, SENTINEL & ~1, count=3_000_000)
    except UcError as e:
        print("   [UcError]", e, "pc=%#x" % uc.reg_read(UC_ARM_REG_PC))
    r0 = uc.reg_read(UC_ARM_REG_R0) & 0xFFFFFFFF if retval else None
    return r0, uc

def fw_crc16(data, init=0):
    _, _ = None, None
    r0, _ = fw_call(CRC16, [init, SCRATCH, len(data)], writes={SCRATCH: data})
    return r0 & 0xFFFF

# ===========================================================================
# render "Hola mundo" -> plano BW (igual formato que slot0, validado)
# ===========================================================================
def render_plane(text_lines):
    cw, ch = H, W                      # 250 x 122 (lectura)
    canvas = Image.new("1", (cw, ch), 1)
    d = ImageDraw.Draw(canvas)
    def fit():
        for size in range(ch, 8, -2):
            fnt = ImageFont.truetype(FONT, size)
            ws, th = [], 0
            for ln in text_lines:
                b = d.textbbox((0, 0), ln, font=fnt); ws.append(b[2]-b[0]); th += b[3]-b[1]
            if max(ws) <= cw-6 and th <= ch-6: return fnt
        return ImageFont.truetype(FONT, 10)
    fnt = fit()
    hs = [d.textbbox((0,0),ln,font=fnt)[3]-d.textbbox((0,0),ln,font=fnt)[1] for ln in text_lines]
    y = (ch - (sum(hs)+6*(len(text_lines)-1))) // 2
    for ln, hh in zip(text_lines, hs):
        b = d.textbbox((0,0),ln,font=fnt)
        d.text(((cw-(b[2]-b[0]))//2 - b[0], y - b[1]), ln, font=fnt, fill=0)
        y += hh + 6
    panel = ImageOps.flip(canvas).rotate(-90, expand=True)   # -> 122x250, convencion de barrido del panel
    px = panel.load()
    plane = bytearray(PLANE)
    for yy in range(H):
        for xx in range(W):
            if px[xx, yy]:
                plane[yy*ROWBYTES + (xx>>3)] |= (1 << (7-(xx&7)))
    return bytes(plane), canvas

def plane_to_png(plane, path):
    im = Image.new("1", (W, H), 1); p = im.load()
    for y in range(H):
        for x in range(W):
            p[x, y] = (plane[y*ROWBYTES+(x>>3)] >> (7-(x&7))) & 1
    ImageOps.flip(im.rotate(90, expand=True)).resize((H*3, W*3), Image.NEAREST).save(path)

# ===========================================================================
def main():
    print("=" * 76)
    print("PoC educativa: entrega de imagen a la EPD (proceso §12.6)")
    print("dump NO provisionado | clave AES IMAGINARIA:", FAKE_KEY.hex())
    print("=" * 76)

    # [1] imagen a entregar
    plane, preview = render_plane(["Hola", "mundo"])
    preview.resize((H*2, W*2)).save(OUT + "delivery_preview.png")
    print("\n[1] Imagen 'Hola mundo' -> plano BW %dx%d (%d B). %sdelivery_preview.png"
          % (W, H, len(plane), OUT))

    # [2] CRC16 de integridad con la funcion REAL del firmware
    crc = fw_crc16(plane, 0)
    print("[2] crc16_ccitt REAL del firmware sobre el plano = %#06x" % crc)

    # [3] stream gfx opcode 3 (modo 0, sin gzip). Cabecera RX de 19 B:
    #     [0]=opcode(3) [5]=slot [7]=flags(mode0,no-gzip) [9]=delta(0)
    #     [11:13]=crc16(plano) [13:17]=len [17:19]=crc_gzip(no usado)
    SLOT = 0
    hdr = bytearray(19)
    hdr[0]  = 3
    struct.pack_into("<I", hdr, 1, PLANE + 19)     # tamaño consumido (informativo)
    hdr[5]  = SLOT                                   # slot/tipo -> ctx[0]
    hdr[6]  = 0
    hdr[7]  = 0x00                                   # low nibble=mode 0, bit4=gzip 0
    hdr[9]  = 0x00                                   # delta off
    struct.pack_into("<H", hdr, 11, crc)             # CRC que la puerta compara
    struct.pack_into("<I", hdr, 13, PLANE)           # len del payload
    stream = bytes(hdr) + plane
    print("[3] Stream gfx opcode-3 montado: 19 B cabecera + %d B payload = %d B"
          % (PLANE, len(stream)))

    # [4] TRANSPORTE: AES-128-ECB con la clave imaginaria (lo que viaja por RF, clase 0x40)
    pad = (-len(stream)) % 16
    ct = AES.new(FAKE_KEY, AES.MODE_ECB).encrypt(stream + b"\x00"*pad)
    print("[4] Transporte AES-128-ECB (clave imaginaria). ciphertext[:32]=%s..." % ct[:32].hex())

    # [5] RECEPCION en el nodo: descifra con la MISMA clave (modela el CRYPTO HW)
    rx = AES.new(FAKE_KEY, AES.MODE_ECB).decrypt(ct)[:len(stream)]
    assert rx == stream
    rx_hdr, rx_plane = rx[:19], rx[19:19+PLANE]
    print("[5] Descifrado en el nodo OK (clave imaginaria) -> stream recuperado")

    # [6] PUERTA DE ACEPTACION: codigo REAL del firmware en Unicorn
    #     epd_image_load_xor_verify_crc(dst=plano, ctx=entrada_slot, hdr=cabecera)
    #     Nota: este panel es EPD_type=2 (rojo-capaz). Para imagen COMPLETA (modo 0)
    #     el fw GUARDA el CRC (no lo compara) -> acepta cualquier plano; la
    #     verificacion por CRC solo aplica a deltas o a paneles type-1.
    EPD_TYPE_ADDR = 0x200000C8 + 7          # EPD_Screen_config.EPD_type
    CTX_A, HDR_A, PL_A = SCRATCH, SCRATCH + 0x40, SCRATCH + 0x100
    def accept(plane_bytes, epd_type=None):
        w = {CTX_A: b"\x00"*10, HDR_A: rx_hdr, PL_A: plane_bytes}
        if epd_type is not None:
            w[EPD_TYPE_ADDR] = bytes([epd_type])
        r0, _ = fw_call(EPD_LOAD, [PL_A, CTX_A, HDR_A], writes=w)
        return r0
    real_type = ram0[EPD_TYPE_ADDR - 0x20000000]
    print("[6] Puerta REAL epd_image_load_xor_verify_crc (panel EPD_type=%d):" % real_type)
    print("    imagen completa -> %s  (type=2, modo 0: CRC se GUARDA, no se compara)"
          % ("ACEPTA (1)" if accept(rx_plane) == 1 else "?"))
    bad = bytearray(rx_plane); bad[2000] ^= 0xFF
    print("    plano alterado  -> %s  (no hay rechazo por CRC en imagen completa type-2)"
          % ("ACEPTA (1)" if accept(bytes(bad)) == 1 else "RECHAZA (0)"))
    print("    [ilustracion de la rama de verificacion, forzando EPD_type=1 en RAM emulada]")
    print("      CRC correcto -> %s" % ("ACEPTA (1)" if accept(rx_plane, 1) == 1 else "?"))
    print("      CRC alterado -> %s" % ("RECHAZA (0)" if accept(bytes(bad), 1) == 0 else "?"))

    # [7] PERSISTENCIA: layout que escribe nv_image_slot_store_new (EPD_type 1: hdr 6B + plano)
    slot_hdr = bytes([0x01, SLOT, crc & 0xFF, crc >> 8, 0x02, 0x00])  # type,buf,crc16,state,mode
    slot = slot_hdr + rx_plane
    open(OUT + "delivery_slot.bin", "wb").write(slot)
    print("[7] Slot ensamblado (layout nv_image_slot_store_new): %d B -> delivery_slot.bin" % len(slot))

    # [8] del slot al PNG (prueba que la imagen entregada es 'Hola mundo')
    plane_to_png(slot[6:6+PLANE], OUT + "delivery_result.png")
    print("[8] Slot decodificado a PNG: %sdelivery_result.png" % OUT)

    print("\n" + "=" * 76)
    print("Proceso recorrido: AES transporte (clave imaginaria) -> descifrado ->")
    print("puerta de aceptacion REAL -> slot -> pixeles. En este panel (type=2) una")
    print("imagen COMPLETA ni se verifica por CRC (se guarda); el unico cerrojo es la")
    print("clave de transporte + framing gfx, y NO hay firma. En no-provisionado esa")
    print("clave es el valor por defecto 0xFF (conocido).")
    print("No desplegable: clave imaginaria, dump sin aprovisionar, sin TX real.")
    print("=" * 76)

if __name__ == "__main__":
    main()
