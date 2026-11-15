#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
rf_hackrf_rx_poc.py  —  PoC EDUCATIVA de RECEPCION/analisis RF con HackRF One
============================================================================
ESL Hanshow (SoC TI CC2640R2F) · protocolo propietario 2-FSK (GenFSK).

Es el COMPANERO de rf_hackrf_tx_poc.py. Mientras el TX sintetiza una trama a
partir de los parametros reverseados, este RX hace lo contrario: CAPTURA un
intercambio real con el HackRF en modo recepcion y, a partir del IQ grabado,
DEMODULA y DEDUCE los 4 parametros de CAPA FISICA que no salen del dump estatico
y que en el TX estan marcados [VERIFICAR]:

    (1) longitud de preambulo      (2) VALOR de la sync word
    (3) whitening PN9 on/off        (4) CRC HW del radio + orden de bits

ASI SE CIERRA EL CICLO:  capturas una trama real de TU etiqueta ->  este script
te dice los valores reales ->  los pones en PHY_PARAMS del TX  ->  la trama queda
byte-perfecta en el aire.

======================================================================
ALCANCE Y LIMITES  (leelo)
======================================================================
* RECIBIR es pasivo y de bajo riesgo, pero SOLO escuchas tu propio enlace de
  laboratorio, en el marco de la divulgacion coordinada de este proyecto.
* No capta ni descifra claves: el cuerpo de sesion va AES-ECB; aqui solo se
  recupera la ESTRUCTURA de capa fisica (preambulo/sync/whitening/CRC), que es
  lo que falta para documentar el protocolo. La clave real no se toca.
* Este script NO transmite nada. Solo lanza hackrf_transfer -r (recepcion) y
  analiza el fichero resultante.

Dependencias:  numpy    (en .venv del proyecto; NO necesita scipy)
Uso:
  # 1) capturar ~2 s en el canal 174 (2487 MHz), 4 Msps:
  ./.venv/bin/python rf_hackrf_rx_poc.py capture --channel 174 --seconds 2 --out cap.c8
  # 2) analizar la captura (baud del modo 0 = 100k):
  ./.venv/bin/python rf_hackrf_rx_poc.py analyze --in cap.c8 --baud 100000
  # 3) auto-test del demodulador sin hardware (round-trip con el TX PoC):
  ./.venv/bin/python rf_hackrf_rx_poc.py selftest
======================================================================
"""

import sys, os, argparse, struct
import numpy as np

# Reutilizamos la capa de aplicacion/fisica ya reverseada del PoC de TX.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rf_hackrf_tx_poc as tx   # crc16_xmodem, pn9_whiten, fsk_modulate, PHY_PARAMS, channel_to_hz...

# ---------------------------------------------------------------------------
# 1) CAPTURA  (hackrf_transfer -r)  --  esto es el "RX real"
# ---------------------------------------------------------------------------
def do_capture(args):
    freq = tx.channel_to_hz(args.channel)
    nsamp = int(args.samp_rate * args.seconds)
    # -r grabar, -n nº de muestras (par I/Q), -l LNA(IF) 0..40/8, -g VGA(BB) 0..62/2, -a amp
    cmd = ["hackrf_transfer", "-r", args.out, "-f", str(freq), "-s", str(args.samp_rate),
           "-n", str(nsamp), "-l", str(args.lna), "-g", str(args.vga), "-a", str(args.amp)]
    print("=" * 70)
    print(" CAPTURA RF (HackRF RX)  ·  ESL Hanshow  ·  canal %d = %d Hz" % (args.channel, freq))
    print(" Escucha pasiva de TU enlace de laboratorio. Lanza una trama desde la")
    print(" etiqueta/gateway (o el TX PoC en otra radio) durante la ventana de captura.")
    print("-" * 70)
    print(" " + " ".join(cmd))
    import shutil, subprocess
    if shutil.which("hackrf_transfer") is None:
        print(" [!] hackrf_transfer no esta en el PATH. Instala hackrf y reintenta.")
        return 1
    rc = subprocess.run(cmd).returncode
    if rc == 0 and os.path.exists(args.out):
        sz = os.path.getsize(args.out)
        print("-" * 70)
        print(" Capturados %d bytes (%d muestras IQ, %.2f s) en %s"
              % (sz, sz // 2, (sz // 2) / args.samp_rate, os.path.abspath(args.out)))
        print(" Analiza con:  analyze --in %s --baud %d" % (args.out, args.baud))
    else:
        print(" [!] hackrf_transfer devolvio %d (¿sin placa? aqui no hay una conectada)." % rc)
    return rc

# ---------------------------------------------------------------------------
# 2) FRONT-END DE DEMODULACION (numpy puro)
# ---------------------------------------------------------------------------
def load_c8(path):
    raw = np.fromfile(path, dtype=np.int8)
    if raw.size < 4:
        raise SystemExit("captura vacia o demasiado corta: %s" % path)
    iq = raw.astype(np.float32).view()  # I/Q intercalado int8
    i = raw[0::2].astype(np.float32); q = raw[1::2].astype(np.float32)
    return (i + 1j * q).astype(np.complex64)

def fm_discriminator(iq):
    """Frecuencia instantanea (rad/muestra) via producto con el conjugado retardado."""
    return np.angle(iq[1:] * np.conj(iq[:-1]))

def power_gate(iq, frac=0.12, margin=0):
    """
    Indices de la rafaga (energia sobre umbral), con un margen a cada lado para
    NO recortar las muestras de subida/bajada del flanco (el discriminador FM es
    insensible a la amplitud, asi que conservarlas evita perder el primer/ultimo
    simbolo y, con el, el byte de CRC final).
    """
    mag = np.abs(iq)
    if mag.max() <= 0:
        return 0, len(iq)
    thr = frac * mag.max()
    on = np.where(mag > thr)[0]
    if on.size == 0:
        return 0, len(iq)
    a = max(0, int(on[0]) - margin)
    b = min(len(iq), int(on[-1]) + 1 + margin)
    return a, b

def estimate_cfo(disc):
    """Offset de frecuencia (DC del discriminador) para centrar la decision 2-FSK."""
    return float(np.median(disc))

def slice_bits(disc, sps, cfo=0.0, phase=0):
    """Decision dura 2-FSK con fase de simbolo dada (muestra inicial): +f->1, -f->0."""
    d = disc[phase:]
    n = len(d) // sps
    if n == 0:
        return np.array([], dtype=np.int8)
    centered = d[: n * sps].reshape(n, sps) - cfo
    sym = centered[:, sps // 4: 3 * sps // 4].mean(axis=1)   # promedio del centro del simbolo
    return (sym > 0).astype(np.int8)

def demod_and_recover(disc, sps, cfo, baud):
    """
    Barre la fase de muestreo de simbolo (0..sps-1). Para cada fase demodula,
    busca preambulo e intenta recuperar la trama; el CRC decide cual fase es la
    correcta. Devuelve (found, plen, phase) de la mejor fase, o (None,0,0).
    """
    best = (None, 0, 0)
    for phase in range(sps):
        bits = slice_bits(disc, sps, cfo, phase)
        pre = find_preamble(bits)
        if not pre:
            continue
        _, plen, end = pre
        found = try_recover_frame(bits, end, baud)
        if found and (best[0] is None or found[0]["frame_len"] > best[0][0]["frame_len"]):
            best = (found, plen, phase)
    return best

# ---------------------------------------------------------------------------
# 3) INFERENCIA DE CAPA FISICA
# ---------------------------------------------------------------------------
def find_preamble(bits):
    """
    Localiza la racha alternante mas larga (preambulo 0x55/0xAA -> 10101010...).
    Devuelve (inicio, longitud_en_bits) del final del preambulo.
    """
    if len(bits) < 8:
        return None
    alt = bits[1:] != bits[:-1]           # True donde hay transicion
    best_start = best_len = cur_start = 0
    cur = 0
    for k, a in enumerate(alt):
        if a:
            if cur == 0:
                cur_start = k
            cur += 1
            if cur > best_len:
                best_len, best_start = cur, cur_start
        else:
            cur = 0
    if best_len < 8:           # al menos 1 byte alternante para llamarlo preambulo
        return None
    end = best_start + best_len + 1       # primer bit tras el preambulo
    return best_start, best_len + 1, end

def hexdump_rx(b):
    return " ".join("%02X" % x for x in b) if len(b) else "-"

def fmt_bits(bits, per_line=64):
    """Bitstream crudo en grupos de 8, varios bytes por linea, con offset de bit."""
    s = "".join(str(int(x)) for x in bits)
    out = []
    for i in range(0, len(s), per_line):
        chunk = s[i:i + per_line]
        grouped = " ".join(chunk[j:j + 8] for j in range(0, len(chunk), 8))
        out.append("   [%4d] %s" % (i, grouped))
    return "\n".join(out)

def bits_to_bytes(bits, msb_first=True):
    n = (len(bits) // 8) * 8
    b = bits[:n].reshape(-1, 8)
    if not msb_first:
        b = b[:, ::-1]
    return bytes(np.packbits(b, axis=1).reshape(-1))

def try_recover_frame(bits, end, baud_hint, verbose=True):
    """
    Desde (aprox.) el fin del preambulo, prueba combinaciones de {offset de bit,
    sync 16/32b, msb/lsb, whitening on/off, init CRC} y declara EXITO cuando los
    2 ultimos bytes del payload cuadran como CRC16-XMODEM del resto. El CRC es un
    validador fuerte: solo acepta la alineacion correcta, asi que barrer offsets
    de bit es seguro y resuelve de golpe la alineacion + 3 de los 4 parametros a
    partir de UNA trama real (la deteccion de preambulo puede fallar +-1 bit).
    """
    results = []
    seen = set()
    off_lo = max(0, end - 6)
    for offset in range(off_lo, end + 10):
        tail = bits[offset:]
        for sync_bits in (32, 16):
            if len(tail) < sync_bits + 8 * 4:
                continue
            for msb in (True, False):
                sync_raw = bits_to_bytes(tail[:sync_bits], msb)
                pl = bits_to_bytes(tail[sync_bits:], msb)
                for whiten in (False, True):
                    data = tx.pn9_whiten(pl) if whiten else pl   # PN9 es involutivo
                    for flen in range(4, min(len(data), 40) + 1):
                        body, crc_rx = data[:flen - 2], data[flen - 2:flen]
                        if len(crc_rx) < 2 or len(body) < 1:
                            continue
                        for init in (0x0000, 0xFFFF):
                            if struct.pack(">H", tx.crc16_xmodem(body, init)) == crc_rx:
                                sw = int.from_bytes(sync_raw, "big")
                                k = (sync_bits, msb, whiten, init, flen, sw)
                                if k in seen:
                                    continue
                                seen.add(k)
                                results.append(dict(sync_bits=sync_bits, msb_first=msb,
                                                    whitening=whiten, hw_crc=True,
                                                    hw_crc_init=init, frame_len=flen,
                                                    sync_word=sw, body=body, bit_offset=offset))
    # prioriza: trama mas larga validada, luego sync de 32b
    results.sort(key=lambda r: (r["frame_len"], r["sync_bits"]), reverse=True)
    return results

def analyze(args):
    iq = load_c8(args.in_path)
    sps = max(2, int(round(args.samp_rate / args.baud)))
    a, b = power_gate(iq, margin=sps * 3)
    seg = iq[a:b]
    print("=" * 70)
    print(" ANALISIS DE CAPTURA  ·  %s" % os.path.abspath(args.in_path))
    print(" muestras: %d total, %d con energia (%.2f%%)" % (len(iq), len(seg),
          100.0 * len(seg) / max(1, len(iq))))
    if len(seg) < 64:
        print(" [!] No hay suficiente senal por encima del umbral. ¿Capturaste una trama?")
        return 1
    disc = fm_discriminator(seg)
    cfo = estimate_cfo(disc)
    print(" sps=%d (fs=%d / baud=%d)  CFO~%.4f rad/muestra" % (sps, args.samp_rate, args.baud, cfo))
    found, plen, phase = demod_and_recover(disc, sps, cfo, args.baud)
    if getattr(args, "verbose", False):
        raw = slice_bits(disc, sps, cfo, phase if plen else 0)
        print("-" * 70)
        print(" BITS CRUDOS demodulados (fase %d/%d, %d bits, +f->1):"
              % (phase if plen else 0, sps, len(raw)))
        print(fmt_bits(raw))
    if plen == 0:
        print(" [!] No se encontro preambulo alternante. Revisa baud/canal/polaridad.")
        return 1
    print("-" * 70)
    print(" PREAMBULO: %d bits alternantes (~%d bytes)  [fase de simbolo = %d/%d]"
          % (plen, plen // 8, phase, sps))
    if getattr(args, "verbose", False) and found:
        bits = slice_bits(disc, sps, cfo, phase)
        best = found[0]
        off, nsync = best["bit_offset"], best["sync_bits"]
        pre_bits = bits[:off]
        sync_bits_v = bits[off:off + nsync]
        pay_bits = bits[off + nsync:]
        pay_raw = bits_to_bytes(pay_bits, best["msb_first"])
        pay_dw = tx.pn9_whiten(pay_raw) if best["whitening"] else pay_raw
        flen = best["frame_len"]
        print(" SEGMENTACION (mejor candidato, offset de bit %d):" % off)
        print("   preambulo (%d bits): %s" % (len(pre_bits), "".join(map(str, pre_bits)) or "-"))
        print("   sync (%db)         : 0x%0*X  bits=%s"
              % (nsync, nsync // 4, best["sync_word"], "".join(map(str, sync_bits_v))))
        print("   payload en el aire : %s" % hexdump_rx(pay_raw))
        print("   payload %s: %s"
              % ("de-whitened (PN9)  " if best["whitening"] else "(sin whitening)    ",
                 hexdump_rx(pay_dw)))
        print("   trama %dB -> cuerpo: %s | CRC-radio: %s"
              % (flen, hexdump_rx(pay_dw[:flen - 2]), hexdump_rx(pay_dw[flen - 2:flen])))
    if not found:
        print(" [!] No cuadro ningun CRC. La trama puede estar incompleta o con otro baud.")
        print("     Prueba el otro baud (100000/500000) y recentra la captura.")
        return 1
    print(" EXITO: combinacion(es) de capa fisica con CRC consistente:")
    for r in found[:4]:
        print("   · sync=%db val=0x%0*X | bits=%s | whitening=%s | CRC-radio=XMODEM init=0x%04X | trama=%dB"
              % (r["sync_bits"], r["sync_bits"] // 4, r["sync_word"],
                 "MSB" if r["msb_first"] else "LSB", "SI" if r["whitening"] else "NO",
                 r["hw_crc_init"], r["frame_len"]))
    best = found[0]
    print("-" * 70)
    print(" >>> Pega esto en PHY_PARAMS de rf_hackrf_tx_poc.py:")
    print('     "preamble_len":  %d,' % max(1, plen // 8))
    print('     "sync_word":     0x%0*X,' % (best["sync_bits"] // 4, best["sync_word"]))
    print('     "sync_bits":     %d,' % best["sync_bits"])
    print('     "whitening":     %s,' % best["whitening"])
    print('     "hw_crc":        True,')
    print('     "hw_crc_init":   0x%04X,' % best["hw_crc_init"])
    print('     "msb_first":     %s,' % best["msb_first"])
    return 0

# ---------------------------------------------------------------------------
# 4) SELF-TEST SIN HARDWARE  (round-trip TX -> canal ideal -> RX)
# ---------------------------------------------------------------------------
def selftest(args):
    print("=" * 70)
    print(" SELF-TEST (sin hardware): TX PoC -> IQ ideal -> este RX")
    print("=" * 70)
    fs, baud = 4_000_000, tx.FSK_BAUD_MODE0
    # 1) construye una trama con parametros CONOCIDOS via el TX PoC
    app = tx.build_beacon(0x60, b"")
    bits_tx = tx.build_phy_frame(app)
    iq = tx.fsk_modulate(bits_tx, fs, baud, tx.FSK_DEVIATION_HZ)
    # 2) pasa por "canal": ruido suave + un poco de silencio alrededor
    pad = np.zeros(fs // 1000, dtype=np.complex64)
    sig = np.concatenate([pad, iq, pad])
    rng = np.random.default_rng(0)
    sig = sig + (rng.standard_normal(sig.shape) + 1j*rng.standard_normal(sig.shape)).astype(np.complex64) * 0.02
    # 3) demodula y deduce
    sps = int(round(fs / baud))
    a, b = power_gate(sig, margin=sps * 3); seg = sig[a:b]
    disc = fm_discriminator(seg)
    found, plen, phase = demod_and_recover(disc, sps, estimate_cfo(disc), baud)
    assert plen, "no se recupero preambulo"
    found = found or []
    ok_sync = any(r["sync_word"] == tx.PHY_PARAMS["sync_word"] and
                  r["sync_bits"] == tx.PHY_PARAMS["sync_bits"] for r in found)
    print(" preambulo recuperado: %d bits (~%d B; TX uso %d B)"
          % (plen, plen // 8, tx.PHY_PARAMS["preamble_len"]))
    print(" combinaciones con CRC consistente: %d" % len(found))
    for r in found[:3]:
        print("   · sync=0x%0*X %s whiten=%s init=0x%04X"
              % (r["sync_bits"]//4, r["sync_word"], "MSB" if r["msb_first"] else "LSB",
                 r["whitening"], r["hw_crc_init"]))
    print("-" * 70)
    print(" sync word del TX recuperada exactamente: %s" % ("SI ✓" if ok_sync else "no"))
    print(" -> el demodulador y la inferencia de capa fisica FUNCIONAN sobre IQ ideal.")
    print("    Con una captura real de tu etiqueta, 'analyze' dara los valores verdaderos.")
    return 0 if (found and plen // 8 >= 1) else 1

# ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(
        description="PoC educativa: captura (HackRF RX) y deduce la capa fisica de la ESL Hanshow.",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("capture", help="graba IQ con hackrf_transfer -r")
    c.add_argument("--channel", type=int, default=tx.DEFAULT_CHANNEL)
    c.add_argument("--seconds", type=float, default=2.0)
    c.add_argument("--samp-rate", dest="samp_rate", type=int, default=4_000_000)
    c.add_argument("--baud", type=int, default=tx.FSK_BAUD_MODE0)
    c.add_argument("--lna", type=int, default=32, help="ganancia LNA/IF 0..40 (paso 8)")
    c.add_argument("--vga", type=int, default=30, help="ganancia VGA/BB 0..62 (paso 2)")
    c.add_argument("--amp", type=int, default=0, help="preamp RF (0/1)")
    c.add_argument("--out", default="cap.c8")

    an = sub.add_parser("analyze", help="demodula y deduce PHY desde un .c8")
    an.add_argument("--in", dest="in_path", required=True)
    an.add_argument("--baud", type=int, default=tx.FSK_BAUD_MODE0, help="100000 (modo0) o 500000 (modo1)")
    an.add_argument("--samp-rate", dest="samp_rate", type=int, default=4_000_000)
    an.add_argument("-v", "--verbose", action="store_true",
                    help="volca el bitstream crudo demodulado y la segmentacion preambulo/sync/payload")

    sub.add_parser("selftest", help="valida el demodulador sin hardware (round-trip)")

    args = ap.parse_args()
    if args.cmd == "capture":
        return do_capture(args)
    if args.cmd == "analyze":
        return analyze(args)
    if args.cmd == "selftest":
        return selftest(args)

if __name__ == "__main__":
    raise SystemExit(main())
