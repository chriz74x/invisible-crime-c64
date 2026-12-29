"""Blocchi pronti del mondo per la versione REU (banchi 2-7 dell'immagine REU).
Si ricavano eseguendo la copia CPU della versione stock ($974a) per ogni riga e caso:
cosi' il DMA scrive esattamente quello che scriverebbe la CPU.
  banco 2 + riga blu/vuota (+1) + T>=207 (+2): meta' alta (Y=0)
  banco 6 + ultima riga alta >= 180 (+1):     meta' bassa (Y=64)
Ogni voce: 4 blocchi da 64 byte (sprite $4e40, $4ec0, $4f40, $72c0) a banco*64K + riga*256."""
from py65.devices.mpu6502 import MPU

DST = (0x4e40, 0x4ec0, 0x4f40, 0x72c0)


def _run(mem0, A, Yb, f66, t207, g):
    m = bytearray(mem0)
    for d in DST:
        m[d + Yb:d + Yb + 64] = bytes(64)
    m[0x66ff] = 1 if f66 else 0
    m[0x0c5a] = 210 if t207 else 150
    if Yb == 0:
        m[0x974f] = A ^ 1                  # ultima riga alta diversa: niente ritorno anticipato
    else:
        m[0x975c] = A ^ 1
        m[0x974f] = 200 if g else 100
    m[0x0400:0x0404] = bytes((0x20, 0x4a, 0x97, 0x00))     # JSR $974a / BRK
    cpu = MPU()
    cpu.memory = m
    cpu.pc, cpu.a, cpu.y, cpu.x, cpu.sp = 0x0400, A, Yb, 0, 0xf0
    for _ in range(20000):
        if cpu.pc == 0x0403:
            break
        cpu.step()
    else:
        raise SystemExit('copia del mondo: la CPU non torna')
    return b''.join(bytes(m[d + Yb:d + Yb + 64]) for d in DST)


def genera(stock_img, base):
    mem0 = bytearray(65536)
    mem0[base:base + len(stock_img)] = stock_img
    out = bytearray(6 * 65536)
    for A in range(256):
        for f66 in (0, 1):
            for t in (0, 1):
                b = 2 + f66 + 2 * t
                o = (b - 2) * 65536 + A * 256
                out[o:o + 256] = _run(mem0, A, 0, f66, t, 0)
        for g in (0, 1):
            b = 6 + g
            o = (b - 2) * 65536 + A * 256
            out[o:o + 256] = _run(mem0, A, 64, 0, 0, g)
    return bytes(out)
