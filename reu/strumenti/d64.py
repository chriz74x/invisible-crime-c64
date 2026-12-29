"""Scrive un .d64 (35 tracce) mettendo i file nei settori indicati da dati/disco/disposizione.json.
BAM e directory sono quelli di dati/disco/traccia18.bin: vanno rigenerati se cambia l'elenco dei file
o la loro lunghezza in blocchi (il controllo qui sotto se ne accorge)."""
import json

def off(t, s):
    return (sum(21 if i <= 17 else 19 if i <= 24 else 18 if i <= 30 else 17 for i in range(1, t)) + s) * 256

def scrivi(disposizione, traccia18, file_per_nome):
    img = bytearray(174848)
    img[off(18, 0):off(19, 0)] = traccia18
    for f in json.load(open(disposizione))['file']:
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
