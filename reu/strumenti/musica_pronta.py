"""Musica gia' suonata: si fa girare il player originale (dall'immagine stock) con py65 e si tiene quello che scrive nel SID.
Il brano si ripete ogni GIRO chiamate, tranne le prime ATTACCO. In REU un record da 24 byte per chiamata:
  registri 0-20 (tre voci), poi un byte con i bit 0-2 = la voce scrive due volte il registro 5 (attacco secco), due byte liberi.
$d417 e $d418 sono costanti. L'ordine delle scritture e' quello del player: 0 1 2 3 5 4 (5) 6 per voce."""
from py65.devices.mpu6502 import MPU
from py65.memory import ObservableMemory
GIRO, ATTACCO, LUNGO = 5184, 11, 24

def suona(img, base, simboli, quante):
    m = MPU(memory=ObservableMemory()); m.memory.write(base, list(img)); m.memory[1] = 0x35
    log = []; tocco = set()
    m.memory.subscribe_to_write(range(0xd400, 0xd419), lambda a, v: log.append((a & 31, v)))
    def chiama(pc, segna=False):
        m.pc = pc; m.sp = 0xfd; m.stPushWord(0xfff0 - 1)
        while m.pc != 0xfff0:
            if segna: tocco.add(m.pc)
            m.step()
    chiama(simboli['zm_init']); log.clear(); f = []
    for i in range(quante):
        chiama(simboli['zm_play']); f.append(tuple(log)); log.clear()
    return f

def genera(img, base, simboli):
    f = suona(img, base, simboli, GIRO + ATTACCO + 300)
    n = GIRO + ATTACCO
    assert f[ATTACCO:ATTACCO + 300] == f[n:n + 300], 'la musica non si ripete come previsto'
    o = b''
    for w in f[:n]:
        r = {}; due = 0; giusto = []
        for a, v in w: r[a] = v
        for k in range(3):
            v5 = [v for a, v in w if a == 7 * k + 5]
            if len(v5) == 2:
                due |= 1 << k; assert v5[0] == v5[1] & 0xf0
                giusto += [7*k, 7*k+1, 7*k+2, 7*k+3, 7*k+5, 7*k+4, 7*k+5, 7*k+6]
            else: giusto += [7*k, 7*k+1, 7*k+2, 7*k+3, 7*k+5, 7*k+4, 7*k+6]
        assert [a for a, _ in w] == giusto + [0x17, 0x18] and r[0x17] == 0 and r[0x18] == 15, w
        o += bytes(r[a] for a in range(21)) + bytes([due, 0, 0])
    return o
