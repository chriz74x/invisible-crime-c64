; Mappa della memoria del demo (Y82M2). Da completare: l'obiettivo e' che ogni zona
; usata dal codice abbia qui un nome solo, e che il codice usi il nome.
; Per ora e' documentazione: il sorgente usa ancora gli indirizzi diretti.

; --- file del disco: pezzi consecutivi dell'immagine (vedi strumenti/costruisci.py)
MEM_D10        = $0400      ; $0400-$07ff
MEM_D0         = $0800      ; d0..d8: $0800-$cfff
MEM_D9         = $e000      ; $e000-$fff6

; --- banco VIC $4000-$7fff
VIC_SCREEN_A   = $4000      ; matrice BOB, buffer 0
VIC_SCREEN_B   = $4400      ; matrice BOB, buffer 1
VIC_CHARSET_A  = $5000      ; charset BOB, buffer 0
VIC_CHARSET_B  = $5800      ; charset BOB, buffer 1

; --- mondo (sprite): blocchi scritti dalla copia CPU o dal DMA
MONDO_SPR_0    = $4e40      ; 128 byte: meta' alta (+0) e bassa (+64)
MONDO_SPR_1    = $4ec0
MONDO_SPR_2    = $4f40
MONDO_SPR_3    = $72c0
MONDO_SPECCHIO = $d180      ; righe 0-5 copiate sotto I/O per il cambio di banco

; --- caricatore e scene
LOADER         = $0200      ; Krill residente (stock) / caricatore REU (REU), stessa chiamata
SCENA_BUF      = $02e6      ; buffer in cui arriva un file di scena prima di essere applicato

; --- REU (solo versione REU)
REU_DIR        = $000000    ; directory: 8 byte per file
REU_MONDO      = $020000    ; banchi 2-7: blocchi pronti del mondo
