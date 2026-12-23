#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#
# rf_led_unauth_poc.py  -  PoC EDUCATIVA: control de LED/parametros por RF SIN clave (F-12)
# =========================================================================================
# Demuestra, driblando la MAQUINA DE ESTADOS REAL del protocolo (app_proto_state_machine,
# 0x1330) sobre el dump en emulacion (Unicorn), que una trama de sesion de CLASE 0x80
# (EN CLARO) atraviesa la puerta AES SIN descifrarse, es clasificada y despachada por el
# codigo real al handler 17 (app_cmd_h80_params), y desde ahi alcanza el control de LED/
# patron. Es decir: trama recibida -> FSM real -> handler real -> control de LED, SIN la
# clave de transporte.  NO transmite nada (analisis dinamico).
#
# Para hacer visible el "sin AES", NO se stubea el descifrado: se deja correr el codigo
# real y se hookea `crypto_aes128_ecb_decrypt_block` (0x8C7C). Si se alcanza => la trama se
# estaba descifrando (clase cifrada, necesita clave); si NO se alcanza => clase en claro.
# Contraste: se corre la misma FSM con una trama clase 0x40 (imagen) para ver que ESA si
# llega al descifrado.
#
# Que es REAL (se ejecuta del binario): app_proto_state_machine (FSM), la puerta AES
# (app_aes_block16_session_by_keysel), el clasificador (app_cmd_type_to_handler_idx), el
# despacho por g_proto_handler_table y el handler app_cmd_h80_params + app_led_params_apply.
# Que se STUBEA: recepcion RF (inyeccion de la trama), validacion de modo, CRC de trama,
# wake-mode, y los objetos RTOS (Event/Semaphore) y la re-carga de patron (NV) — ninguno
# en el camino clase->AES->clasificador->handler->LED.
#
# USO:  ./.venv/bin/python rf_led_unauth_poc.py
# =========================================================================================
import os
from unicorn import *
from unicorn.arm_const import *

BASE = os.path.dirname(os.path.abspath(__file__)) + "/"
flash = open(BASE + "flash_original.bin", "rb").read()
rom   = open(BASE + "rom_original.bin",   "rb").read()
ram0  = open(BASE + "ram_original.bin",   "rb").read()

# --- direcciones (IDB) ---
FSM      = 0x1330     # app_proto_state_machine(ctx)
RF_RX    = 0xAE44     # rf_rx_session_pkt_26b(ctx, dst) -> 0 ok   [stub: inyecta trama]
MODE_VAL = 0xAA44     # app_mode_combo_validate_hard -> 1 ok      [stub]
CRC_VAL  = 0xC68C     # app_proto_block_validate_crc -> 1 ok      [stub]
WAKE     = 0xC78C     # app_proto_set_wake_mode                   [stub noop]
AES      = 0x9954     # app_aes_block16_session_by_keysel  (REAL; se deja correr)
CRYPTO   = 0x8C7C     # crypto_aes128_ecb_decrypt_block    (hook: detecta descifrado real)
CLS      = 0xB7B8     # app_cmd_type_to_handler_idx        (REAL)
H80      = 0x7108     # app_cmd_h80_params (handler idx 17; clase 0x80 en claro)  (REAL)
LED_APPLY= 0xAC24     # app_led_params_apply_post_sems
LED_SAN  = 0x8BFC     # app_led_pattern_params_load_sanitize   [stub]
SEM_POST = 0xDF18     # Semaphore_post thunk                    [stub]
EVT_POST = 0xDF50     # Event_post thunk                        [stub]
CTX      = 0x20002C0B # g_proto_ctx (handler_idx,last,prev,state,next); state en +3
ID_PTR   = 0x20002B09 # word_20002B09: id de 2B que valida el handler 0x80 (valor de fabrica 0x48EC)
SENTINEL = 0xFFFFFFF0

def base_uc():
    uc = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    def mmap(a, n): uc.mem_map(a, (n + 0xFFF) & ~0xFFF)
    mmap(0, len(flash));         uc.mem_write(0, flash)
    mmap(0x10000000, len(rom));  uc.mem_write(0x10000000, rom)
    mmap(0x11000000, 0x2000)
    mmap(0x20000000, len(ram0)); uc.mem_write(0x20000000, ram0)
    mmap(0x20006000, 0x4000)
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

def ret(uc, r0=0):
    uc.reg_write(UC_ARM_REG_R0, r0 & 0xFFFFFFFF)
    uc.reg_write(UC_ARM_REG_PC, uc.reg_read(UC_ARM_REG_LR) | 1)

def make_pkt(cls, idv):
    pkt = bytearray(26)
    pkt[0] = cls
    pkt[4] = idv[0]; pkt[5] = idv[1]      # id de 2B (check_bytes del handler 0x80)
    pkt[12] = 0x01; pkt[13] = 0x01        # params de LED no nulos (para que el apply prosiga)
    return bytes(pkt)

def run_fsm(cls, idv, verbose=True):
    uc = base_uc()
    pkt = make_pkt(cls, idv)
    obs = {"aes_enable": None, "aes_sel": None, "crypto": False,
           "handler17": False, "led": False, "rx": 0, "trace": []}
    def log(s): obs["trace"].append(s)

    def hook(uc, addr, size, ud):
        if addr == RF_RX:
            obs["rx"] += 1
            if obs["rx"] > 2:          # guarda anti-bucle (la FSM reintenta RX si falla la via)
                log("...(la FSM reintenta recepcion; se detiene el bucle)"); uc.emu_stop(); return
            dst = uc.reg_read(UC_ARM_REG_R1)
            uc.mem_write(dst, pkt)
            log("RX   rf_rx_session_pkt_26b -> inyectada trama 26B (clase=0x%02X)" % cls)
            ret(uc, 0); return
        if addr == MODE_VAL: ret(uc, 1); return
        if addr == CRC_VAL:  ret(uc, 1); return
        if addr == WAKE:     ret(uc, 0); return
        if addr == SEM_POST: ret(uc, 0); return
        if addr == LED_SAN:
            log("     app_led_pattern_params_load_sanitize (re-sanea patron LED)"); ret(uc, 0); return
        if addr == EVT_POST:
            bits = uc.reg_read(UC_ARM_REG_R1)
            log("EVT  Event_post(bits=0x%X)" % bits); ret(uc, 0); return
        if addr == AES:
            # app_aes_block16_session_by_keysel(a1=frame, a2=enable, a3=selector):
            # descifra SOLO si a2==1 && a3!=0. a2 lo fija la CLASE (1=cifrar, !=1=en claro).
            if obs["aes_enable"] is None:
                obs["aes_enable"] = uc.reg_read(UC_ARM_REG_R1)
                obs["aes_sel"]    = uc.reg_read(UC_ARM_REG_R2)
                log("AES  puerta app_aes_block16_session_by_keysel: a2(enable-por-clase)=%d, a3(selector-clave)=%d"
                    % (obs["aes_enable"], obs["aes_sel"] & 0xFFFFFFFF))
            return
        if addr == CRYPTO:
            obs["crypto"] = True
            log("AES  crypto_aes128_ecb_decrypt_block ALCANZADO -> descifrado real en curso")
            uc.emu_stop(); return
        if addr == H80:
            obs["handler17"] = True
            hidx = uc.mem_read(CTX, 1)[0]
            log("DISP g_proto_handler_table[%d] = app_cmd_h80_params  (handler 17, clase 0x80)" % hidx)
            return
        if addr == LED_APPLY:
            obs["led"] = True
            log("LED  ALCANZA app_led_params_apply_post_sems  <-- control de LED (sin descifrar nada)")
            uc.emu_stop(); return
        if addr == (SENTINEL & ~1) or addr == SENTINEL:
            uc.emu_stop(); return

    uc.hook_add(UC_HOOK_CODE, hook)
    uc.mem_write(CTX, bytes([0, 0, 0, 17, 0]))     # estado 17 (puerta AES / clasificacion)
    uc.reg_write(UC_ARM_REG_SP, 0x20004C00)
    uc.reg_write(UC_ARM_REG_LR, SENTINEL)
    uc.reg_write(UC_ARM_REG_R0, CTX)
    try: uc.emu_start(FSM | 1, 0, count=3_000_000)
    except UcError as e:
        log("[UcError] %s pc=%#x" % (e, uc.reg_read(UC_ARM_REG_PC)))
    if verbose:
        for t in obs["trace"]: print("    " + t)
    return obs

# ===========================================================================
print("=" * 80)
print("PoC F-12: control no autenticado de LED/parametros por RF — via la FSM REAL")
print("Emulacion Unicorn sobre el dump; NO se transmite nada.")
print("=" * 80)

uc0 = base_uc(); idv = uc0.mem_read(ID_PTR, 2)
print("\n id de nodo/grupo exigido por el handler 0x80 (word_20002B09) = %02X %02X" % (idv[0], idv[1]))
print(" (valor de fabrica 0x48EC fijado por app_led_pattern_params_defaults_init 0xAFC4; NO es la clave de transporte)")

print("\n[A] Trama de CLASE 0x80 (en claro) por la maquina de estados real (estado 17):")
a = run_fsm(0x80, idv)
aes_a = "la puerta AES NO se invoca (clase en claro)" if a["aes_enable"] is None else ("a2=%d" % a["aes_enable"])
print("    --> %s | descifrado real=%s | handler 17 despachado=%s | control de LED=%s"
      % (aes_a, "NO" if not a["crypto"] else "SI",
         "SI" if a["handler17"] else "no", "SI" if a["led"] else "no"))

print("\n[B] CONTRASTE — Trama de CLASE 0x40 (imagen) por la misma FSM:")
b = run_fsm(0x40, idv)
print("    --> a2(descifrado activado por la clase)=%s  (1 = la clase SI activa el descifrado AES)"
      % b["aes_enable"])
print("    Nota: en este dump SIN aprovisionar el selector de clave esta vacio (a3=0), asi que el")
print("    descifrado real se cortocircuita incluso para 0x40; lo determinante es a2, que lo fija la CLASE.")

print("\n" + "=" * 80)
# clave de la prueba: la CLASE determina si se activa el descifrado (a2); 0x80 -> a2!=1 (en claro)
ok = (a["aes_enable"] != 1) and (not a["crypto"]) and a["handler17"] and a["led"] and (b["aes_enable"] == 1)
print("CONCLUSION: la FSM REAL procesa la trama 0x80 con el descifrado AES DESACTIVADO por la clase")
print("(a2!=1, en claro), no invoca el descifrado, la clasifica al handler 17 y alcanza el control de")
print("LED/patron — SIN la clave de transporte. La clase 0x40 SI activa el descifrado (a2==1). Es la")
print("CLASE, no el estado de la clave, lo que decide. => control no autenticado por RF (F-12).")
print("Verificacion automatica: %s" % ("OK" if ok else "revisar (ver traza)"))
print("La demostracion FISICA (LED por aire) se reserva a divulgacion coordinada; aqui no se emite.")
print("=" * 80)
