"""Scrive un .d64 (35 tracce) mettendo i file nei settori indicati da dati/disco/disposizione.json.
BAM e directory sono quelli di dati/disco/traccia18.bin: vanno rigenerati se cambia l'elenco dei file
o la loro lunghezza in blocchi (il controllo qui sotto se ne accorge)."""
import json

def off(t, s):
    return (sum(21 if i <= 17 else 19 if i <= 24 else 18 if i <= 30 else 17 for i in range(1, t)) + s) * 256

def allunga(disposizione, traccia18, nome, lunghezza):
    """la disposizione (gia' letta) e la traccia 18 con il file `nome` portato a `lunghezza` byte: i settori in piu' li prende
    liberi nella BAM, e la directory ne riporta i blocchi"""
    d = json.load(open(disposizione)); t18 = bytearray(traccia18)
    f = next(x for x in d['file'] if x['nome'] == nome)
    serve = (lunghezza + 253) // 254 - len(f['settori'])
    for t in list(range(19, 36)) + list(range(17, 0, -1)):
        while serve > 0:
            e = t18[4 * t:4 * t + 4]; bits = e[1] | e[2] << 8 | e[3] << 16
            s = next((s for s in range(24) if bits >> s & 1), None)
            if s is None: break
            bits &= ~(1 << s); t18[4 * t] -= 1
            t18[4 * t + 1:4 * t + 4] = bytes([bits & 255, bits >> 8 & 255, bits >> 16])
            f['settori'].append([t, s]); serve -= 1
    assert serve <= 0, 'disco pieno'
    for k in range(1, 19):                                # directory: settori 1-18 della traccia 18
        b = t18[k * 256:k * 256 + 256]
        for i in range(8):
            e = b[i * 32:i * 32 + 32]
            if e[2] & 7 and e[5:21].split(b'\xa0')[0].decode('latin1').lower() == nome:
                n = len(f['settori']); t18[k * 256 + i * 32 + 30:k * 256 + i * 32 + 32] = bytes([n & 255, n >> 8])
    return d, bytes(t18)

def scrivi(disposizione, traccia18, file_per_nome):
    img = bytearray(174848)
    img[off(18, 0):off(19, 0)] = traccia18
    if isinstance(disposizione, str): disposizione = json.load(open(disposizione))
    for f in disposizione['file']:
        data = file_per_nome[f['nome']]
        ch = f['settori']
        need = (len(data) + 253) // 254
        if need != len(ch):
            raise SystemExit('%s: %d blocchi invece di %d, va rifatta la disposizione del disco' % (f['nome'], need, len(ch)))
        for i, (t, s) in enumerate(ch):
            part = data[i * 254:(i + 1) * 254]
            o = off(t, s)
            if i + 1 < len(ch):
                img[o], img[o + 1] = ch[i + 1]
            else:
                img[o], img[o + 1] = 0, len(part) + 1
            img[o + 2:o + 2 + len(part)] = part
    return img
