"""Verifica sul disco finito il layout richiesto da lib_posto."""
import pathlib
import sys
import re
import subprocess
from tempfile import TemporaryDirectory
root = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'strumenti'))
from disk import Disk

disk = Disk(root / 'build/IC_STOCK.d64')
ram = disk.mem()
with TemporaryDirectory(dir=root / 'build') as tmp:
    sym = pathlib.Path(tmp) / 'stock.sym'
    p = subprocess.run(['acme', '-DTARGET=0', '-f', 'plain', '-l', str(sym),
                        '-o', str(sym.with_suffix('.bin')), 'src/main.a'],
                       cwd=root, capture_output=True, text=True)
    if p.returncode:
        raise SystemExit(p.stderr)
    labels = dict((k, int(v, 16)) for k, v in
                  re.findall(r'^\s*(\w+)\s*=\s*\$([a-fA-F0-9]+)', sym.read_text(), re.M))

def check(ok, msg):
    if not ok:
        raise SystemExit('controllo: ' + msg)

def operand(addr, op, val):
    check(ram[addr:addr+3] == bytes((op, val & 255, val >> 8)),
          'operando inatteso a $%04X' % addr)

base = labels['mappe']
check(base == 0xf258 and labels['mappe_volto'] == 0x9c58, 'mappe disallineate')
src = labels['mappe_palla']
check(ram[base:base+160] == ram[src:src+160], 'mappa palla')
for i in range(10):
    operand(labels['astra_destra']+29*i+2, 0xbe, base+80+8*i)
    for name, offset in [('piano_sin', 0), ('piano_des', 80)]:
        operand(labels[name]+7*i+2+(4 if i>=8 else 0), 0xbd, base+offset+8*i)

protected = set()
for i in range(64):
    start = ram[labels['st_lo']+i] + 256*ram[labels['st_hi']+i]
    protected.update(range(start, start+18))
check(len(protected) == 1152, 'strisce sovrapposte')
volto = set()
for i in range(32):
    start = ram[labels['v_lo']+i] + 256*ram[labels['v_hi']+i]
    check(start == (0x6801+i*18 if i < 24 else 0x7000+(i-24)*18), 'indirizzo striscia volto')
    volto.update(range(start, start+18))
check(len(volto)==576 and protected.isdisjoint(volto), 'sovrapposizione volto')
for fase in range(128):
    check(len({((fase+3*j)&127)&31 for j in range(18)})==18, 'collisione fase')
protected.update(volto)
check(labels['puli0']>>8 == (labels['puli0']+150)>>8, 'pulizia 0 fuori pagina')
for key, address in [('spec16',0x08a0), ('mira16',0xf7eb), ('mira_palla16',0xf7e0),
                     ('primo16',0xcf77), ('spec_passo',0x3215)]:
    check(labels[key]==address, 'spostamento '+key)
for start, stop in [(0x8a0,0x8b1), (0xf780,0xf800), (0xf800,0xfa00), (0x7cf3,0x7d33), (0xcf5e,0xcf80),
                    (0x9784, 0x97be), (0xba2a, 0xbadb), (0xbae0, 0xbae1),
                    (0xf220,0xf248), (base,base+160), (0xbf4a,0xbfca), (0xb48c,0xb4cc)]:
    protected.update(range(start,stop))
count = 0
for name, *_ in disk.entries():
    if not re.fullmatch('[abenpq][0-9]{2}',name):
        continue
    count += 1
    data = disk.read(name)
    p = 2
    while data[p+2]:
        start = int.from_bytes(data[p:p+2], 'little')
        size = data[p+2]
        check(protected.isdisjoint(range(start,start+size)), 'conflitto in '+name)
        p += 3+size
check(count == 131, 'numero scene inatteso')
print('Controllo OK - 30 operandi, 64 strisce palla e 32 volto, 131 scene')
