#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PoC educativa F-07 / V-6 — Cifrado AES-128 en modo ECB sin autenticación de mensaje
#
# Qué demuestra (DEMOSTRACIÓN criptográfica con clave FICTICIA; no toca el firmware ni la radio):
#   El transporte y la imagen OTA se cifran con AES-128-ECB (sin IV) y SIN MAC/firma sobre el
#   resultado (confirmado en el IDB: Crypto_Operations 0x2EF0, sin ruta CTR; envolturas 0x9954/0xA8F8
#   con CRYPTOAesEcb). Esto implica dos debilidades estructurales, independientes del secreto de la
#   clave, que este script reproduce con una clave de ejemplo:
#     (a) FUGA DE PATRÓN: bloques de 16 B de plaintext idénticos -> bloques de ciphertext idénticos.
#         En una imagen e-paper (zonas planas, filas repetidas) revela estructura y permite detectar
#         imágenes repetidas SIN la clave.
#     (b) MALEABILIDAD (sin MAC): al no haber encadenamiento ni etiqueta de integridad, un atacante
#         reordena/duplica bloques de 16 B del ciphertext y el receptor los descifra "válidamente",
#         sin detección. Amplía la superficie de F-01 (imagen OTA sin firma).
#
#   La clave es FICTICIA: ilustra la propiedad del MODO, no revela nada de ninguna unidad.
from Crypto.Cipher import AES

KEY = bytes.fromhex("00112233445566778899aabbccddeeff")   # FICTICIA (demo del modo, no es real)
ecb = lambda: AES.new(KEY, AES.MODE_ECB)
blocks = lambda b: [b[i:i+16] for i in range(0, len(b), 16)]

print("=" * 74)
print("PoC F-07 / V-6  -  AES-128-ECB sin MAC  (clave FICTICIA: %s)" % KEY.hex())
print("=" * 74)

# (a) fuga de patrón: "franja" de imagen e-paper con filas repetidas + una fila distinta
fila_blanca = b"\xFF" * 16          # 16 px/bytes "en blanco"
fila_dato   = b"PRICE 1.99 EUR!!"   # 16 B con contenido
plano = fila_blanca * 4 + fila_dato + fila_blanca * 2
ct = ecb().encrypt(plano)
cb = blocks(ct)
print("\n[a] Fuga de patrón (bloques de plaintext iguales -> ciphertext igual):")
for i, c in enumerate(cb):
    dup = [j for j, d in enumerate(cb) if d == c and j < i]
    print("    bloque %2d  ct=%s %s" % (i, c.hex(), ("== bloque %d" % dup[0]) if dup else ""))
iguales = len(cb) - len({bytes(c) for c in cb})
print("    -> %d bloques de ciphertext son repetición de otro: la estructura se filtra sin la clave." % iguales)

# (b) maleabilidad sin MAC: reordenar bloques del ciphertext -> descifra sin detección
msg = b"AMOUNT=000010.00" + b"ACCOUNT=VICTIM01"      # 2 bloques de 16 B
ct2 = ecb().encrypt(msg)
b0, b1 = blocks(ct2)
tampered = b1 + b0                                    # el atacante intercambia los dos bloques
pt_tampered = ecb().decrypt(tampered)
print("\n[b] Maleabilidad sin MAC (reordenar bloques de ciphertext):")
print("    original   descifra: %r" % ecb().decrypt(ct2))
print("    reordenado descifra: %r" % pt_tampered)
print("    -> el receptor descifra una trama MANIPULADA sin ningún error: no hay MAC/firma que lo")
print("       detecte. Un bloque también puede repetirse o copiarse de otra captura.")

print("\n" + "=" * 74)
print("CONCLUSION: ECB sin MAC => (a) fuga de patrón y (b) maleabilidad por bloques. La seguridad")
print("del canal depende SOLO del secreto de la clave de transporte; no hay integridad ni ocultación")
print("de patrón. Recomendación: modo autenticado (AES-GCM/CCM) con nonce único (F-07/V-6).")
