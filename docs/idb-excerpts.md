# Muestras del IDB — pseudocódigo decompilado (extractos)

> Extractos **seleccionados** del análisis en IDA Pro (Hex-Rays), a modo de muestra — **no** es el
> IDB completo ni el firmware. Salida del decompilador con los nombres/comentarios aplicados durante
> el reversing, incluida aquí como comentario técnico de investigación. Direcciones entre paréntesis.

Índice: [`crc16_ccitt`](#crc16-ccitt) · [`app_aes_block16_session_by_keysel`](#app-aes-block16-session-by-keysel) · [`check_crcs`](#check-crcs) · [`epd_image_load_xor_verify_crc`](#epd-image-load-xor-verify-crc)


## `crc16_ccitt`  (0xCA4C)

**CRC-16/XMODEM** (seed 0, poly 0x1021, MSB-first). Es el **único** mecanismo de integridad del transporte RF y del BIM; no hay MAC ni firma. Reaparece en toda la cadena (sesión, imagen, OTA).

```c
int __fastcall crc16_ccitt(int seed, unsigned __int8 *data, int length)
{
  int crc; // r2
  int byte; // t1

  for ( crc = seed; length != 0; crc = (unsigned __int16)((*crc16_ccitt_table)[byte ^ (crc >> 8)] ^ ((_WORD)crc << 8)) )
  {
    byte = *data++;
    --length;
  }
  return crc;
}
```

## `app_aes_block16_session_by_keysel`  (0x9954)

**F-07.** Descifra **un** bloque de 16 B en **AES-128-ECB**, in-place, con la clave de slot seleccionada por el nibble alto del selector. Sin IV/nonce/encadenamiento ni MAC: bloques de plaintext iguales → ciphertext iguales.

```c
// F-01: AES-128 de un bloque de 16 B in-place sobre paquetes de SESION/comando (caller app_proto_state_machine 0x1556). Selector a3 = nibble ALTO de g_aes_key_sel[0]; mapea a slot de 17 B en g_aes_key_table: sel0->+35, sel2/4->+18, sel3->+52, resto(1)->+1. Slot = [1 B param (crypto_key_allocate)] + [16 B clave AES-128]. Sin MAC/firma sobre el resultado (integridad via CRC16 del paquete). [confianza media-alta] | MODO: AES-128-ECB (via crypto_aes128_ecb_decrypt_block). Cada bloque de 16 B se descifra INDEPENDIENTEMENTE con la misma clave de slot; NO se gestiona IV/nonce/contador ni encadenamiento. ECB => bloques de plaintext iguales dan ciphertext iguales. [confianza ALTA]
int __fastcall app_aes_block16_session_by_keysel(_BYTE *a1, int a2, __int64 a3)
{
  int v3; // r4
  char *v5; // r1
  unsigned __int8 v7[20]; // [sp+0h] [bp-30h] BYREF
  uint32_t v8[7]; // [sp+14h] [bp-1Ch] BYREF

  v3 = a3;
  if ( a2 != 1 || a3 == 0 )
    return 1;
  memcpy___(v8, a1, 0x10u);
  v5 = g_aes_key_table_ptr;
  switch ( v3 )
  {
    case 0:
      v5 = g_aes_key_table_ptr + 34;
      break;
    case 2:
    case 4:
      v5 = g_aes_key_table_ptr + 17;
      break;
    case 3:
      v5 = g_aes_key_table_ptr + 51;
      break;
    default:
      break;
  }
  memcpy___(v7, v5, 0x11u);
  if ( crypto_aes128_ecb_decrypt_block(v7, v8, 16, 1) == 1 )
  {
    memcpy___(a1, v8, 0x10u);
    return 1;
  }
  return 0;
}
```

## `check_crcs`  (0xB52E)

CRC de sesión **salado**: `crc16(0, frame, 24)` continuado sobre 4 B de salt tomados de `g_node_radio_ids+7` (identidad de nodo). Esa id **viaja en claro** como *sync word* del enganche → el salt **no** es un control de autenticidad.

```c
bool __fastcall check_crcs(unsigned __int8 *ptr, int size, unsigned __int8 *extra_ptr)
{
  unsigned __int8 *v6; // [sp+0h] [bp-18h] BYREF
  _WORD v7[10]; // [sp+4h] [bp-14h] BYREF

  v6 = extra_ptr;
  v7[0] = crc16_ccitt(0, ptr, (unsigned __int16)(size - 2));
  v7[0] = crc16_ccitt(v7[0], (unsigned __int8 *)&v6, 4);
  return check_bytes((int)&ptr[size - 2], (int)v7, 2) == 0;
}
```

## `epd_image_load_xor_verify_crc`  (0x47FC)

**F-11 (clave).** Carga el plano de imagen y, para `EPD_type==2` en modo 0 (imagen completa), **guarda** el CRC calculado (`*v24 = v18`) en lugar de compararlo → una imagen completa en este panel **ni siquiera está protegida por CRC**.

```c
// (a1=dst buffer, a2=ctx, a3=hdr) Carga una imagen EPD de (width+7)/8*height bytes en trozos de 2048B leidos con gfx_buffer_write_clamped; si hdr[9]&0xF != 0 aplica XOR con el contenido previo (delta); acumula crc16_ccitt en ctx+2 y lo compara con hdr+11 (excepto EPD_type==2 modo 0, donde guarda el CRC en vez de comparar); EPD_type==1 modo 1 -> error 26. Rellena ctx (tipo, modo, puntero dst, estado=2); ret 1 ok / 0 fallo. Unico caller: app_img_single_rx_store_to_nv_maybe. Significado exacto de los modos (hdr+7 &0xF) pendiente. [confianza media]
int __fastcall epd_image_load_xor_verify_crc(int a1, int a2, int a3)
{
  int v6; // r10
  __int16 *v7; // r0
  int v8; // r7
  int v9; // r8
  __int16 v10; // r1
  int v11; // r2
  char v12; // r7
  int v13; // r0
  int v14; // r7
  void *v16; // r11
  int i; // r4
  int v18; // r0
  char *v19; // r12
  _BYTE *v20; // r1
  int j; // r3
  char v22; // t1
  char v23; // r0
  __int16 *v24; // [sp+0h] [bp-30h]
  int buffer_id; // [sp+4h] [bp-2Ch]

  buffer_id = a3;
  v6 = (unsigned __int16)*off_4938;
  v7 = off_4934[0];
  v8 = *(_BYTE *)(a3 + 7) & 0xF;
  v9 = (unsigned __int16)(((off_4930->width + 7) >> 3) * off_4930->height);
  if ( v8 == 2 )
  {
    v8 = 1;
    *(_BYTE *)(a3 + 7) = *(_BYTE *)(a3 + 7) & 0xF0 | 1;
  }
  else if ( (*(_BYTE *)(a3 + 7) & 0xF) == 0 )
  {
    v10 = 0;
    *(_WORD *)(a2 + 2) = 0;
    v11 = *(unsigned __int8 *)(a2 + 1);
    v12 = *(_BYTE *)(a3 + 7);
    *v7 = 0;
    v6 = 0;
    buffer_id = v11;
    v8 = v12 & 0xF;
    goto LABEL_6;
  }
  v10 = *v7;
LABEL_6:
  v24 = v7;
  v13 = (unsigned __int8)*off_493C[0];
  if ( v8 == 1 )
  {
    *(_WORD *)(a2 + 2) = v10;
    buffer_id = v13;
  }
  v14 = 2048;
  if ( off_4930->EPD_type == 1 && (*(_BYTE *)(a3 + 7) & 0xF) == 1 )
  {
    *off_4940 = 26;
    return 0;
  }
  v16 = off_4944;
  for ( i = 0; v9 > i; v14 = (unsigned __int16)(v9 - i) )
  {
    while ( 1 )
    {
      if ( (*(_BYTE *)(a3 + 9) & 0xF) != 0 )
      {
        gfx_buffer_write_clamped(buffer_id, v6 + i + 6, v16, v14);
        if ( v14 != 0 )
        {
          v19 = (char *)v16;
          v20 = (_BYTE *)(i + a1);
          for ( j = v14; j != 0; --j )
          {
            v22 = *v19++;
            *v20++ ^= v22;
          }
        }
      }
      v18 = crc16_ccitt(*(unsigned __int16 *)(a2 + 2), (unsigned __int8 *)(i + a1), v14);
      i = (unsigned __int16)(v14 + i);
      *(_WORD *)(a2 + 2) = v18;
      if ( v9 - i < 2048 )
        break;
      v14 = 2048;
      if ( v9 <= i )
        goto LABEL_22;
    }
  }
  v18 = *(unsigned __int16 *)(a2 + 2);
LABEL_22:
  if ( off_4930->EPD_type == 2 && (*(_BYTE *)(a3 + 7) & 0xF) == 0 )
  {
    *v24 = v18;
  }
  else if ( *(unsigned __int16 *)(a3 + 11) != v18 )
  {
    return 0;
  }
  v23 = *(_BYTE *)(a3 + 5);
  *(_DWORD *)(a2 + 6) = a1;
  *(_BYTE *)(a2 + 4) = 2;
  *(_BYTE *)a2 = v23;
  *(_BYTE *)(a2 + 5) = *(_BYTE *)(a3 + 7) & 0xF;
  return 1;
}
```
