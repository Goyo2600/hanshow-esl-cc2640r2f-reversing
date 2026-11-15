#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#
# rf_to_epd_poc.py  -  PoC EDUCATIVA: camino RF -> actualizacion de imagen EPD
# ============================================================================
# Cubre el tramo que faltaba: la RECEPCION por RF a traves de la MAQUINA DE
# ESTADOS REAL del protocolo (app_proto_state_machine, 0x1330) hasta disparar
# la actualizacion de imagen (evento 0x40), y luego la materializacion del
# pixel. Todo emulado en Unicorn, dump NO provisionado, clave AES imaginaria.
#
#   FASE 1 (RF, FSM real):
#     estado 17 -> rf_rx_session_pkt_26b [stub: inyecta trama clase 0x40]
#               -> gate de clase (0x40 => AES) -> app_aes_block16_session_by_keysel
#                  [stub: exito, modela descifrado con clave imaginaria]
#               -> app_proto_block_validate_crc [stub: ok]
#               -> app_cmd_type_to_handler_idx [REAL] => handler 11
#               -> estado 18 despacha g_proto_handler_table[11]
#                  = app_cmd_h40_data_chunk_store [stub: acumula y postearia evt 0x40]
#
#   FASE 2 (imagen, codigo real de aceptacion):
#     evt 0x40 -> (interprete gfx, §12.6) -> puerta epd_image_load_xor_verify_crc
#                 [REAL] -> slot -> PNG "Hola mundo"
#
# QUE ES REAL: la FSM app_proto_state_machine, el clasificador
#   app_cmd_type_to_handler_idx (+ subtipo), crc16_ccitt y la puerta
#   epd_image_load_xor_verify_crc. Se EJECUTAN del binario.
# QUE SE STUBEA / MODELA: rf_rx (inyeccion de trama), el AES (periferico CRYPTO
#   HW no emulable; se da por descifrado con clave imaginaria), el CRC de trama,
#   y el cuerpo de app_cmd_h40_data_chunk_store (acumulacion NV con estado).
#
# NO desplegable: emulacion, dump sin aprovisionar, clave imaginaria. NO modula
# ni transmite nada; es una herramienta de ANALISIS, no de emision.
#
# ENCUADRE REAL (reversado a byte, 2026-11-13): la trama inyectada y el troceo en
# chunks usan ahora el layout exacto del firmware (ver build_chunk_frame /
# build_gfx_opcode3_buffer y §12.5/§12.6 de firmware-architecture.md):
#   * chunk 0x3CAC: [0]=0x40|subtipo [1..2]=idx(LE,flag<<14) [4..24)=20B datos
#   * sesion: [8..24) = bloque AES-128-ECB; CRC16 salado con g_node_radio_ids+7
#   * gfx: record opcode-3 (cab.19B + plano) + terminador 0x76
#
# USO:  ./.venv/bin/python rf_to_epd_poc.py
# ============================================================================

import struct
from unicorn import *
from unicorn.arm_const import *
from PIL import Image, ImageDraw, ImageFont, ImageOps

BASE = ""
OUT  = "./"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

flash = open(BASE + "flash_original.bin", "rb").read()
rom   = open(BASE + "rom_original.bin", "rb").read()
ram0  = open(BASE + "ram_original.bin", "rb").read()

# -------- direcciones (IDB) --------
FSM        = 0x1330     # app_proto_state_machine(ctx)
RF_RX      = 0xAE44     # rf_rx_session_pkt_26b(ctx, dst) -> 0 ok
MODE_VAL   = 0xAA44     # app_mode_combo_validate_hard(v) -> 1 ok
AES        = 0x9954     # app_aes_block16_session_by_keysel(...) -> !=0 ok
CRC_VAL    = 0xC68C     # app_proto_block_validate_crc(dst) -> 1 ok
CLS_CMD    = 0xB7B8     # app_cmd_type_to_handler_idx (REAL)
H40        = 0x3CAC     # app_cmd_h40_data_chunk_store (handler 11)
WAKE       = 0xC78C     # app_proto_set_wake_mode (noop)
EVTPOST    = 0xDF50     # Event_post thunk
CTX        = 0x20002C0B # g_proto_ctx ; state en +3 = 0x20002C0E
HTABLE     = 0x7CC      # g_proto_handler_table
# back-half
CRC16      = 0xCA4C
EPD_LOAD   = 0x47FC
SENTINEL   = 0xFFFFFFF0
SCRATCH    = 0x20006000

# -------- panel --------
W, H = 122, 250
ROWBYTES = (W + 7) // 8
PLANE = ROWBYTES * H
FAKE_KEY = "0f1e2d3c4b5a69788796a5b4c3d2e1f0"   # imaginaria (ref; el AES va stubbeado)

# ---------------------------------------------------------------------------
# ENCUADRE DE TRAMA REAL (reversado a byte del firmware, 2026-11-13)
#   app_cmd_h40_data_chunk_store 0x3CAC | FSM 0x1556 | check_crcs 0xB52E
# Esto es solo para CONSTRUIR la trama que se inyecta en la FSM emulada; NO se
# modula ni se transmite nada (este PoC es de analisis, no de emision).
# ---------------------------------------------------------------------------
NODE_IDS = 0x200029E8     # g_node_radio_ids (en RAM)
AES_OFF, AES_LEN = 8, 16  # la puerta AES (estado 17) descifra [8..24): 1 bloque AES-128-ECB
CHUNK_DATA_OFF = 4        # [4..24): 20 B de datos de chunk
CHUNK_DATA_LEN = 20

def crc16_xmodem(data, seed=0x0000):
    """CRC-16/XMODEM == crc16_ccitt del firmware (0xCA4C): seed 0, poly 0x1021 MSB."""
    crc = seed
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) if (crc & 0x8000) else (crc << 1)
            crc &= 0xFFFF
    return crc

def node_salt4():
    """salt de 4 B del CRC de sesion = g_node_radio_ids+7 (identidad de nodo, NO clave)."""
    off = (NODE_IDS + 7) - 0x20000000
    return ram0[off:off + 4]

def build_chunk_frame(index, data20, is_last, subtype=1):
    """
    Trama de sesion de 26 B tal y como la parsea el firmware, en CLARO (plaintext
    que ve el handler tras descifrar). Layout reversado:
      [0]      = 0x40 | subtype           (subtype != 0; clase 0x40 => imagen/handler 11)
      [1..2]   = uint16 LE (flag<<14 | index)   flag=3 ultimo chunk, 0 intermedio
      [3]      = hueco
      [4..24)  = 20 B de datos del chunk  -> buffer gfx offset 20*(index-1)
      [24..26) = CRC16 (LE): crc16(0, frame[0:24]) continuado sobre salt4 (id de nodo)
    On-air SOLO [8..24) iria cifrado (AES-128-ECB); aqui se deja en claro porque la
    puerta AES esta stubeada en la emulacion (CRYPTO HW no emulable).
    """
    assert 1 <= index <= 6000 and len(data20) <= CHUNK_DATA_LEN
    flag = 3 if is_last else 0
    idxword = (flag << 14) | index
    f = bytearray(26)
    f[0] = 0x40 | (subtype & 0x1F)
    f[1] = idxword & 0xFF
    f[2] = (idxword >> 8) & 0xFF
    f[3] = 0
    f[CHUNK_DATA_OFF:CHUNK_DATA_OFF + len(data20)] = data20
    crc = crc16_xmodem(f[0:24], 0x0000)
    crc = crc16_xmodem(node_salt4(), crc)          # salado con la id de nodo
    f[24] = crc & 0xFF
    f[25] = (crc >> 8) & 0xFF
    return bytes(f)

def chunkify(buf):
    """Trocea el buffer gfx en chunks de 20 B -> lista de (index 1-based, datos)."""
    return [(i + 1, buf[20 * i:20 * i + 20]) for i in range((len(buf) + 19) // 20)]

def build_gfx_opcode3_buffer(plane, img_slot=0, mode=0):
    """
    Buffer gfx que reensamblan los chunks: record opcode-3 + terminador 0x76.
    Cabecera de 19 B (app_img_single_rx_store_to_nv 0x414C / epd_image_load 0x47FC):
      [0]=3  [1..5)=v17=len+14 (int32 LE)  [5]=slot  [6]=slot_id  [7]=flags(bit4 gzip|modo)
      [8..11)=hueco  [11..13)=CRC imagen (type2/modo0: se guarda, no se compara)
      [13..17)=len (uint32 LE)  [17..19)=CRC gzip (no usado sin gzip)
    Tras el record, opcode 0x76 cierra el interprete (devuelve 0 -> fin sin error).
    """
    import struct
    ln = len(plane)
    hdr = bytearray(19)
    hdr[0] = 3
    struct.pack_into("<i", hdr, 1, ln + 14)        # v17 = len+14 (avance = v17+5)
    hdr[5] = img_slot & 0xFF
    hdr[6] = 0
    hdr[7] = (mode & 0x0F)                          # bit4=0 sin gzip; nibble bajo = modo
    img_crc = crc16_xmodem(plane)
    struct.pack_into("<H", hdr, 11, img_crc)        # se GUARDA (type2/modo0), no se compara
    struct.pack_into("<I", hdr, 13, ln)
    return bytes(hdr) + plane + b"\x76\x00\x00"     # terminador del interprete gfx

def base_uc(extra=None):
    uc = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    def mmap(a, n): uc.mem_map(a, (n + 0xFFF) & ~0xFFF)
    mmap(0, len(flash));         uc.mem_write(0, flash)
    mmap(0x10000000, len(rom));  uc.mem_write(0x10000000, rom)
    mmap(0x11000000, 0x2000)
    mmap(0x20000000, len(ram0)); uc.mem_write(0x20000000, ram0)
    mmap(SCRATCH, 0x4000)
    PERI = set()
    def unmapped(uc, acc, addr, sz, val, u):
        p = addr & ~0xFFF
        if p not in PERI:
            PERI.add(p)
            try: uc.mem_map(p, 0x1000)
            except Exception: pass
        return True
    uc.hook_add(UC_HOOK_MEM_READ_UNMAPPED|UC_HOOK_MEM_WRITE_UNMAPPED|UC_HOOK_MEM_FETCH_UNMAPPED, unmapped)
    return uc

def ret(uc, r0=None):
    if r0 is not None: uc.reg_write(UC_ARM_REG_R0, r0 & 0xFFFFFFFF)
    uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR) | 1)

# ===========================================================================
# FASE 1 — driblar la FSM real de RF
# ===========================================================================
def phase1():
    print("FASE 1 — recepcion RF por la maquina de estados REAL (estado 17)")
    print("  " + "-"*70)
    uc = base_uc()
    # Trama de sesion 26 B con el ENCUADRE REAL reversado (build_chunk_frame):
    # clase 0x40 (imagen) + subtipo 1; chunk index 1, flag 3 (ultimo, demo 1 chunk).
    pkt = build_chunk_frame(index=1, data20=bytes(20), is_last=True, subtype=1)
    salt = node_salt4()
    print("  Encuadre de la trama inyectada (reversado a byte, NO se transmite):")
    print("    [0]=0x%02X clase0x40|subtipo1  [1..2]=idx(LE) flag=3,index=1  [3]=hueco" % pkt[0])
    print("    [4..24)=20B datos de chunk     [8..24) seria el bloque AES-128-ECB on-air")
    print("    [24..26)=CRC16 0x%02X%02X = crc16(frame[0:24]) +salt id-nodo %s"
          % (pkt[25], pkt[24], salt.hex()))
    trace = []

    def hook(uc, addr, size, ud):
        if addr == RF_RX:
            dst = uc.reg_read(UC_ARM_REG_R1)
            uc.mem_write(dst, bytes(pkt))
            trace.append("RX  rf_rx_session_pkt_26b -> inyectada trama 26B REAL (clase=0x%02X, idx=1, flag=3)" % pkt[0])
            ret(uc, 0); return
        if addr == MODE_VAL:
            trace.append("    app_mode_combo_validate_hard -> OK (stub)")
            ret(uc, 1); return
        if addr == AES:
            trace.append("GATE app_aes_block16_session_by_keysel -> descifrado OK (clave imaginaria; CRYPTO HW modelado)")
            ret(uc, 1); return
        if addr == CRC_VAL:
            trace.append("    app_proto_block_validate_crc -> OK (stub)")
            ret(uc, 1); return
        if addr == WAKE:
            ret(uc, 0); return
        if addr == EVTPOST:
            bits = uc.reg_read(UC_ARM_REG_R1)
            trace.append("EVT  Event_post(bits=0x%X)%s" % (bits, "  <-- EVENTO 0x40 (imagen lista)" if bits == 0x40 else ""))
            ret(uc, 0); return
        if addr == H40:
            hidx = uc.mem_read(CTX, 1)[0]
            state = uc.mem_read(CTX+3, 1)[0]
            trace.append("DISP g_proto_handler_table[%d] = app_cmd_h40_data_chunk_store  (estado=%d)" % (hidx, state))
            trace.append("     -> handler de CHUNK DE IMAGEN EPD: acumula y al completar postea evt 0x40")
            # el cuerpo real tiene acumulacion NV con estado; lo stubeamos y
            # simulamos el post del evento de imagen para cerrar la fase.
            trace.append("EVT  (simulado) Event_post(bits=0x40)  <-- EVENTO 0x40 (imagen lista)")
            uc.emu_stop(); return

    uc.hook_add(UC_HOOK_CODE, hook)
    # estado inicial: sesion en estado 17, contexto limpio
    uc.mem_write(CTX, bytes([0,0,0,17,0]))      # handler_idx,last,prev,state=17,next
    uc.reg_write(UC_ARM_REG_SP, 0x20004C00)
    uc.reg_write(UC_ARM_REG_LR, SENTINEL)
    uc.reg_write(UC_ARM_REG_R0, CTX)
    uc.hook_add(UC_HOOK_CODE, lambda uc,a,s,u: uc.emu_stop() if a == SENTINEL else None)
    try:
        uc.emu_start(FSM | 1, 0, count=2_000_000)
    except UcError as e:
        trace.append("[UcError] %s pc=%#x" % (e, uc.reg_read(UC_ARM_REG_PC)))
    for t in trace: print("  " + t)
    hidx = uc.mem_read(CTX, 1)[0]
    print("  => la FSM clasifico la trama clase 0x40 al handler %d y despacho el store de imagen." % hidx)
    print("     el evento 0x40 entrega el control al pipeline de imagen (§12.6).")
    return hidx

# ===========================================================================
# FASE 2 — del evento 0x40 al pixel (puerta de aceptacion REAL)
# ===========================================================================
def fw_call(ea, args, writes=None):
    uc = base_uc()
    for a, d in (writes or {}).items(): uc.mem_write(a, d)
    uc.reg_write(UC_ARM_REG_SP, 0x20004C00)
    uc.reg_write(UC_ARM_REG_LR, SENTINEL)
    for i, v in enumerate(args):
        uc.reg_write([UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3][i], v)
    uc.hook_add(UC_HOOK_CODE, lambda uc,a,s,u: uc.emu_stop() if a == SENTINEL else None)
    try: uc.emu_start(ea | 1, SENTINEL & ~1, count=3_000_000)
    except UcError: pass
    return uc

def render_plane(lines):
    cw, ch = H, W
    canvas = Image.new("1", (cw, ch), 1); d = ImageDraw.Draw(canvas)
    def fit():
        for s in range(ch, 8, -2):
            f = ImageFont.truetype(FONT, s); ws, th = [], 0
            for ln in lines:
                b = d.textbbox((0,0),ln,font=f); ws.append(b[2]-b[0]); th += b[3]-b[1]
            if max(ws) <= cw-6 and th <= ch-6: return f
        return ImageFont.truetype(FONT, 10)
    f = fit()
    hs = [d.textbbox((0,0),ln,font=f)[3]-d.textbbox((0,0),ln,font=f)[1] for ln in lines]
    y = (ch - (sum(hs)+6*(len(lines)-1)))//2
    for ln,hh in zip(lines,hs):
        b = d.textbbox((0,0),ln,font=f)
        d.text(((cw-(b[2]-b[0]))//2 - b[0], y-b[1]), ln, font=f, fill=0); y += hh+6
    panel = ImageOps.flip(canvas).rotate(-90, expand=True)
    px = panel.load(); pl = bytearray(PLANE)
    for yy in range(H):
        for xx in range(W):
            if px[xx,yy]: pl[yy*ROWBYTES+(xx>>3)] |= (1 << (7-(xx&7)))
    return bytes(pl)

def plane_to_png(plane, path):
    im = Image.new("1",(W,H),1); p = im.load()
    for y in range(H):
        for x in range(W):
            p[x,y] = (plane[y*ROWBYTES+(x>>3)] >> (7-(x&7))) & 1
    ImageOps.flip(im.rotate(90, expand=True)).resize((H*3,W*3), Image.NEAREST).save(path)

def phase2():
    print("\nFASE 2 — del evento 0x40 al pixel (puerta de aceptacion REAL)")
    print("  " + "-"*70)
    plane = render_plane(["Hola", "mundo"])

    # --- troceo REAL: cuantos chunks de 20B harian falta y como se reensamblan ---
    gfx = build_gfx_opcode3_buffer(plane)        # record opcode-3 + terminador 0x76
    chunks = chunkify(gfx)
    reassembled = b"".join(d for _, d in chunks)[:len(gfx)]
    ok = reassembled == gfx
    print("  buffer gfx (opcode-3 + plano + 0x76) = %d B -> %d chunks de 20B"
          % (len(gfx), len(chunks)))
    print("    ultimo chunk lleva flag=3; reensamblado index 1..%d == buffer original: %s"
          % (len(chunks), "SI" if ok else "NO"))
    print("    (cada chunk viajaria en una trama de sesion 0x40 como la de FASE 1)")

    crc = fw_call(CRC16, [0, SCRATCH, PLANE], writes={SCRATCH: plane}).reg_read(UC_ARM_REG_R0) & 0xFFFF
    print("  crc16_ccitt REAL del plano = %#06x" % crc)
    hdr = bytearray(19); hdr[0]=3; hdr[5]=0; hdr[7]=0; hdr[9]=0
    struct.pack_into("<H", hdr, 11, crc); struct.pack_into("<I", hdr, 13, PLANE)
    CTX_A, HDR_A, PL_A = SCRATCH, SCRATCH+0x40, SCRATCH+0x100
    r = fw_call(EPD_LOAD, [PL_A, CTX_A, HDR_A],
                writes={CTX_A: b"\x00"*10, HDR_A: bytes(hdr), PL_A: plane})
    print("  epd_image_load_xor_verify_crc REAL -> %s (panel EPD_type=2: imagen completa aceptada)"
          % ("ACEPTA (1)" if (r.reg_read(UC_ARM_REG_R0)&0xFF)==1 else "?"))
    slot = bytes([0x01,0x00,crc&0xFF,crc>>8,0x02,0x00]) + plane
    open(OUT+"rf_to_epd_slot.bin","wb").write(slot)
    plane_to_png(slot[6:6+PLANE], OUT+"rf_to_epd_result.png")
    print("  slot ensamblado -> rf_to_epd_slot.bin ; decodificado -> %srf_to_epd_result.png" % OUT)

# ===========================================================================
if __name__ == "__main__":
    print("=" * 76)
    print("PoC educativa: camino RF -> actualizacion de imagen EPD (emulado, Unicorn)")
    print("dump NO provisionado | clave AES imaginaria:", FAKE_KEY)
    print("=" * 76 + "\n")
    phase1()
    phase2()
    print("\n" + "=" * 76)
    print("Recorrido COMPLETO: trama RF clase 0x40 -> FSM real (clase+AES+CRC+clasificador)")
    print("-> handler 11 (store de imagen) -> evento 0x40 -> pipeline -> puerta real -> PNG.")
    print("Unico cerrojo: clave de transporte (0xFF por defecto en no-provisionado); SIN firma.")
    print("Encuadre de trama REAL (reversado); emulado y SIN transmision: es analisis, no emision.")
    print("=" * 76)
