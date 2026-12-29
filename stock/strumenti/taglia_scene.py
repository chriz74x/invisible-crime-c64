"""Le scene aggiornano la memoria a record (indirizzo, quanti, byte; fine con quanti = 0). Molti record scrivevano
codice e tabelle dei vecchi renderer: dove adesso c'e' il motore nuovo si tagliano.
Il file resta lungo uguale (zeri in coda), cosi' la disposizione del disco non cambia."""
import os, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CICLO = (0x0887, 0x088a)        # jmp main_validate_snapshot: il ciclo principale non va riscritto

def zone(target):
    """Zone [inizio, fine) occupate da src/bob, ricavate assemblando sopra due fondi diversi:
    dove i due risultati coincidono c'e' il motore. Cosi' seguono il codice da sole."""
    m = open(os.path.join(ROOT, 'src/main.a')).read()
    i = m.index('!source "src/bob/dati_costanti.inc"'); r = []
    for v in (0, 255):
        open(os.path.join(ROOT, 'build/zone.a'), 'w').write(m[:i] + '\n* = $0400\n!fill $fbf7, %d\n' % v + m[i:])
        p = subprocess.run(['acme', '-f', 'plain', '-DTARGET=%d' % (target == 'reu'), '-o', 'build/zone.bin', 'build/zone.a'],
                           cwd=ROOT, capture_output=True, text=True)
        if p.returncode: raise SystemExit('zone: ' + p.stderr)
        r.append(open(os.path.join(ROOT, 'build/zone.bin'), 'rb').read())
    for f in ('zone.a', 'zone.bin'): os.remove(os.path.join(ROOT, 'build', f))
    z = [CICLO]; s = None
    for k in range(len(r[0]) + 1):
        c = k < len(r[0]) - 1 and r[0][k] == r[1][k]
        if c and s is None: s = k
        if not c and s is not None: z.append((s + 0x400, k + 0x400)); s = None
    return z

def taglia(prg, zz):
    """prg = file di scena con i 2 byte di caricamento; torna (file, byte tolti)"""
    d = prg[2:]; out = bytearray(); i = 0; tolti = 0
    while i + 3 <= len(d) and d[i + 2]:
        a, n = d[i] | d[i+1] << 8, d[i+2]; b = d[i+3:i+3+n]; i += 3 + n; j = 0
        while j < n:
            fuori = lambda x: not any(lo <= x < hi for lo, hi in zz)
            if not fuori(a + j): j += 1; tolti += 1; continue
            k = j
            while k < n and fuori(a + k): k += 1
            out += bytes(((a + j) & 255, (a + j) >> 8, k - j)) + b[j:k]; j = k
    out += bytes(3)
    if len(out) > len(d): raise SystemExit('scena piu lunga dopo il taglio')
    return prg[:2] + bytes(out) + bytes(len(d) - len(out)), tolti
