; Uscite del demo. Si sceglie da riga di comando: acme -DTARGET=1 ...
TARGET_STOCK = 0        ; C64 + 1541: caricatore Krill, copie fatte dalla CPU
TARGET_REU   = 1        ; C64 + REU 16 MB: tutto precaricato, copie col DMA
!ifndef TARGET { TARGET = TARGET_STOCK }

; Spostamenti di memoria fatti solo nella versione REU (per liberare il banco VIC $4000-$7fff).
; $6a00-$6fff -> $a100-$a6ff: stesso byte basso, quindi stessi salti di pagina e stessa temporizzazione.
SPOST_6A = 0     ; spostamento $6a00-$6fff -> $a100 (REU: $3700) sospeso: tabelle dei puntatori ancora da convertire, vedi verifica/puntatori

; REU, banchi 16-31 (oltre il primo MB)
MUSICA_REU  = $100000                   ; 24 byte per chiamata (strumenti/musica_pronta.py)
MUSICA_GIRO = MUSICA_REU+11*24          ; da qui si ripete
MUSICA_FINE = MUSICA_REU+(5184+11)*24
LUCE_REU    = $120000                   ; riflesso del logo (strumenti/sovrapposizioni.py)
INTERE_REU  = $160000                   ; immagini intere dei 19 larghi (idem)
CARICA_CORSO = $02e5                    ; 1 = il caricatore e' a meta' di un file: chi usa la REU deve rimettere i registri
