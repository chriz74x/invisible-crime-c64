# genera src/logo/logo_d64.inc: titolo intero (righe 7-42 del piano), due file di 7 sprite allargati
import os
p=open('dati/logo/logo_amiga.bin','rb').read()
def bit(x,y):
    if x>=320 or (y>=36 and (x<185 or x>=232)): return 0      # via la scritta piccola
    return p[y*40+(x>>3)]>>(7-(x&7))&1
def blocco(k,y0,n):
    b=bytearray(n*3)
    for r in range(n):
        for c in range(24):
            x=2*(24*k+c)
            if bit(x,y0+r) or bit(x+1,y0+r): b[r*3+(c>>3)]|=128>>(c&7)
    return bytes(b)
def righe(b): return ''.join('        !byte '+','.join(f'${v:02x}' for v in b[i:i+16])+'\n' for i in range(0,len(b),16))
t='; titolo per la luce a raster (gen_luce)\n'
for i,a in enumerate((0x4b80,0x4bc0,0x65c0,0x74c0,0x7fc0,0x4fc0,0x6d40)): t+=f'* = ${a:04x}\nLOGO_B{i}\n'+righe(blocco(i,7,21))
for i,a in enumerate((0xb5a3,0xfc00,0x28b4,0xfc7c,0xfcac,0xe979,0xfc2d)): t+=f'* = ${a:04x}\nLU_S{i}\n'+righe(blocco(i,28,15))
open('src/logo/logo_d64.inc','w').write(t)
