# Mecánica de la fuga de identidad de nodo por NFC (F-13)

Descripción **a nivel de mecanismo** del comando propietario de NFC que devuelve la **identidad de
radio del nodo sin autenticación**. Apoya el hallazgo [F-13](security-findings.md).

> [!NOTE]
> **Redactado a solo-mecánica.** No se incluyen las secuencias de APDU ejecutables ni los valores de
> identidad (Wakeup ID / RFID) de unidades concretas. Se describe el comportamiento del firmware y las
> direcciones; la reproducción detallada se reserva al canal de divulgación coordinada.

## 1. Resumen

El emulador de tarjeta **Type-4 (ISO 7816-4)** del dispositivo expone un **comando propietario**
(`cmd 5`) que devuelve un bloque de **20 bytes con la identidad de radio del nodo** —la constante de
sincronismo, el **Wakeup ID**, los bytes `+9/+10` y la **RFID**— **sin pasar por la autenticación
AES** que protege el resto de accesos privilegiados. Esa identidad es justo lo que hace falta para
**direccionar el enlace descendente (downlink) por RF**, por lo que su fuga habilita los ataques de RF
descritos en [F-11](security-findings.md) y [F-12](security-findings.md).

## 2. Puerta de acceso (el *flag* de sesión)

El bucle de sesión T4T (`nfc_t4t_session_loop`, 0x18C4) atiende `cmd 5` (en 0x1AFE) **solo** cuando un
*flag* de estado en RAM (`byte_20003C4B`) vale **0**. En condiciones normales ese *flag* está a 1 y el
comando no responde.

El punto débil es que ese *flag* puede llevarse a 0 **desde el propio lector**, con operaciones T4T
**estándar** (selección de la aplicación NDEF, lectura de una plantilla y una escritura `UPDATE`), sin
ninguna credencial. Tras abrir la puerta, `cmd 5` entrega el bloque de identidad. El propio firmware
repone el *flag* a 1 por expiración (`app_clock_timeout_stop_reset_flags`) si la sesión tarda, por lo
que el acceso es una **condición de carrera** dentro de una única sesión de campo NFC.

Direcciones relevantes: reset del *flag* en 0x1C16; estructura de identidad servida desde
`g_nfc_tag_identity` (`0x200029EA`), que es `g_node_radio_ids + 2`.

## 3. Contenido devuelto

El bloque de 20 bytes (1-indexado) tiene esta disposición:

| Bytes | Contenido |
|-------|-----------|
| 1–4 | constante de sincronismo (valor fijo del protocolo) |
| 5–7 | **Wakeup ID** (coincide con el de la baliza/heartbeat) |
| 8 | byte `+9` |
| 9 | byte `+10` |
| 13–16 | **RFID** (único por unidad) |

En las unidades observadas, los bytes `+9/+10` eran **constantes**; la RFID es única por unidad. Con
Wakeup ID + RFID + canal (este último visible también en el heartbeat) se reconstruye por completo el
direccionamiento del downlink.

## 4. Impacto y cadena

- **Rompe el supuesto previo** de que la identidad solo era accesible con acceso físico invasivo
  (JTAG, [F-05](security-findings.md)): aquí se obtiene **por NFC, sin autenticar**, con un lector
  comercial de proximidad.
- **Habilita RF:** una vez conocida la identidad, el *gateway* emulado puede dirigir baliza, apertura y
  sesión al nodo concreto — base de [F-11](security-findings.md) (suplantación de contenido) y
  [F-12](security-findings.md) (control de parámetros/LED sin autenticar).

## 5. Mitigación sugerida

- Exigir la **autenticación AES** también para `cmd 5` (tratar la identidad como dato privilegiado).
- No permitir que el *flag* de sesión se baje con operaciones NDEF no autenticadas.
- Evitar exponer la identidad de radio por un canal de proximidad sin control de acceso.
