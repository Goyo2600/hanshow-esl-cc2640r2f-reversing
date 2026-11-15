#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#
# rf_commands_poc.py  -  PoC EDUCATIVA: espacio de comandos RF de la ESL
# ============================================================================
# Referencia DINAMICA del protocolo RF: ejecuta en Unicorn los clasificadores
# REALES del firmware para mostrar como enruta cada tipo de trama (beacon /
# sesion / bloque de imagen) a su handler, y anota plantillas de trama.
#
# QUE ES REAL (ejecutado del firmware en Unicorn):
#   - app_bcn_type_to_handler_idx  (0xB12A): beacon  pkt[0]&0xE0 -> handler idx
#   - app_cmd_type_to_handler_idx  (0xB7B8): sesion  pkt[0]&0xE0 -> handler idx
#   - app_image_blk_type_to_handler_idx (0xDB0C): estado 20 OTA -> handler idx
#   Las tablas de rutas salen de EJECUTAR el binario, no de copiarlas.
#
# QUE NO HACE:
#   No transmite, no hace el handshake RF (beacon->poll->sesion) con timing, no
#   genera tramas validas de campo. Las "plantillas" son estructura anotada; las
#   clases AES usan una clave IMAGINARIA. Dump NO provisionado. Es didactico.
#
# USO:  <venv>/bin/python rf_commands_poc.py
# ============================================================================

from unicorn import *
from unicorn.arm_const import *
from Crypto.Cipher import AES

BASE = ""
flash = open(BASE + "flash_original.bin", "rb").read()
rom   = open(BASE + "rom_original.bin", "rb").read()
ram0  = open(BASE + "ram_original.bin", "rb").read()

FAKE_KEY = bytes.fromhex("0f1e2d3c4b5a69788796a5b4c3d2e1f0")   # imaginaria

BCN_CLS   = 0xB12A    # app_bcn_type_to_handler_idx(out, hdr_byte)
CMD_CLS   = 0xB7B8    # app_cmd_type_to_handler_idx(out, pkt, a3, a4) -> r0=idx
IMG_CLS   = 0xDB0C    # app_image_blk_type_to_handler_idx(out, pkt)
SCRATCH   = 0x20006000
SENTINEL  = 0xFFFFFFF0

# idx de g_proto_handler_table (0x7CC) -> (nombre, descripcion)
HANDLERS = {
 0:("app_bcn_h20_slot_cmd",          "beacon: comando de slot"),
 1:("app_bcn_h40_wake_poll_delayed", "beacon: despertar + poll diferido"),
 2:("app_bcn_h60_poll_now",          "beacon: poll inmediato"),
 3:("app_bcn_h80_nop",               "beacon: nop"),
 4:("app_bcn_hC0_ota_wake_wait",     "beacon: despertar OTA y esperar"),
 5:("app_bcn_hE0_nop",               "beacon: nop"),
 6:("app_bcn_h00_set_timing_cfg",    "beacon: fija timing / cfg"),
 7:("app_bcn_hA0_scan_wait",         "beacon: scan / espera"),
 8:("app_proto_h_invalid",           "handler invalido"),
 9:("app_cmd_h00_cfg11_set_chan0",   "sesion: cfg11 / set canal 0"),
 10:("app_cmd_hA0_msg26_post_ev400", "sesion: mensaje 26B -> evt 0x400"),
 11:("app_cmd_h40_data_chunk_store", "sesion: *** CHUNK DE IMAGEN EPD *** -> evt 0x40"),
 12:("app_cmd_h20_image_block_first","sesion: primer bloque de imagen OTA"),
 13:("app_cmd_h40_post_ev20",        "sesion: 0x40 -> evt 0x20 (fin OTA)"),
 14:("app_cmd_h40_slot_match",       "sesion: 0x40 match de slot"),
 15:("app_cmd_h60_query_resp",       "sesion: query -> respuesta"),
 16:("app_cmd_h20_image_block_store","estado 21: almacena bloque OTA en 0xF000"),
 17:("app_cmd_h80_params",           "sesion: parametros"),
 18:("j_app_proto_fallback_state_reset","fallback / reset de estado"),
}

# clases de sesion que viajan EN CLARO (resto -> AES-128), segun la FSM (estado 17)
CLEARTEXT = {0x60, 0x80, 0xE0}

# ---------------------------------------------------------------------------
def fw_call(ea, args, writes=None):
    uc = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    def mmap(a, n): uc.mem_map(a, (n + 0xFFF) & ~0xFFF)
    mmap(0, len(flash));         uc.mem_write(0, flash)
    mmap(0x10000000, len(rom));  uc.mem_write(0x10000000, rom)
    mmap(0x11000000, 0x2000)
    mmap(0x20000000, len(ram0)); uc.mem_write(0x20000000, ram0)
    mmap(SCRATCH, 0x1000)
    for a, d in (writes or {}).items(): uc.mem_write(a, d)
    uc.reg_write(UC_ARM_REG_SP, 0x20004C00)
    uc.reg_write(UC_ARM_REG_LR, SENTINEL)
    for i, v in enumerate(args):
        uc.reg_write([UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3][i], v)
    uc.hook_add(UC_HOOK_CODE, lambda uc,a,s,u: uc.emu_stop() if a == SENTINEL else None)
    try: uc.emu_start(ea | 1, SENTINEL & ~1, count=500_000)
    except UcError: pass
    return uc

CRC16 = 0xCA4C   # crc16_ccitt(crc, ptr, len) -> r0
def fw_crc16(data, init=0):
    uc = fw_call(CRC16, [init, SCRATCH, len(data)], writes={SCRATCH: data})
    return uc.reg_read(UC_ARM_REG_R0) & 0xFFFF

def beacon_idx(type_byte):
    uc = fw_call(BCN_CLS, [SCRATCH, type_byte], writes={SCRATCH: b"\x00"})
    return uc.mem_read(SCRATCH, 1)[0]

def session_idx(class_byte):
    pkt = bytes([class_byte]) + b"\x00"*25
    uc = fw_call(CMD_CLS, [SCRATCH, SCRATCH+0x10, 0, 0], writes={SCRATCH: b"\x00", SCRATCH+0x10: pkt})
    return uc.reg_read(UC_ARM_REG_R0) & 0xFF

def image_idx(class_byte):
    uc = fw_call(IMG_CLS, [SCRATCH, SCRATCH+0x10], writes={SCRATCH: b"\x00", SCRATCH+0x10: bytes([class_byte])})
    return uc.mem_read(SCRATCH, 1)[0]

# ---------------------------------------------------------------------------
def table(title, pairs, enc=False):
    print("\n" + title)
    print("  clase  handler_idx  cifrado  funcion / descripcion")
    print("  " + "-"*72)
    for cls, idx in pairs:
        name, desc = HANDLERS.get(idx, ("?", "?"))
        encs = ("CLARO" if cls in CLEARTEXT else "AES-128") if enc else "-"
        print("  0x%02X   %-11s  %-7s  %s — %s" % (cls, str(idx), encs, name, desc))

def main():
    print("=" * 80)
    print("PoC educativa: espacio de comandos RF de la ESL (rutas verificadas en Unicorn)")
    print("dump NO provisionado | clave AES imaginaria:", FAKE_KEY.hex())
    print("=" * 80)

    # --- A) BEACON (trama de 6 B, en claro) ---
    bcn = [(c, beacon_idx(c)) for c in range(0x00, 0x100, 0x20)]
    table("A) BEACON — trama 6 B, clase = pkt[0] & 0xE0  (en claro)", bcn)

    # --- B) COMANDO DE SESION (trama de 26 B) ---
    ses = [(c, session_idx(c)) for c in range(0x00, 0x100, 0x20)]
    table("B) SESION — trama 26 B, clase = pkt[0] & 0xE0  (AES salvo 0x60/0x80/0xE0)",
          ses, enc=True)
    print("     nota: clase 0x40 reparte por subtipo (pkt[0]&0x1F, pkt[3]&0xF):")
    print("           -> 11 (chunk de imagen EPD) / 13 (fin OTA) / 14 (match de slot)")

    # --- C) BLOQUE DE IMAGEN OTA (estado 20) ---
    img = [(c, image_idx(c)) for c in (0x20, 0x40)]
    table("C) BLOQUE OTA — estado 20, solo clase 0x20 valida", img)

    # --- D) PLANTILLAS DE TRAMA (estructura anotada; NO transmisibles) ---
    print("\n" + "D) PLANTILLAS DE TRAMA (estructura; relleno 0 para ilustrar)")
    print("  " + "-"*72)

    def hexdump(b): return " ".join("%02X" % x for x in b)

    # Beacon 'poll inmediato' (clase 0x60) - 6B en claro
    beacon = bytes([0x60, 0x00, 0x00, 0x00, 0x00, 0x00])
    print("  Beacon poll-now (clase 0x60, 6B, CLARO):")
    print("    %s   [0]=clase | [1..4]=payload beacon | [5]=~crc" % hexdump(beacon))

    # Sesion params (clase 0x80) - 26B en claro
    params = bytes([0x80]) + b"\x00"*23 + b"\xAB\xCD"
    print("  Sesion params (clase 0x80, 26B, CLARO):")
    print("    %s" % hexdump(params[:13]))
    print("    %s" % hexdump(params[13:]))
    print("    [0]=clase | [1..23]=parametros | [24..25]=CRC16")

    # Sesion imagen EPD (clase 0x40) - 26B, bloque de 16B cifrado con clave imaginaria
    plain16 = bytes(range(16))                       # 16B de ejemplo (chunk de imagen)
    enc16 = AES.new(FAKE_KEY, AES.MODE_ECB).encrypt(plain16)
    epd = bytes([0x40, 0x00, 0x00, 0x00]) + enc16 + b"\x00\x00" + b"\xAB\xCD"
    print("  Sesion imagen EPD (clase 0x40, 26B, AES-128):")
    print("    %s" % hexdump(epd[:13]))
    print("    %s" % hexdump(epd[13:]))
    print("    [0]=clase+subtipo | [1..3]=idx/flags | [4..19]=BLOQUE AES-128 | ... | [24..25]=CRC16")
    print("    (bloque cifrado con clave IMAGINARIA; el nodo lo descifra con su clave)")

    # Bloque OTA (clase 0x20) - 26B, AES
    ota = bytes([0x20, 0x00]) + AES.new(FAKE_KEY, AES.MODE_ECB).encrypt(bytes(16)) + b"\x00"*6 + b"\xAB\xCD"
    print("  Bloque firmware OTA (clase 0x20, 26B, AES-128):")
    print("    %s" % hexdump(ota[:13]))
    print("    %s" % hexdump(ota[13:]))
    print("    [0]=clase | [2..17]=BLOQUE AES-128 (20B de imagen por bloque) | [24..25]=CRC16")

    # --- E) EL GATE DE CLAVE EN VIVO ---------------------------------------
    # El AES de sesion usa app_aes_block16_session_by_keysel -> periferico CRYPTO
    # (0x40024000), que Unicorn no emula; se modela con AES-128-ECB en Python.
    # PERO la validacion de integridad posterior (crc16_ccitt) SI se ejecuta del
    # firmware: demuestra que solo la clave correcta produce un bloque cuyo CRC
    # cuadra, mientras una clave distinta descifra basura y el CRC real falla.
    print("\n" + "E) GATE DE CLAVE (AES Python + crc16_ccitt REAL del firmware)")
    print("  " + "-"*72)
    data = b"EPD-CHUNK-DEMO"                      # 14 B de payload
    crc0 = fw_crc16(data, 0)
    block = data + bytes([crc0 & 0xFF, crc0 >> 8]) # 16 B: 14 data + 2 crc
    enc = AES.new(FAKE_KEY, AES.MODE_ECB).encrypt(block)
    print("  bloque en claro  : %s  (crc16 real=%#06x)" % (" ".join("%02X"%b for b in block), crc0))
    print("  cifrado (clave OK): %s" % " ".join("%02X"%b for b in enc))
    WRONG_KEY = bytes(16)                          # clave distinta (todo 0x00)
    for label, key in [("clave CORRECTA (imaginaria)", FAKE_KEY), ("clave INCORRECTA", WRONG_KEY)]:
        dec = AES.new(key, AES.MODE_ECB).decrypt(enc)
        d, c = dec[:14], dec[14] | dec[15] << 8
        ok = (fw_crc16(d, 0) == c)
        print("  descifrar con %-28s -> crc %s -> %s"
              % (label, "cuadra" if ok else "falla ", "ACEPTA (dispatch)" if ok else "RECHAZA (status 102)"))
    print("  => solo quien conoce la clave de transporte produce tramas aceptadas.")
    print("     (en no-provisionado esa clave es el valor por defecto 0xFF, conocido.)")

    print("\n" + "=" * 80)
    print("Rutas de A/B/C verificadas EJECUTANDO los clasificadores del firmware.")
    print("La imagen EPD entra por clase 0x40 (handler 11); el firmware OTA por 0x20.")
    print("Clases 0x60/0x80/0xE0 van en claro; el resto exige la clave de transporte")
    print("(en no-provisionado, valor por defecto 0xFF). NO hay firma en ningun comando.")
    print("Plantillas ilustrativas: sin CRC/subtipos reales, clave imaginaria, sin TX.")
    print("=" * 80)

if __name__ == "__main__":
    main()
