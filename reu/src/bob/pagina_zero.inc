; --- pagina zero: $20-$9f, usata solo dai bob
z_fase   = $20      ; passo dell'onda dell'immagine in lavorazione (0-127)
z_pagsch = $21      ; pagina alta dello schermo di lavoro ($40/$44)
z_pagchr = $22      ; pagina alta dei caratteri di lavoro ($50/$58)
z_nuovo  = $23      ; prossimo carattere libero per i compositi
z_sotto  = $24      ; allineamento verticale (0-7) del bob davanti
z_k      = $25
z_col    = $26
z_codice = $27
z_tmp    = $28
z_cima   = $29
z_fondo  = $2a
z_masc   = $2b      ; pagina delle maschere della sagoma attiva
z_statici = $2c     ; quanti caratteri fissi ha la sagoma attiva
z_opachi = $2d      ; da questo codice in su il carattere copre tutto
z_solo   = $2e      ; 1 = solo la prima fila (19 banane)
z_ps     = $30
z_ps2    = $32
z_pa     = $34
z_pb     = $36
z_pm     = $38
z_pd     = $3a
z_p      = $3c
z_q      = $3e
RIGA     = $40      ; 20 righe di schermo
SOTTO    = $54      ; 20 allineamenti
FONDO    = $68      ; 20 ultime righe

z_onda   = $7c      ; onda in uso (128 altezze)
z_inizio = $7e      ; anello dei compositi: primo codice
z_limite = $7f      ; e primo codice oltre la fine (0 = 256)
z_quanti = $80
!if TARGET = TARGET_REU { z_salto = $98 } else { z_salto = $81 }
z_scorta = $8e      ; $80: i compositi sono gia' nel set (stadio.a), servono solo i codici

z_sp     = $82          ; mappa della sagoma nuova, meta' sinistra (bob dietro)
z_sp2    = $84          ; meta' destra (bob davanti)
z_sd     = $86          ; dove va il prossimo composito
z_diff   = $8a          ; righe di scarto fra i due bob
z_conta  = $8b
z_sopra  = $8c
z_sotto2 = $8d

; solo versione REU
z_dr     = $32          ; righe di scarto + 4
SCHEDA   = $80          ; 24 byte: vedi strumenti/sovrapposizioni.py
SC_N     = SCHEDA+10
SC_GLIFI = SCHEDA+11
SC_POS   = SCHEDA+14

; solo versione stock
z_ug0    = $99          ; celle dell'incrocio uguali al carattere davanti (0-7, 8-9)
z_ug1    = $9a
z_mascr  = $9b          ; z_masc - z_pagchr
