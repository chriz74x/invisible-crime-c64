"""Grafica gia' pronta per i bob della versione REU. La build la calcola e la mette negli spazi che i blocchi del
mondo non usano (pagine $30-$5f dei banchi 2-7, fine del banco 1).

IMMAGINI INTERE
  Per ogni sagoma (palla, volto, banana, forme 9-14, e a parte le 35 banane), onda e passo (0-127) un record: le righe di
  schermo che servono, poi i caratteri dal codice 1 in su. Le righe coprono anche dove i bob potevano essere fino a CODA
  passi prima, in qualunque modo: copiare l'immagine cancella quella vecchia. Palla, volto e banana portano solo i
  compositi (i caratteri fissi stanno in cima al set e si caricano una volta), le forme intermedie tutti i caratteri.
  L'indice sta a INTERE_REU, 8 byte per passo: indirizzo (3), posizione nello schermo (2), pezzi da 8 di schermo, caratteri."""
import json, os
import genera_bob as g
import genera_logo, luce_logo
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOMI = ('palla', 'volto', 'banana', *g.MORPH)
# Righe (pagine) dei blocchi del mondo che il demo puo' chiedere, per banco: le altre sono libere. Ricavate da plan
# (src/mondo/z8000.a) e controllate registrando ogni lettura in due giri. I banchi 4-5 servono solo con T >= 207.
def mondo(b, riga):
    if b in (2, 3): return riga < 0x27 or 0x80 <= riga < 0xa5 or riga >= 0xeb
    if b in (4, 5): return 0xeb <= riga < 0xf4
    return riga < 0x27 or riga >= 0xeb
def _buchi():
    o = []
    for b in range(2, 8):
        p = 0
        while p < 256:
            q = p
            while q < 256 and not mondo(b, q): q += 1
            if q > p: o.append(((b << 8 | p) << 8, (b << 8) + q << 8))
            p = q + 1
    return o
FINE_FILE = 0x14000              # banchi 0-1: prima ci sono i file del demo (lo controlla costruisci.py), dopo il testo
BUCHI = _buchi() + [(FINE_FILE, 0x1f000)]
CODA = 6                # frame coperti fra due usi dello stesso schermo
LUCE_REU = 0x120000      # indice del riflesso; come in config/build.inc
BASE_BANANA = 256 - 70   # primo codice della banana nel set (REU)
TUTTI = tuple(g.MORPH)   # queste portano con ogni immagine tutti i caratteri
INTERE_REU = 0x160000    # idem
REU_FINE = 0x1000000
intere = []              # (indirizzo, byte) dei banchi 22-127
riflesso = []            # (indirizzo, byte): dopo le immagini intere
altezza = lambda v: min(v, 179) * 169 // 180

def onde():
    o = {int(k, 16): bytes.fromhex(x) for k, x in json.load(open(os.path.join(ROOT, 'dati/bob/onde.json'))).items()}
    for k, w in o.items():
        if len(w) != 128 or max(w) > 179: raise SystemExit(f'onda ${k:04x}: servono 128 altezze da 0 a 179')
    return o

def firme(nome):
    """terne che i 35 incontrano davvero, da tutte le onde"""
    s = set()
    for w in onde().values():
        y = [altezza(v) for v in w]
        for p in range(128):
            for k in range(1, 9):
                f, b = y[(p + 3 * k) & 127], y[(p + 3 * (18 - k)) & 127]
                if abs((f >> 3) - (b >> 3)) <= 4: s.add(((f >> 3) - (b >> 3), f & 7, b & 7))
    return s

def sopra(d, base, f, b):
    m = g.maschera(d['glifi'][f - base]); x, y = d['glifi'][b - base], d['glifi'][f - base]
    return bytes((x[i] & m[i]) | y[i] for i in range(8))

def coppie_bob(n35):
    """(colonna doppia, passo) dei bob, da quello piu' dietro a quello davanti"""
    if not n35: return [(k, k) for k in range(18, -1, -1)]
    # due file speculari: a sinistra passa davanti la prima, a destra la seconda
    b = [((k + 1) % 20, k, (k + 1) % 20 > 10) for k in range(1, 20)] + [(19 - k, k, 19 - k <= 10) for k in range(18, 2, -1)]
    return [x[:2] for x in sorted(b, key=lambda x: not x[2])]

def genera(q, scrivi):
    """q = sagome da genera_bob; scrivi(indirizzo REU, byte). Torna il testo delle tabelle per ACME."""
    liberi = [list(x) for x in BUCHI]; gia = {}
    def posto(n, allinea=1):
        for h in liberi:
            a = (h[0] + allinea - 1) // allinea * allinea
            if a + n <= h[1] and a >> 16 == (a + n - 1) >> 16: h[0] = a + n; return a
        raise SystemExit("REU: non c'e' piu' posto per la grafica dei bob")
    def metti(x):                       # stessi byte, stesso posto
        if x not in gia: a = posto(len(x)); scrivi(a, x); gia[x] = a
        return gia[x]
    r = lambda n, v: f'{n} !byte ' + ','.join('$%02x' % x for x in v) + '\n'
    # --- caratteri fissi
    base_di = lambda n: BASE_BANANA if n == 'banana' else g.BASE[n]
    def spostato(n):                    # la banana qui sta in cima al set, non dal codice 1 come nella versione stock
        d = q[n]; k = base_di(n) - g.BASE[n]
        return dict(d, mappe=[[[v and v + k for v in c] for c in m] for m in d['mappe']], opachi=d['opachi'] + k)
    fis = [(0, 0) if n in TUTTI else (metti(b''.join(q[n]['glifi'])), len(q[n]['glifi'])) for n in NOMI]
    # --- immagini intere
    intere.clear(); su = [INTERE_REU + 0x10000]; W = list(onde()); indice = bytearray((len(NOMI) + 1) * len(W) * 1024); visti = {}
    finestre = {}                       # righe occupate a ogni passo, da qualunque sagoma larga
    for wp, w in onde().items():
        occ = []
        for p in range(128):
            y = [altezza(w[(p + 3 * k) & 127]) for k in range(20)]
            rr = [(v + q[n]['prima'] >> 3, v + q[n]['prima'] + q[n]['righe'] - 1 >> 3) for n in NOMI for v in y]
            occ.append((min(a for a, _ in rr), max(b for _, b in rr) + 1))
        finestre[wp] = [(min(occ[(p - z) & 127][0] for z in range(CODA + 1)), min(25, max(occ[(p - z) & 127][1] for z in range(CODA + 1)))) for p in range(128)]
    for t, nome in enumerate(NOMI + ('35',)):
        n35 = nome == '35'; nome = 'banana' if n35 else nome
        d = spostato(nome); base = base_di(nome); prima = d['prima']
        meta = [(d['mappe'][m], 2 * m) for m in range(len(d['mappe']))]
        for iw, (wp, w) in enumerate(onde().items()):
            for p in range(128):
                sch = [0] * 1000; car = []
                def codice(x):
                    if x not in car: car.append(x)
                    return car.index(x) + 1
                bob = coppie_bob(n35)
                for col, k in bob:
                    v = altezza(w[(p + 3 * k) & 127]) + prima
                    for m, dx in meta:
                        for j in range(10):
                            f = m[j][v & 7]; riga = (v >> 3) + (j >> 1)
                            if not f or riga > 24 or col * 2 + dx > 39: continue
                            c = riga * 40 + col * 2 + dx + (j & 1); b = sch[c]
                            gl = d['glifi'][f - base]
                            if b and f < d['opachi']:
                                ms = g.maschera(gl); gl = bytes((b[i] & ms[i]) | gl[i] for i in range(8))
                            sch[c] = gl
                fissi = {} if nome in TUTTI else {x: base + i for i, x in enumerate(d['glifi'])}
                su_, giu = finestre[wp][p]
                assert not any(sch[:su_ * 40]) and not any(sch[giu * 40:])
                cod = bytes((fissi[x] if x in fissi else codice(x)) if x else 0 for x in sch[su_ * 40:giu * 40])
                if len(car) >= (base if fissi else 256): raise SystemExit('immagine intera: troppi caratteri')
                car = car or [bytes(8)]
                rec = cod + b''.join(car)
                if rec not in visti:
                    if (su[0] & 0xffff) + len(rec) > 0x10000: su[0] = (su[0] >> 16) + 1 << 16      # non passa da un banco all'altro
                    if su[0] + len(rec) <= REU_FINE: visti[rec] = su[0]; intere.append((su[0], rec)); su[0] += len(rec)
                    else: metti(rec); visti[rec] = gia[rec]     # le ultime negli spazi liberi dei primi banchi
                a = visti[rec]; o = (t * len(W) + iw) * 1024 + p * 8
                indice[o:o + 8] = bytes((a & 255, a >> 8 & 255, a >> 16, su_ * 40 & 255, su_ * 40 >> 8, (giu - su_) * 5, len(car), 0))
    assert len(indice) <= 0x10000
    intere.append((INTERE_REU, bytes(indice)))
    print('immagini intere: %d, %d KB' % (len(visti), sum(map(len, visti)) >> 10))
    testo = '; generato da strumenti/sovrapposizioni.py: dove sta la grafica dei bob nella REU\n'
    testo += '; sagome: palla, volto, banana, forme intermedie 9-14\n'
    testo += ''.join(r(f'fissi_{n}', [x[0] >> s & 255 for x in fis]) for n, s in (('lo', 0), ('hi', 8), ('ba', 16)))
    testo += r('fissi_n', [x[1] for x in fis])
    # --- riflesso (luce_logo.py): una voce da 8 byte (indirizzo, 0 niente, 1 una fila, 2-3 due file, byte di maschera) e i record
    zero = metti(bytes(256))            # per pulire
    riflesso.clear(); L = luce_logo.logo(); luce_logo.sprite(L); voci = bytearray((len(NOMI) + 1) * len(W) * 1024); vr = {}
    for t, nome in enumerate(NOMI + ('35',)):
        n35 = nome == '35'; nome = 'banana' if n35 else nome
        sag = luce_logo.sagoma(nome); luci = luce_logo.LUCE.get(nome, ())
        for iw, w in enumerate(onde().values()):
            for p in range(128):
                pp = p & ~1 if nome in g.MORPH else p           # forme di passaggio: un disegno ogni due passi
                alt = lambda k: altezza(w[(pp + 3 * k) & 127])
                bob = [(16 * c, alt(k)) for c, k in coppie_bob(n35)]
                x = luce_logo.record(L, sag, luci, bob)
                if not x: continue
                x, lung, modo = x
                if x not in vr:
                    if (su[0] & 0xffff) + len(x) > 0x10000: su[0] = (su[0] >> 16) + 1 << 16
                    vr[x] = su[0]; riflesso.append((su[0], x)); su[0] += len(x)
                a = vr[x]; o = (t * len(W) + iw) * 1024 + p * 8
                voci[o:o + 6] = bytes((a & 255, a >> 8 & 255, a >> 16, modo, lung & 255, lung >> 8))
    print('riflesso fino a $%x' % su[0])
    if su[0] > REU_FINE: raise SystemExit('riflesso: oltre la REU')
    riflesso.append((LUCE_REU, bytes(voci)))
    print('riflesso: %d disegni, %d KB; REU libera in fondo %d KB' % (len(vr), sum(map(len, vr)) >> 10, REU_FINE - su[0] >> 10))
    tab = f'; generato da strumenti/sovrapposizioni.py: onde e tabelle, {len(W)} onde per ogni sagoma\nONDE = {len(W)}\n'
    tab += r('onda_lo', [x & 255 for x in W]) + r('onda_hi', [x >> 8 for x in W]) + r('sag_onde', [t * len(W) for t in range(len(NOMI) + 1)])
    tab += f'BASE_BANANA = {BASE_BANANA}\n'
    tab += 'REU_ZERI = $%05x\n' % zero
    return testo, tab, sum(h[1] - h[0] for h in liberi)
