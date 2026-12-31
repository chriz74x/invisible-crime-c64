"""Le cinque linee a rombo: 4 sprite hires allargati. 0 = tratti chiari (al centro, sopra), 1-3 = tinta scura, affiancati.
Ogni linea e' piena al centro e si spezza in punti verso le punte; parte chiara, parte piena e lunghezza calano insieme."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINEE = ((0, 12), (5, 24), (10, 36), (15, 24), (20, 12))        # riga dello sprite, mezza lunghezza in punti (1 punto = 2 pixel)

def riga(w, pieno):
    """punti accesi, da 0 = centro"""
    o = set()
    for d in range(w):
        v = 1 if d < pieno else 1 - (d - pieno + .5) / (w - pieno)
        if d < pieno or (v > .66 and (d - pieno) % 4 != 3) or (.33 < v <= .66 and (d - pieno) % 2 == 0) or \
           (v <= .33 and (d - pieno) % 4 == 0): o.add(d)
    return o

def blocchi():
    b = [bytearray(64) for _ in range(4)]
    def punto(k, x, y): b[k][y * 3 + (x >> 3)] |= 128 >> (x & 7)
    # Le due matrici multicolor della stock occupano X 136..231.
    # Mantieni gli sprite hires e il mascheramento REU, due bit per punto stock.
    import re
    with open(os.path.join(ROOT, 'dati/rombo_stock.inc')) as f:
        stock = bytes(int(v,16) for v in re.findall(r'[$]([0-9a-fA-F]{2})', f.read()))
    assert len(stock) == 128
    for y in range(21):
        for x in range(24):
            c = stock[(x//12)*64+y*3+(x%12)//4] >> (6-2*(x%4)) & 3
            if not c: continue
            assert c in (2,3)
            for q in (12+2*x,13+2*x):
                if c == 3:
                    assert 24 <= q < 48
                    punto(0,q-24,y)
                else:
                    punto(1+q//24,q%24,y)
    assert all(not v or (k,i//3*3) in POSTI for k,sp in enumerate(b) for i,v in enumerate(sp))
    return b

# --- buchi: le linee senza i punti coperti dai bob, 48 byte per forma, onda e passo (rombo_buchi li copia in quest'ordine)
POSTI = [(k, y * 3) for k in range(4) for y, w in LINEE if k in (0, 2) or w > 12]
FORME = (('palla', 0), ('volto', 0), ('banana', 1), *((f'morph_{n:02d}', 0) for n in range(9, 15)), ('banana', 0))
X0, Y0 = 88, 32                         # punto dello schermo dei bob dove comincia il rombo (sprite a X 112, riga 83)
def buchi(scrivi):
    """banchi 8-15 della REU: (forma * 6 + onda) * 8192 + passo * 64: numero del disegno (2 byte) e disegno; la voce 60 e' senza bob"""
    import luce_logo, sovrapposizioni
    b = blocchi(); W = list(sovrapposizioni.onde().values())
    base = lambda k: 24 if k == 0 else 24 * (k - 1)          # punti dal bordo sinistro
    pieno = b''.join(bytes(b[k][o:o + 3]) for k, o in POSTI)
    numeri = {pieno: 0}                     # disegno -> numero, nei primi 2 byte del record
    rec = lambda s: (numeri.setdefault(s, len(numeri)).to_bytes(2, 'little') + s).ljust(64, b'\0')
    scrivi(0x80000 + 60 * 8192, rec(pieno) * 128)
    for f, (nome, doppi) in enumerate(FORME):
        m = luce_logo.sagoma(nome)
        for iw, w in enumerate(W):
            tutto = b''
            for p in range(128):
                alt = lambda n: w[(p + 3 * n) & 127] * 169 // 180
                P = [(16 * ((n + 1) % 20), alt(n)) for n in range(1, 20)] + [(16 * (19 - n), alt(n)) for n in range(3, 19)] if doppi \
                    else [(16 * n, alt(n)) for n in range(19)]
                coperti = {}
                for y, _ in LINEE:
                    c = 0                                   # 72 punti, il primo e' il bit 71
                    for x, y0 in P:
                        r = Y0 + y - y0
                        if 0 <= r < len(m):
                            for i, v in enumerate(m[r]):
                                q = (x - X0) // 2 + i
                                if v and 0 <= q < 72: c |= 1 << 71 - q
                    coperti[y] = c
                s = b''
                for k, o in POSTI:
                    v = coperti[o // 3] >> 48 - base(k) & 0xffffff
                    s += (int.from_bytes(b[k][o:o + 3], 'big') & ~v).to_bytes(3, 'big')
                tutto += rec(s)
            scrivi(0x80000 + (f * 6 + iw) * 8192, tutto)

def genera():
    t = '; generato da strumenti/genera_rombo.py\n'
    for k, b in [(f'{k}{s}', b) for s in ('', 'B') for k, b in enumerate(blocchi())]:
        if k in ('1B', '3B'): t += f'* = ROMBO_{k}+15\n        !byte ' + ','.join(f'${v:02x}' for v in b[15:48]) + '\n'; continue
        t += f'* = ROMBO_{k}\n' + ''.join('        !byte ' + ','.join(f'${v:02x}' for v in b[i:i + 16]) + '\n' for i in range(0, 64, 16))
    open(os.path.join(ROOT, 'src/rombo/rombo_dati.inc'), 'w').write(t)
    t = '; generato da strumenti/genera_rombo.py: le copie srotolate, X = 3 byte, Y = comando della REU\n'
    for s, n in (('', 'a'), ('B', 'b')):
        t += f'rombo_copia_{n}\n'; prima = None
        for k, o in POSTI:
            if k != prima: t += f'        lda #>ROMBO_{k}{s}\n        sta $df03\n'; prima = k
            t += f'        lda #<(ROMBO_{k}{s}+{o})\n        sta $df02\n        stx $df07\n        sty $df01\n'
        t += '        rts\n'
    open(os.path.join(ROOT, 'src/rombo/rombo_posti.inc'), 'w').write(t)
if __name__ == '__main__': genera()
