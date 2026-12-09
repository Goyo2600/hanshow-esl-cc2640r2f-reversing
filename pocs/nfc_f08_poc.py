#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PoC educativa F-08 / V-7 — Canal NFC privilegiado con autenticación AES-ECB débil
#
# Qué demuestra (DEMOSTRACIÓN criptográfica con clave FICTICIA; no toca el firmware ni la radio):
#   El canal NFC propietario de lectura/escritura de datos/config se gatea con un challenge-response
#   AES-128-ECB con clave dedicada (g_nfc_aes_key @0x20004059):
#     - el lector pide un nonce (cmd 2),
#     - responde AES-ECB(clave, nonce) (cmd 8),
#     - si coincide, queda autenticado para leer/escribir (cmd 6).
#   Debilidad (confirmada en el IDB): el firmware NO usa el TRNG (0 referencias a TRNGNumberGet desde
#   la app) y el nonce se toma de un puntero de contexto -> si el reto es estático o se reutiliza, la
#   respuesta es DETERMINISTA y un (nonce, respuesta) capturado se REPITE (replay) sin conocer la clave.
#   Además la primitiva es la misma AES-ECB sin MAC de F-07 -> sin integridad sobre los datos.
#
#   La clave es FICTICIA: ilustra la propiedad del protocolo, no revela nada de ninguna unidad.
from Crypto.Cipher import AES

NFC_KEY = bytes.fromhex("0f0e0d0c0b0a09080706050403020100")   # FICTICIA (demo; no es la clave real)
def device_response(nonce):                 # lo que el verificador legítimo espera (lo hace el firmware)
    return AES.new(NFC_KEY, AES.MODE_ECB).encrypt(nonce)

print("=" * 76)
print("PoC F-08 / V-7  -  Challenge-response NFC AES-ECB débil (clave FICTICIA)")
print("=" * 76)

# [1] Determinismo: mismo nonce -> misma respuesta (base del replay)
nonce = bytes.fromhex("1122334455667788" "99aabbccddeeff00")
r1 = device_response(nonce); r2 = device_response(nonce)
print("\n[1] Determinismo del reto-respuesta:")
print("    nonce      =", nonce.hex())
print("    resp(1)    =", r1.hex())
print("    resp(2)    =", r2.hex(), " -> identicas:", r1 == r2)

# [2] Replay sin la clave: el atacante solo captura un par (nonce, respuesta) del lector legítimo
captured_nonce = nonce
captured_resp  = r1                          # observado por el aire NFC (no se conoce la clave)
print("\n[2] Replay (el atacante NO conoce la clave, solo capturó un par valido):")
print("    captura: nonce=%s  resp=%s" % (captured_nonce.hex(), captured_resp.hex()))
# mas tarde, el dispositivo (sin TRNG) vuelve a emitir el MISMO nonce:
device_nonce_again = captured_nonce
attacker_sends = captured_resp               # reenvía la respuesta capturada
auth_ok = (attacker_sends == device_response(device_nonce_again))
print("    el dispositivo re-emite nonce=%s (no hay TRNG -> se repite)" % device_nonce_again.hex())
print("    el atacante reenvía la respuesta capturada -> AUTENTICADO:", auth_ok)

# [3] Sin MAC sobre los datos del canal (misma debilidad que F-07): patrón e integridad
data = b"CFG-FIELD-16Byte" * 2 + b"DIFFERENT-16byte"
ecb = AES.new(NFC_KEY, AES.MODE_ECB)
ct = ecb.encrypt(data)
cb = [ct[i:i+16] for i in range(0, len(ct), 16)]
print("\n[3] Datos del canal cifrados AES-ECB (sin MAC):")
print("    bloque0 == bloque1 :", cb[0] == cb[1], "(fuga de patrón; reordenables sin detección)")

print("\n" + "=" * 76)
print("CONCLUSION: el reto no es aleatorio por HW (sin TRNG) -> respuesta determinista y REPLAY si el")
print("nonce se reutiliza; AES-ECB sin MAC -> sin integridad ni ocultación de patrón en los datos. Si")
print("la clave NFC es de parque, extraerla de una unidad habilita el canal en todas. Recomendación:")
print("nonce fresco por sesión desde el TRNG + antirreplay, auth mutua y modo autenticado (CCM/GCM).")
