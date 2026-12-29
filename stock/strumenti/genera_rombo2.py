"""Rombo della d64: cinque linee in 2 sprite multicolor allargati (24 punti da 4 pixel). 10 = scura (colore dello sprite), 11 = chiara ($d026)."""
import os
from genera_rombo import riga, ROOT
LINEE = ((0, 4), (5, 8), (10, 12), (15, 8), (20, 4))        # riga, mezza lunghezza in punti
CHIARI = {4: 1, 8: 3, 12: 4}
def blocchi():
    b = [bytearray(64) for _ in range(2)]
    for y, w in LINEE:
        for d in riga(w, round(w * .5)):
            for x in (12 + d, 11 - d):
                b[x // 12][y * 3 + (x % 12 >> 2)] |= (3 if d < CHIARI[w] else 2) << 6 - 2 * (x & 3)
    return b
def genera():
    t = '; generato da strumenti/genera_rombo2.py\n* = ROMBO_BLOCCHI\n'
    for b in blocchi(): t += ''.join('        !byte ' + ','.join(f'${v:02x}' for v in b[i:i + 16]) + '\n' for i in range(0, 64, 16))
    open(os.path.join(ROOT, 'src/rombo/rombo2_dati.inc'), 'w').write(t)
if __name__ == '__main__':
    genera()
    for y in range(21): print(''.join('.?o#'[b[y*3+(x>>2)] >> 6-2*(x&3) & 3] for b in blocchi() for x in range(12)))
