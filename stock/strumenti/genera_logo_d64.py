"""Logo della d64: il logo Amiga (righe 7-35 del piano) ristretto a 18 righe, in 7 sprite hires allargati sparsi nel banco video.
Spento = un punto si' e uno no, a scacchiera."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLOCCHI = (0x4b80, 0x4bc0, 0x65c0, 0x74c0, 0x7fc0, 0x4fc0, 0x6d40)
PRIMA, ULTIMA, RIGHE = 7, 35, 18
def pieno():
    p = open(os.path.join(ROOT, 'dati/logo/logo_amiga.bin'), 'rb').read()
    bit = lambda x, y: x < 320 and p[y * 40 + (x >> 3)] >> (7 - (x & 7)) & 1
    pt = lambda x, y: bit(x * 2, y) or bit(x * 2 + 1, y)
    r = []
    for n in range(RIGHE):
        a = PRIMA + n * (ULTIMA + 1 - PRIMA) / RIGHE; b = PRIMA + (n + 1) * (ULTIMA + 1 - PRIMA) / RIGHE
        q = []
        for x in range(168):
            t = sum(max(0, min(b, y + 1) - max(a, y)) * pt(x, y) for y in range(int(a), min(int(b) + 1, 57)))
            q.append(t >= (b - a) * .5)
        r.append(q)
    return r
def blocchi(spento=True):
    b = [bytearray(64) for _ in range(7)]
    for y, q in enumerate(pieno()):
        for x, v in enumerate(q):
            if v and not (spento and (x + y) & 1): b[x // 24][y * 3 + (x % 24 >> 3)] |= 128 >> (x & 7)
    return b
def genera():
    t = '; generato da strumenti/genera_logo_d64.py\n'
    for i, (a, b) in enumerate(zip(BLOCCHI, blocchi())):
        t += f'* = ${a:04x}\nLOGO_B{i}\n' + ''.join('        !byte ' + ','.join(f'${v:02x}' for v in b[k:k + 16]) + '\n' for k in range(0, 64, 16))
    open(os.path.join(ROOT, 'src/logo/logo_d64.inc'), 'w').write(t)
if __name__ == '__main__':
    genera()
    for q in pieno(): print(''.join('.#'[v] for v in q))
