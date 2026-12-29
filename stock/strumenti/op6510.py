"""Tabella degli opcode 6510 (NMOS), compresi quelli non documentati.
mode: imp acc imm zp zpx zpy abs abx aby ind izx izy rel
Il nome e' quello accettato da ACME con !cpu 6510; None = da scrivere come !byte."""
LEN = {'imp': 1, 'acc': 1, 'imm': 2, 'zp': 2, 'zpx': 2, 'zpy': 2, 'izx': 2, 'izy': 2,
       'rel': 2, 'abs': 3, 'abx': 3, 'aby': 3, 'ind': 3}

_T = """
00 brk imp|01 ora izx|02 None imp|03 slo izx|04 None zp|05 ora zp|06 asl zp|07 slo zp
08 php imp|09 ora imm|0a asl acc|0b anc imm|0c None abs|0d ora abs|0e asl abs|0f slo abs
10 bpl rel|11 ora izy|12 None imp|13 slo izy|14 None zpx|15 ora zpx|16 asl zpx|17 slo zpx
18 clc imp|19 ora aby|1a None imp|1b slo aby|1c None abx|1d ora abx|1e asl abx|1f slo abx
20 jsr abs|21 and izx|22 None imp|23 rla izx|24 bit zp|25 and zp|26 rol zp|27 rla zp
28 plp imp|29 and imm|2a rol acc|2b None imm|2c bit abs|2d and abs|2e rol abs|2f rla abs
30 bmi rel|31 and izy|32 None imp|33 rla izy|34 None zpx|35 and zpx|36 rol zpx|37 rla zpx
38 sec imp|39 and aby|3a None imp|3b rla aby|3c None abx|3d and abx|3e rol abx|3f rla abx
40 rti imp|41 eor izx|42 None imp|43 sre izx|44 None zp|45 eor zp|46 lsr zp|47 sre zp
48 pha imp|49 eor imm|4a lsr acc|4b alr imm|4c jmp abs|4d eor abs|4e lsr abs|4f sre abs
50 bvc rel|51 eor izy|52 None imp|53 sre izy|54 None zpx|55 eor zpx|56 lsr zpx|57 sre zpx
58 cli imp|59 eor aby|5a None imp|5b sre aby|5c None abx|5d eor abx|5e lsr abx|5f sre abx
60 rts imp|61 adc izx|62 None imp|63 rra izx|64 None zp|65 adc zp|66 ror zp|67 rra zp
68 pla imp|69 adc imm|6a ror acc|6b arr imm|6c jmp ind|6d adc abs|6e ror abs|6f rra abs
70 bvs rel|71 adc izy|72 None imp|73 rra izy|74 None zpx|75 adc zpx|76 ror zpx|77 rra zpx
78 sei imp|79 adc aby|7a None imp|7b rra aby|7c None abx|7d adc abx|7e ror abx|7f rra abx
80 None imm|81 sta izx|82 None imm|83 sax izx|84 sty zp|85 sta zp|86 stx zp|87 sax zp
88 dey imp|89 None imm|8a txa imp|8b None imm|8c sty abs|8d sta abs|8e stx abs|8f sax abs
90 bcc rel|91 sta izy|92 None imp|93 None izy|94 sty zpx|95 sta zpx|96 stx zpy|97 sax zpy
98 tya imp|99 sta aby|9a txs imp|9b None aby|9c None abx|9d sta abx|9e None aby|9f None aby
a0 ldy imm|a1 lda izx|a2 ldx imm|a3 lax izx|a4 ldy zp|a5 lda zp|a6 ldx zp|a7 lax zp
a8 tay imp|a9 lda imm|aa tax imp|ab None imm|ac ldy abs|ad lda abs|ae ldx abs|af lax abs
b0 bcs rel|b1 lda izy|b2 None imp|b3 lax izy|b4 ldy zpx|b5 lda zpx|b6 ldx zpy|b7 lax zpy
b8 clv imp|b9 lda aby|ba tsx imp|bb None aby|bc ldy abx|bd lda abx|be ldx aby|bf lax aby
c0 cpy imm|c1 cmp izx|c2 None imm|c3 dcp izx|c4 cpy zp|c5 cmp zp|c6 dec zp|c7 dcp zp
c8 iny imp|c9 cmp imm|ca dex imp|cb sbx imm|cc cpy abs|cd cmp abs|ce dec abs|cf dcp abs
d0 bne rel|d1 cmp izy|d2 None imp|d3 dcp izy|d4 None zpx|d5 cmp zpx|d6 dec zpx|d7 dcp zpx
d8 cld imp|d9 cmp aby|da None imp|db dcp aby|dc None abx|dd cmp abx|de dec abx|df dcp abx
e0 cpx imm|e1 sbc izx|e2 None imm|e3 isc izx|e4 cpx zp|e5 sbc zp|e6 inc zp|e7 isc zp
e8 inx imp|e9 sbc imm|ea nop imp|eb None imm|ec cpx abs|ed sbc abs|ee inc abs|ef isc abs
f0 beq rel|f1 sbc izy|f2 None imp|f3 isc izy|f4 None zpx|f5 sbc zpx|f6 inc zpx|f7 isc zpx
f8 sed imp|f9 sbc aby|fa None imp|fb isc aby|fc None abx|fd sbc abx|fe inc abx|ff isc abx
"""
OPS = {}
for cell in _T.replace('\n', '|').split('|'):
    cell = cell.strip()
    if not cell:
        continue
    h, name, mode = cell.split()
    OPS[int(h, 16)] = (None if name == 'None' else name, mode)
assert len(OPS) == 256
ILLEGAL = {'slo', 'rla', 'sre', 'rra', 'sax', 'lax', 'dcp', 'isc', 'anc', 'alr', 'arr', 'sbx'}
BRANCH = {'bpl', 'bmi', 'bvc', 'bvs', 'bcc', 'bcs', 'bne', 'beq'}
