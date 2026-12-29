"""Logo nel bordo basso (versione REU): dal piano originale Amiga (dati/logo/logo_amiga.bin, 320x57) fa i blocchi sprite
del logo tutto acceso, a puntini. 7 sprite larghi il doppio, 2 file: 36 righe utili (7-42 del piano)."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRIMA, RIGHE, BYTE = 7, 36, 21
SPECCHIO = 198                  # riga piu' bassa a cui arrivano i bob: la riga r del riflesso e' la riga SPECCHIO-2r dei bob
SPOSTA = 4                      # il primo sprite comincia 4 punti a sinistra dello schermo (X = 20, come lo scroller)

def blocchi():
    p = open(os.path.join(ROOT, 'dati/logo/logo_amiga.bin'), 'rb').read()
    bit = lambda x, y: 0 <= x < 320 and p[y * 40 + (x >> 3)] >> (7 - (x & 7)) & 1
    b = [bytearray(64) for _ in range(14)]
    for r in range(RIGHE):
        for i in range(BYTE * 8):
            x = 2 * i - SPOSTA
            if (i + r) & 1 == 0 and (bit(x, r + PRIMA) or bit(x + 1, r + PRIMA)):
                c = i >> 3; b[c // 3 + 7 * (r // 21)][r % 21 * 3 + c % 3] |= 128 >> (i & 7)
    return b

def genera():
    b = blocchi()
    d = b''.join(b)
    t = '; generato da strumenti/genera_logo.py: 7 blocchi per le righe 0-20, 7 per le righe 21-35\n'
    for i in range(0, len(d), 16): t += '    !byte ' + ','.join('$%02x' % x for x in d[i:i+16]) + '\n'
    open(os.path.join(ROOT, 'src/logo/logo_acceso.inc'), 'w').write(t)

if __name__ == '__main__': genera()
