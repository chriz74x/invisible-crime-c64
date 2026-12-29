"""Confronta le uscite della build con gli hash della versione verificata (riferimento/attesi.md5).
Dopo una modifica voluta il risultato e' DIVERSO: rifare le verifiche e aggiornare gli hash."""
import hashlib, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ok = True
for line in open(os.path.join(ROOT, 'riferimento', 'attesi.md5')):
    h, build, ref = line.split()
    got = hashlib.md5(open(os.path.join(ROOT, build), 'rb').read()).hexdigest()
    same = got == h
    ok &= same
    print('%-22s %s  (%s)' % (build, 'IDENTICO' if same else 'DIVERSO', ref))
sys.exit(0 if ok else 1)
