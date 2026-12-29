"""Costruisce il demo dal sorgente.
uso: python3 strumenti/costruisci.py [stock|reu|tutto]   (dalla cartella principale)
Uscite in build/:
  stock: IC_STOCK.d64                      (C64 + 1541, Krill)
  reu:   IC_REU.reu + IC_REU.prg + IC_REU.d64   (C64 + REU 16 MB precaricata)"""
import os, re, subprocess, sys, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d64
import genera_logo, genera_rombo, genera_bob, taglia_scene, sovrapposizioni
import genera_depacker

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(ROOT, 'build')
os.makedirs(B, exist_ok=True)

# I file d0-d10 sono pezzi consecutivi dell'immagine di memoria (fissati dal disco originale).
DFILE = [(0x0800, 0x1e39), (0x1e39, 0x3472), (0x3472, 0x4aab), (0x4aab, 0x60e4), (0x60e4, 0x771c),
         (0x771c, 0x8d55), (0x8d55, 0xa38e), (0xa38e, 0xb9c7), (0xb9c7, 0xd000), (0xe000, 0xfff7),
         (0x0400, 0x0800)]
IMG_BASE = 0x0400
SCENE = [('a', 17), ('b', 25), ('e', 19), ('n', 40), ('p', 16), ('q', 14)]
TESTO_REU = 0x1f000   # testo dello scroller nell'immagine REU (vedi src/scroller/testo_reu.a)
FRAMES = 24     # fotogrammi per pagina della percentuale AmigaDOS nella versione REU: ~15 s


def acme(src, out, fmt='cbm', defs=()):
    cmd = ['acme', '-f', fmt, '-o', out] + ['-D%s' % d for d in defs] + [src]
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit('ACME: %s\n%s%s' % (src, r.stdout, r.stderr))
    return open(os.path.join(ROOT, out), 'rb').read()


def simboli(target):
    p = os.path.join(B, 'simboli.txt')
    subprocess.run(['acme', '-f', 'plain', '-DTARGET=%d' % (target == 'reu'), '-l', p, '-o', os.path.join(B, 'zone.bin'), 'src/main.a'],
                   cwd=ROOT, capture_output=True, check=True)
    s = dict(re.findall(r'(\w+)\s*=\s*\$([0-9a-f]+)', open(p).read()))
    os.remove(p); os.remove(os.path.join(B, 'zone.bin'))
    return {k: int(v, 16) for k, v in s.items()}


def immagine(target):
    img = acme('src/main.a', 'build/immagine_%s.bin' % target, 'plain', ['TARGET=%d' % (target == 'reu')])
    if len(img) != 0xfff7 - IMG_BASE:
        raise SystemExit('immagine di lunghezza inattesa: %d' % len(img))
    return img


pezzi_reu = []


def file_demo(target):
    sagome = genera_bob.genera(); genera_logo.genera(); genera_rombo.genera()
    pezzi_reu.clear()                    # sovrapposizioni dei bob: vanno in REU, gli indirizzi in un include
    testo, indici, resto = sovrapposizioni.genera(sagome, lambda a, d: pezzi_reu.append((a, d)))
    open(os.path.join(ROOT, 'src/bob/reu_indirizzi.inc'), 'w').write(testo)
    open(os.path.join(ROOT, 'src/bob/reu_strisce.inc'), 'w').write(indici)
    if target == 'reu': print('REU: grafica dei bob %d KB, liberi ancora %d KB' % (sum(len(d) for _, d in pezzi_reu) // 1024, resto // 1024))
    img = immagine(target)
    files = {}
    zz = taglia_scene.zone(target); tolti = 0
    for i, (a, e) in enumerate(DFILE):
        files['d%d' % i] = struct.pack('<H', a) + img[a - IMG_BASE:e - IMG_BASE]
    files['ic'] = acme('src/avvio/ic.a', 'build/ic.prg')
    files['kinst'] = acme('src/avvio/kinst.a', 'build/kinst.prg')
    for s, n in SCENE:
        for k in range(n):
            nm = '%s%02d' % (s, k)
            files[nm] = acme('scene/%s.a' % nm, 'build/scena_%s_%s.prg' % (nm, target), defs=['TARGET=%d' % (target == 'reu')])
            files[nm], t = taglia_scene.taglia(files[nm], zz); tolti += t
    print('%s: %d byte per i vecchi renderer tolti dalle scene' % (target, tolti))
    return img, files


def stock():
    img, files = file_demo('stock')
    import genera_caricamento_d64                       # la d64 ha il suo ic: la schermata della REU con percentuale e barra
    genera_caricamento_d64.genera()
    files['ic'] = acme('src/avvio/ic_d64.a', 'build/ic_d64.prg')
    disp, t18 = d64.allunga(os.path.join(ROOT, 'dati/disco/disposizione.json'),
                            open(os.path.join(ROOT, 'dati/disco/traccia18.bin'), 'rb').read(), 'ic', len(files['ic']))
    disk = d64.scrivi(disp, t18, files)
    open(os.path.join(B, 'IC_STOCK.d64'), 'wb').write(disk)
    return ['build/IC_STOCK.d64']


def senza_coda(prg):
    """file di scena fino al record di fine (indirizzo, quanti = 0), senza gli zeri dopo"""
    i = 2
    while prg[i + 2]: i += 3 + prg[i + 2]
    return prg[:i + 3]


def reu():
    import blocchi_mondo, musica_pronta
    img, files = file_demo('reu')
    stock_img = immagine('stock')
    names = []
    for s, n in [('d', 11)] + SCENE:
        names += ['d%d' % i if s == 'd' else '%s%02d' % (s, i) for i in range(n)]
    # immagine REU: directory (8 byte per file) + corpi dei file + ic + pacchetto di avvio + blocchi del mondo
    r = bytearray(len(names) * 8)
    for i, nm in enumerate(names):
        d = files[nm]
        if nm[0] != 'd': d = senza_coda(d)     # scene: la coda vuota serve solo alla disposizione del disco
        off = len(r)
        struct.pack_into('<HBHHB', r, i * 8, off & 0xffff, off >> 16, d[0] | d[1] << 8, len(d) - 2, 1)
        r += d[2:]
    ic = files['ic'][2:]
    ic_off = len(r)
    r += ic
    acme('src/caricatore/reu/reuload.a', 'build/reuload.bin', 'plain')
    inc = os.path.join(B, 'reu_offsets.inc')
    car = open(os.path.join(B, 'reuload.bin'), 'rb').read()
    i = car.find(bytes([0xc9, 5, 0x90]))        # cmp #CHUNK+1 : bcc : lda #CHUNK
    assert i > 0 and car[i + 4:i + 6] == bytes([0xa9, 4])
    attese = bytes.fromhex('2c11d010fb' '2c11d030fb' '2c11d010fb')
    assert ic[0x9fa - 0x801:][:15] == attese, 'ic: le attese dopo i file non sono dove previsto'
    open(inc, 'w').write('IC_REU = %d\nIC_LEN = %d\nCARICA_CMP = %d\nCARICA_BLOCCO = %d\nDEPA_REU = $fe000\n'
                         % (ic_off, len(ic), 0x200 + i + 1, 0x200 + i + 5))
    cp = acme('src/caricatore/reu/pacchetto_avvio.a', 'build/pacchetto_avvio.bin', 'plain')
    cp_off = len(r)
    r += cp
    open(inc, 'a').write('CPAK_REU = %d\nCPAK_LEN = %d\n' % (cp_off, len(cp)))
    prg = b'\x01\x08' + acme('src/caricatore/reu/prg_avvio.a', 'build/prg_avvio.bin', 'plain')
    if len(r) > 0x20000:
        raise SystemExit('immagine REU: i file superano i banchi 0-1')
    if len(r) > sovrapposizioni.FINE_FILE:
        raise SystemExit('immagine REU: i file arrivano a $%05x, oltre FINE_FILE' % len(r))
    if len(r) > TESTO_REU:
        raise SystemExit('immagine REU: i file arrivano oltre il testo dello scroller')
    r += bytes(TESTO_REU - len(r))
    testo = open(os.path.join(ROOT, 'dati', 'testo_scroller.bin'), 'rb').read()
    r += testo + testo[:300]       # dopo la fine di nuovo l'inizio: la finestra continua senza tagli
    r += bytes(0x20000 - len(r))
    r += blocchi_mondo.genera(stock_img, IMG_BASE)      # banchi 2-7
    assert len(r) == 512 * 1024
    for a, d in pezzi_reu:
        b = a >> 16
        if b > 1 and any(sovrapposizioni.mondo(b, p) for p in range(a >> 8 & 255, (a + len(d) - 1 >> 8 & 255) + 1)) or b < 2 and any(r[a:a + len(d)]):
            raise SystemExit('REU: $%05x e\' gia\' occupato' % a)
        r[a:a + len(d)] = d
    r += bytes(512 * 1024)                 # banchi 8-15: le linee del rombo coi buchi
    def scrivi(a, d): r[a:a + len(d)] = d
    genera_rombo.buchi(scrivi)
    mappa, car = genera_depacker.caratteri()
    scrivi(0xfe000, mappa); scrivi(0xfe400, car)
    colpi = open(os.path.join(ROOT, 'dati/depacker_colpi.bin'), 'rb').read()
    assert len(colpi) <= 0x1000
    scrivi(0xfc000, colpi)
    depa = acme('src/caricatore/reu/depacker.a', 'build/depacker.bin', 'plain')
    assert len(depa) <= 0x800
    scrivi(0xfd000, depa)
    assert cp_off < len(r) and len(cp) < 0x800
    r += bytes(15 * 1024 * 1024)           # banchi 16-255: musica, riflesso del logo, immagini intere
    m = musica_pronta.genera(stock_img, IMG_BASE, simboli('stock'))
    scrivi(0x100000, m); assert len(m) <= 0x20000
    for a, d in sovrapposizioni.riflesso: scrivi(a, d)
    for a, d in sovrapposizioni.intere: scrivi(a, d)
    assert len(r) == sovrapposizioni.REU_FINE
    open(os.path.join(B, 'IC_REU.reu'), 'wb').write(r)
    open(os.path.join(B, 'IC_REU.prg'), 'wb').write(prg)
    p = os.path.join(B, 'IC_REU.d64')
    if os.path.exists(p):
        os.remove(p)
    subprocess.run(['c1541', '-format', 'invisible crime,ic', 'd64', p, '-write', os.path.join(B, 'IC_REU.prg'), 'ic'],
                   check=True, stdout=subprocess.DEVNULL)
    return ['build/IC_REU.reu', 'build/IC_REU.prg', 'build/IC_REU.d64']


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'tutto'
    out = []
    if what in ('stock', 'tutto'):
        out += stock()
    if what in ('reu', 'tutto'):
        out += reu()
    print('\n'.join(out))
