"""Dalle sagome in dati/bob/*.json (righe di 16 punti multicolor, valori 0-3) genera src/bob/dati_*.inc:
caratteri gia' spostati negli 8 allineamenti verticali, maschere e mappe. Si lancia da costruisci.py."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def b8(p): return p[0] << 6 | p[1] << 4 | p[2] << 2 | p[3]
def maschera(g): return bytes(sum(0 if b >> k & 3 else 3 << k for k in (0, 2, 4, 6)) for b in g)

def prepara(nome, meta, prima=None):
    s = json.load(open(os.path.join(ROOT, 'dati/bob', nome + '.json')))
    a = min(i for i, r in enumerate(s) if any(r)); b = max(i for i, r in enumerate(s) if any(r)) + 1
    if prima is not None: a = prima
    s = s[a:b]; h = len(s); gl = [bytes(8)]; mappe = []
    for m in range(meta):
        celle = [[0] * 8 for _ in range(10)]
        for sh in range(8):
            r = [(0, 0)] * sh + [(b8(x[m*8:m*8+4]), b8(x[m*8+4:m*8+8])) for x in s] + [(0, 0)] * (40 - h - sh)
            for c in range(10):
                g = bytes(r[(c // 2) * 8 + i][c % 2] for i in range(8))
                if g not in gl: gl.append(g)
                celle[c][sh] = gl.index(g)
        mappe.append(celle)
    # caratteri opachi in fondo: al motore basta un confronto
    op = [i for i, g in enumerate(gl) if maschera(g) == bytes(8)]
    ordine = [i for i in range(len(gl)) if i not in op] + op
    nuovo = {v: i for i, v in enumerate(ordine)}
    gl = [gl[i] for i in ordine]
    mappe = [[[nuovo[v] for v in c] for c in m] for m in mappe]
    return dict(prima=a, righe=h, glifi=gl, opachi=len(gl) - len(op), mappe=mappe)

def righe(dati):
    dati = list(dati)
    return ''.join(' !byte ' + ','.join('$%02x' % x for x in dati[i:i+16]) + '\n' for i in range(0, len(dati), 16))

# Primo codice di ogni sagoma nel set. La banana sta in fondo, palla e volto in cima: durante le banane
# i caratteri di palla o volto restano al loro posto e al ritorno non si ricaricano.
BASE = {'palla': 256 - 116, 'volto': 256 - 130, 'banana': 1}

# Forme intermedie fra palla e banana (solo REU), con la prima riga da cui si disegnano: 2 come la palla o 0 come la banana
MORPH = {'morph_%02d' % f: 2 if f < 12 else 0 for f in range(9, 15)}
BASE.update({n: BASE['palla'] for n in MORPH})

# Blocchi di memoria che nessun altro usa, per il codice delle coppie che non sta in fondo a speculare.a
BLOCCHI = [(0x1cfc, 0x1eb9), (0x1aad, 0x1c0a), (0x17ff, 0x1892), (0x2139, 0x21ec), (0x2810, 0x28eb),
           (0x4905, 0x4b01), (0x0ff1, 0x10f6), (0xe3b0, 0xe508), (0xf328, 0xf3f0), (0x6000, 0x625b),
           (0xbe00, 0xbec1), (0x93a2, 0x942e), (0x9637, 0x96c8), (0xb550, 0xb5dc), (0x7c08, 0x7c6e), (0xeb00, 0xeb60),
           (0xff08, 0xfff6)]
CODA = 0x3f70

def coppie(celle):
    """Una banana scritta in due colonne in un colpo solo: X e Y = colonna + 40*riga dentro la fascia di 6 righe.
    Una routine per buffer, fascia (righe 0-5, 6-11, 12-17, 18-20, piu' la 21) e allineamento verticale."""
    r = {}
    for b in (0, 1):
        for z in range(5):
            for sh in range(8 if z < 4 else 1):
                t = f"cop{b}_{z}{sh}"; base = 0x4000 + 0x400 * b + 240 * z if z < 4 else 0x4000 + 0x400 * b + 840
                c = sorted((celle[j][sh], j) for j in range(10) if z < 4 or j < 8)
                testo = t + '\n'; prec = None; n = 1
                for v, j in c:
                    if v != prec: testo += f'        lda #${v:02x}\n'; n += 2; prec = v
                    a = base + (j >> 1) * 40 + (j & 1)
                    testo += f'        sta ${a:04x},x\n        sta ${a:04x},y\n'; n += 6
                r[t] = (n, testo + '        rts\n')
    out = '!zone bob_coppie\n'; resto = dict(r)
    for a, e in BLOCCHI:                        # prima i blocchi sparsi
        out += f'* = ${a:04x}\n'; p = a
        for t in sorted(resto, key=lambda t: -resto[t][0]):
            if p + resto[t][0] <= e: out += resto[t][1]; p += resto[t][0]; del resto[t]
        out += f'!if * > ${e:04x} {{ !error "coppie: ", * }}\n'
    out += '* = spec_fine\n' + ''.join(v[1] for v in resto.values()) + f'!if * > ${CODA+1:04x} {{ !error "coppie, coda: ", * }}\n'
    nomi = [f'cop{{}}_{z}{sh}' for z in range(4) for sh in range(8)] + ['cop{}_40']
    tab = ''
    for b in (0, 1):
        for lh in '<>':
            tab += f"cop{b}_{'lo' if lh == '<' else 'hi'} !byte " + ','.join(lh + n.format(b) for n in nomi) + '\n'
    open(os.path.join(ROOT, 'src/bob', 'coppie_indirizzi.inc'), 'w').write('; generato da strumenti/genera_bob.py\n' + tab)
    return out

# Pezzetti di memoria liberi nella versione stock: ognuno contiene uno o piu' blocchi da 64 byte
PEZZETTI = [(0x1700, 0x1747), (0x4800, 0x48f5), (0x7cb3, 0x7d0d), (0x83ab, 0x8400), (0x84fb, 0x854c), (0x9688, 0x96c8),
            (0x9d3f, 0x9d8c), (0xae32, 0xae8a), (0xcac1, 0xcbc0), (0xcede, 0xcf80), (0xe08e, 0xe0f0), (0xe758, 0xe800)]

def incroci(d, firme):
    """Versione stock: per ogni incrocio dei 35 (scarto di righe, allineamenti davanti/dietro) quali delle 10 celle
    vengono uguali al carattere davanti: li' non c'e' niente da comporre."""
    m = d['mappe'][0]; gl = lambda c: d['glifi'][c - BASE['banana']]
    blocchi = []
    for piano in (0, 1):
        for dr in range(-4, 5):
            t = bytearray(64)
            for sf in range(8):
                for sb in range(8):
                    if (dr, sf, sb) not in firme: continue
                    for j in range(10):
                        f = m[j][sf]; r = dr + (j >> 1); b = m[r * 2 + (j & 1)][sb] if 0 <= r <= 4 else 0
                        if f and b and f < d['opachi']:
                            k = maschera(gl(f))
                            if bytes((gl(b)[i] & k[i]) | gl(f)[i] for i in range(8)) == gl(f) and (j >> 3) == piano:
                                t[sf * 8 + sb] |= 1 << (j & 7)
            blocchi.append(bytes(t))
    out = '!zone bob_incroci\n'; k = 0
    for a, e in PEZZETTI:
        if k == len(blocchi): break
        out += f'* = ${a:04x}\n'
        while k < len(blocchi) and a + 64 <= e:
            out += f'uguali_{k}\n' + righe(blocchi[k]); k += 1; a += 64
    assert k == len(blocchi)
    return out

def gia_pronti(d, prima):
    """Palla: coppie (davanti, dietro) di colonne vicine il cui composito c'e' gia' fra i caratteri fissi.
    Righe spostate una dentro l'altra. tabella[punt[davanti] + dietro] = davanti senza bit 7 (bit 7 = 'vince il davanti', se no il dietro);
    da 1 a 11 = un altro carattere fisso, da lib_altri: solo per l'onda $942e, e solo dove nessuna coppia vera puo' sbagliarsi."""
    onde = json.load(open(os.path.join(ROOT, 'dati/bob/onde.json'))); b = BASE['palla']; P = {}; altri = {}; vere = set()
    gl = lambda c: d['glifi'][c - b]
    for n, h in onde.items():
        y = [v * 169 // 180 + prima for v in bytes.fromhex(h)]
        for q in range(128):
            f, r = y[q], y[(q + 3) & 127]
            for j in range(10):
                x = d['mappe'][1][j][f & 7]; k = (f >> 3) + (j >> 1) - (r >> 3)
                if not x or x >= d['opachi'] or not 0 <= k < 5: continue
                z = d['mappe'][0][k * 2 + (j & 1)][r & 7]
                if not z: continue
                vere.add((x, z))
                m = maschera(gl(x)); c = bytes((gl(z)[i] & m[i]) | gl(x)[i] for i in range(8))
                if c == gl(z): P[x, z] = 0
                elif c == gl(x): P[x, z] = 128
                elif c in d['glifi'] and n == '942e': altri[x, z] = b + d['glifi'].index(c)
    ris = sorted(set(altri.values()))
    if len(ris) > 11: raise SystemExit('coppie pronte: troppi altri')
    fr = {}; occ = {}; punt = {}; occ_vere = set()
    for x, z in list(P) + list(altri): fr.setdefault(x, []).append(z)
    for x in sorted({x for x, _ in vere}, key=lambda x: -len(fr.get(x, []))):
        z1 = fr.get(x, []); z2 = [z for a, z in vere if a == x]; t = -min(z2)
        # gli altri non hanno la firma del davanti: nessuna coppia vera deve finirci sopra per sbaglio
        while any(z + t in occ for z in z1) or any(occ.get(z + t, 99) < 12 for z in z2) \
           or any(z + t in occ_vere for (a, z) in altri if a == x): t += 1
        for z in z1: occ[z + t] = ris.index(altri[x, z]) + 1 if (x, z) in altri else (x & 127) | P[x, z]
        occ_vere.update(z + t for z in z2); punt[x] = t
    n = max(occ) + 1; vuoto = -b
    for x, z in vere:                           # prova: ogni coppia vera deve dare la risposta giusta
        v = occ.get(punt[x] + z, 0); a = altri.get((x, z)) or (P[x, z] and x or z if (x, z) in P else None)
        t = ris[v - 1] if 0 < v < 12 else (x if v & 128 else z) if v and v & 127 == x & 127 else None
        if t != a: raise SystemExit(f'coppie pronte: {x} {z} {t} {a}')
    return ('* = $6347\nlib_coppie\n' + righe(occ.get(i, 0) for i in range(n)) + '!if * > $6500 { !error "coppie pronte: ", * }\n* = $0b1e\n'
            + ''.join(f'lib_{nm}\n' + ''.join(f' !byte {op}(lib_coppie+({punt.get(x, vuoto)}))\n' for x in range(b, d['opachi'])) for nm, op in (('plo', '<'), ('phi', '>')))
            + 'lib_altri !byte 0,' + ','.join(map(str, ris)) + '\n!if * > $0c27 { !error "puntatori coppie: ", * }\n')

def genera():
    q = {n: prepara(n, m) for n, m in (('palla', 2), ('volto', 2), ('banana', 1))}
    q.update({n: prepara(n, 2, p) for n, p in MORPH.items()})
    assert q['palla']['prima'] == q['volto']['prima'] and q['palla']['righe'] == q['volto']['righe']
    out = lambda f, t: open(os.path.join(ROOT, 'src/bob', f), 'w').write('; generato da strumenti/genera_bob.py\n' + t)
    cost = ''
    for n, d in q.items():
        N = n.upper(); b = BASE[n]
        assert b + len(d['glifi']) - 1 <= 256
        d['glifi'] = d['glifi'][1:]             # il codice 0 (vuoto) e' comune
        d['mappe'] = [[[v and v + b - 1 for v in c] for c in m] for m in d['mappe']]
        d['opachi'] += b - 1
        if n in MORPH: continue                 # stanno solo nella REU
        cost += f'{N}_BASE = {b}\n'
        cost += f"{N}_N = {len(d['glifi'])}\n{N}_OPACHI = {d['opachi']}\n{N}_PRIMA = {d['prima']}\n{N}_RIGHE = {d['righe']}\n"
        out(f'dati_{n}_glifi.inc', righe(b''.join(d['glifi'])))
        out(f'dati_{n}_maschere.inc', righe(b''.join(maschera(g) for g in d['glifi'][:d['opachi'] - b])))
        out(f'dati_{n}_mappe.inc', righe(v for m in d['mappe'] for c in m for v in c))
    out('lib_coppie.inc', gia_pronti(q['palla'], q['palla']['prima']))
    out('dati_costanti.inc', cost)
    out('coppie.a', coppie(q['banana']['mappe'][0]))
    import sovrapposizioni
    out('incroci.a', incroci(q['banana'], sovrapposizioni.firme('banana')))
    return q

if __name__ == '__main__':
    for n, d in genera().items(): print(n, d['righe'], 'righe', len(d['glifi']), 'caratteri', d['opachi'], 'non opachi')
