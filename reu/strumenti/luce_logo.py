"""Riflesso dei bob sotto la riga blu: i bob interi capovolti e alti la meta', con il logo in viola dentro di loro.
Tre strati, dal fondo:
  - il fondo $d021, del colore dei bob;
  - il logo, viola: due file da 7 sprite hires allargati (punti da 2x1). Non cambia mai: i blocchi stanno nell'immagine del programma;
  - la maschera nera: il byte $7fff che il VIC ripete nel bordo aperto. La REU lo riscrive a OGNI ciclo (logo_giro in
    src/logo/logo.a), quindi ogni colonna di 8 pixel ha il suo: contorno dei bob e scacchiera sono precisi al pixel.
La riga r del riflesso e' la riga SPECCHIO-2r dei bob. Nella REU c'e' solo la maschera, una per sagoma, onda e passo: CICLI byte per
riga, i primi TESTA e quelli fuori dallo schermo neri.
Fino a UNA righe basta la prima fila di sprite e un trasferimento solo, lungo quanto serve. Con piu' righe la REU si ferma sulla
riga UNA-1 (FERMA colonne scritte) per lasciare alla CPU il cambio dei puntatori, e riparte sulla riga dopo dalla colonna RIPARTE:
in mezzo resta fermo l'ultimo byte. Il secondo trasferimento e' lungo $0202 o $0303, che alla CPU costa un registro solo."""
import json, os
import genera_logo as l
ROOT = l.ROOT
CICLI = 47                      # byte che la REU scrive in una riga con 7 sprite accesi
TESTA = 2                       # byte prima della colonna 0 della prima riga
UNA = 20
FERMA = 28                       # colonne della riga UNA-1; poi un byte che resta fermo
RIPARTE = -2                      # con FERMA 28 la REU riparte al ciclo 12 della riga UNA = colonna -2, nel bordo (trace in VICE; colonna c = ciclo 14+c)
LUCE = {'palla': (1, 2)}        # valori dei bob che nel riflesso hanno i punti fitti
def sagoma(n): return json.load(open(os.path.join(ROOT, 'dati/bob', n + '.json')))

def logo():
    """per ogni riga, un intero di 320 bit: i pixel del logo (il bit 319 e' quello a sinistra)"""
    p = open(os.path.join(ROOT, 'dati/logo/logo_amiga.bin'), 'rb').read()
    return [int.from_bytes(p[(r + l.PRIMA) * 40:(r + l.PRIMA + 1) * 40], 'big') for r in range(l.RIGHE)]

def _largo(bit, n):             # ogni bit due volte
    o = 0
    for i in range(n):
        if bit >> i & 1: o |= 3 << 2 * i
    return o

_sag = {}
def _righe(s, luce):
    k = id(s), luce
    if k not in _sag:
        f = lambda t: [_largo(sum(1 << 15 - x for x in range(16) if t(r[x])), 16) for r in s]
        _sag[k] = (f(lambda v: v), f(lambda v: v in luce))
    return _sag[k]

TUTTO = (1 << 320) - 1
PARI = sum(1 << 319 - x for x in range(0, 320, 2))       # il pixel a sinistra di ogni paio
SCACCHI = [sum(1 << 319 - x for x in range(r & 1, 320, 2)) for r in (0, 1)]
def record(L, s, luce, bob):
    """bob = (x in pixel, altezza) da quello dietro a quello davanti"""
    piena, chiara = _righe(s, luce); pieno = []; fitto = []
    for r in range(l.RIGHE):
        p = c = 0
        for x0, y0 in bob:
            y = l.SPECCHIO - 2 * r - y0
            if not 0 <= y < len(s) or not piena[y]: continue
            sh = 320 - 32 - x0
            a, b = (piena[y] << sh, chiara[y] << sh) if sh >= 0 else (piena[y] >> -sh, chiara[y] >> -sh)
            p |= a; c = c & ~a | b
        pieno.append(p); fitto.append(c)
    acceso = []
    for r in range(l.RIGHE):
        sc = pieno[r] & SCACCHI[r & 1]; vi = sc & L[r]           # il punto della scacchiera decide il colore del suo paio di pixel
        # paio di pixel: bit alto e basso; se c'e' il viola, tutti e due i pixel sono del viola
        alto = vi & PARI; basso = vi & PARI >> 1; vv = alto | alto >> 1 | basso | basso << 1
        acceso.append(sc | fitto[r] & ~L[r] & ~vv)
    ult = max((r for r in range(l.RIGHE) if acceso[r]), default=-1) + 1
    if not ult: return None
    righe = [(a ^ TUTTO).to_bytes(40, 'big') for a in acceso]
    # una riga si' e una no: nere le righe dispari (raster 255, 257 ... 273: anche quella in cui la REU resta ferma)
    righe = [b'\xff' * 40 if r % 2 else x for r, x in enumerate(righe)]
    fuori = b'\xff' * (CICLI - 40)
    if ult <= UNA:
        m = b'\xff' * TESTA + b''.join(x + fuori for x in righe[:ult])
        return m, len(m), 1
    # il byte fermo: quello che sbaglia meno pixel sulle colonne che restano scoperte
    scop = righe[UNA - 1][FERMA:] + righe[UNA][:max(RIPARTE, 0)]
    # bit per bit il valore piu' frequente sulle colonne che restano ferme (tutte sulla riga UNA-1: un retino solo)
    fermo = 0xff                 # la riga UNA-1 (raster 273) e' nera
    m1 = b'\xff' * TESTA + b''.join(x + fuori for x in righe[:UNA - 1]) + righe[UNA - 1][:FERMA] + bytes([fermo])
    m2 = (b'\xff' * -RIPARTE + righe[UNA] if RIPARTE < 0 else righe[UNA][RIPARTE:]) + fuori + b''.join(x_ + fuori for x_ in righe[UNA + 1:ult])
    x = 2 if len(m2) <= 0x202 else 3
    assert len(m2) <= x * 0x101
    return m1 + m2.ljust(x * 0x101, b'\xff'), len(m1), x

def sprite(L):
    """i 14 blocchi del logo. Di ogni paio di pixel la scacchiera ne accende uno solo: conta quello"""
    b = [bytearray(64) for _ in range(14)]
    for r in range(l.RIGHE):
        k, q = (0, r + 1) if r < UNA else (7, r - UNA)          # la riga 0 della prima fila sta sotto la maschera nera
        for x in range(r & 1, 320, 2):
            if L[r] >> 319 - x & 1:
                j = (x >> 1) + l.SPOSTA // 2; c = j >> 3
                b[k + c // 3][q * 3 + c % 3] |= 128 >> (j & 7)
    t = "; generato da strumenti/luce_logo.py: il logo, due file da 7 sprite\n"
    for nome, bl in (('LOGO_1', b[:7]), ('LOGO_2', b[7:])):
        d = b''.join(bl); t += f'* = {nome}\n' + ''.join('        !byte ' + ','.join('$%02x' % v for v in d[i:i + 16]) + '\n' for i in range(0, len(d), 16))
    open(os.path.join(ROOT, 'src/logo/logo_sprite.inc'), 'w').write(t)
