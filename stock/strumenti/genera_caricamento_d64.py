"""Schermata di caricamento della d64: la finestra AmigaDOS della versione REU (genera_depacker.py), con in piu'
"LOADING... 000%" e la barra. Scrive build/caricamento_d64.bin (RLE per ic_d64.a: $d000-$dfff) e build/caricamento_d64.inc.
$d000 schermo, $d400 la routine della percentuale (caricamento_d64.a), $d800 i caratteri (bit invertiti, come nella REU)."""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
import genera_depacker as g
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
g.G['5'] = '#####|#....|####.|....#|....#|#...#|.###.'
g.G['%'] = '##...|##..#|...#.|..#..|.#...|#..##|...##'
g.G['G'] = '.###.|#...#|#....|#.###|#...#|#...#|.###.'
RIGA_PC, COL_PC = 17, 11          # tre cifre, una per cella
RIGA_BAR, COL_BAR, N_BAR = 19, 4, 32

def disegno():
    b = g.disegna()
    px = [[b[(y // 8 * 40 + x // 8) * 8 + y % 8] >> (7 - x % 8) & 1 for x in range(320)] for y in range(200)]
    def box(x0, y0, x1, y1):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): px[y][x] = 1
    def scrivi(x, y, s):
        for c in s:
            for j, r in enumerate(g.G[c].split('|')):
                for i, p in enumerate(r):
                    if p == '#': px[y + j][x + i] = 1
            x += 6
    scrivi(24, 136, 'LOADING...')                      # come le altre righe
    scrivi(113, 136, '%')
    box(31, 152, 288, 152); box(31, 159, 288, 159); box(31, 152, 31, 159); box(288, 152, 288, 159)  # bordo attaccato al pieno   # tutta nella riga 19
    return px

def cella(px, cx, cy):
    return bytes(255 - sum(px[cy * 8 + j][cx * 8 + i] << (7 - i) for i in range(8)) for j in range(8))

def genera():
    px = disegno()
    celle = [cella(px, cx, cy) for cy in range(25) for cx in range(40)]
    u = [bytes([255] * 8)]
    for c in celle:
        if c not in u: u.append(c)
    mappa = [u.index(c) for c in celle]
    def nuovo(c):
        u.append(c); return len(u) - 1
    cifre = []
    for d in '0123456789':
        q = [[0] * 8 for _ in range(8)]
        for j, r in enumerate(g.G[d].split('|')):
            for i, p in enumerate(r):
                if p == '#': q[j][i + 1] = 1
        cifre.append(nuovo(bytes(255 - sum(q[j][i] << (7 - i) for i in range(8)) for j in range(8))))
    vuoto = mappa[RIGA_BAR * 40 + COL_BAR]                       # cella della barra vuota: solo i bordi sopra e sotto
    parti = [vuoto] + [nuovo(bytes([0] + [(0xff >> (2 * n)) & 0xff] * 6 + [0])) for n in (1, 2, 3)]
    pieno = nuovo(bytes(8))
    assert len(u) <= 256, len(u)
    for k in range(3): mappa[RIGA_PC * 40 + COL_PC + k] = cifre[0]
    img = bytearray(4096)
    img[0:1000] = bytes(mappa)
    inc = ['; generato da strumenti/genera_caricamento_d64.py', 'CAR_CIFRA0 = %d' % cifre[0],
           'CAR_VUOTO = %d' % vuoto, 'CAR_PARTE1 = %d' % parti[1], 'CAR_PARTE2 = %d' % parti[2], 'CAR_PARTE3 = %d' % parti[3], 'CAR_PIENO = %d' % pieno,
           'CAR_PC = $%04x' % (0xd000 + RIGA_PC * 40 + COL_PC), 'CAR_BAR = $%04x' % (0xd000 + RIGA_BAR * 40 + COL_BAR),
           'CAR_NBAR = %d' % N_BAR, 'CAR_CARATTERI = %d' % len(u)]
    open(os.path.join(ROOT, 'build/caricamento_d64.inc'), 'w').write('\n'.join(inc) + '\n')
    r = subprocess.run(['acme', '-f', 'plain', '-o', 'build/caricamento_d400.bin', 'src/avvio/caricamento_d64.a'], cwd=ROOT,
                       capture_output=True, text=True)
    if r.returncode: raise SystemExit(r.stdout + r.stderr)
    cod = open(os.path.join(ROOT, 'build/caricamento_d400.bin'), 'rb').read()
    assert len(cod) <= 0x400
    img[0x400:0x400 + len(cod)] = cod
    img[0x800:0x800 + 8 * len(u)] = b''.join(u)
    open(os.path.join(ROOT, 'build/caricamento_d64.bin'), 'wb').write(rle(bytes(img)))
    return len(u)

def rle(b):
    """come il decompattatore di ic: 0 = fine, $80+n = n volte il byte dopo, n = n byte cosi' come sono"""
    o = bytearray(); i = 0
    while i < len(b):
        j = i
        while j < len(b) and b[j] == b[i] and j - i < 127: j += 1
        if j - i >= 3:
            o += bytes([0x80 | (j - i), b[i]]); i = j; continue
        k = i
        while k < len(b) and k - i < 127 and not (k + 2 < len(b) and b[k] == b[k + 1] == b[k + 2]): k += 1
        o += bytes([k - i]) + b[i:k]; i = k
    return bytes(o) + b'\0'

if __name__ == '__main__':
    print('caratteri', genera())
