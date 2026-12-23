; Subtitles over the stills of the digest and the character introductions (docs/re/engine.md). Included by engine.asm.
; A script that has them carries them itself (tools/speech.py, whose docstring has the layout): its entry point 255, which no
; script of the game uses, is the offset of the table. Symbols from engine.py: WORKBUF (RAM after the file, not zero at the
; start), WORKBUF_SIZE.
; The three script instructions that time the scenes are caught in the table of handlers:
;   4C xa, channel, ...   plays a voice clip: finds its subtitles; 4C alone stops it
;   43 0                  the frame counter starts from 0: from here on every frame looks for the subtitle of its time
;   45 0                  the scene is over, played or skipped

HANDLERS    equ 0x80068204      ; u32 routine, u32 flags for each instruction
ARGUMENTS   equ 0x8007DC80      ; pointers to the arguments of the instruction that runs, a halfword each
ARGC        equ 0x8006CD76
CONTEXT     equ 0x8006C9D4      ; the script that runs: +0 its buffer
TICKS       equ 0x800818A8      ; the frame counter, 60 a second
show_layer  equ 0x80025554      ; clears the window layer if it was off, and puts it on
TABLE_ENTRY equ 8 + 255 * 2

SPEECH_ROWS equ 28              ; two lines of 12, 14 apart, and a row above and below for the outline
BITS        equ 40              ; bytes a row of a bitmap, 1 bit a pixel, halfwords with the left pixel on top
SPEECH_INK  equ 15              ; colours of the window layer: white,
SPEECH_EDGE equ 0x8888          ; and 8, the shadow of its letters, four times

INK_BITS    equ WORKBUF
EDGE_BITS   equ INK_BITS + BITS * SPEECH_ROWS
SPEECH_PIX  equ EDGE_BITS + BITS * SPEECH_ROWS  ; 4 bits a pixel, as the layer has them
SPEECH_END  equ SPEECH_PIX + 160 * SPEECH_ROWS

.if SPEECH_END > WORKBUF + WORKBUF_SIZE
    .error "WORKBUF_SIZE in engine.py is too small"
.endif

.align 4
speech_clip:                    ; subtitles of the clip that plays, 0 = none
    .word 0
speech_next:                    ; the first of them that isn't over, 0 = the counter hasn't been started
    .word 0
speech_on:                      ; the one on the screen, 0 = none
    .word 0

op_voice:
    addiu sp, sp, -0x18
    sw    ra, 0x10(sp)
    jal   speech_stop
    nop
    lui   v0, hi(ARGC)
    lh    v0, lo(ARGC)(v0)
    lui   t0, hi(ARGUMENTS)
    slti  v0, v0, 2
    bnez  v0, @@done
    addiu t0, t0, lo(ARGUMENTS)
    lui   t3, hi(CONTEXT)
    lw    t3, lo(CONTEXT)(t3)
    lw    t1, 0(t0)
    lw    t3, 0(t3)             ; t3 = the script
    lw    t2, 4(t0)
    lhu   v0, TABLE_ENTRY(t3)
    lhu   t1, 0(t1)             ; t1 = file, t2 = channel
    beqz  v0, @@done
    lhu   t2, 0(t2)
    addu  t0, t3, v0
@@clip:
    lbu   v0, 0(t0)
    lbu   v1, 1(t0)
    li    a0, 0xFF
    beq   v0, a0, @@done
    lhu   a0, 2(t0)
    bne   v0, t1, @@clip
    addiu t0, t0, 4
    bne   v1, t2, @@clip
    addu  a0, a0, t3
    lui   v0, hi(speech_clip)
    sw    a0, lo(speech_clip)(v0)
@@done:
    lw    ra, 0x10(sp)
    j     0x8002B124
    addiu sp, sp, 0x18

op_ticks:
    lui   v0, hi(ARGUMENTS)
    lw    v0, lo(ARGUMENTS)(v0)
    nop
    lh    v0, 0(v0)
    lui   v1, hi(speech_clip)
    bnez  v0, @@done
    lw    v1, lo(speech_clip)(v1)
    lui   v0, hi(speech_next)
    sw    v1, lo(speech_next)(v0)
@@done:
    j     0x8002ACA0
    nop

op_skip:
    lui   v0, hi(ARGUMENTS)
    lw    v0, lo(ARGUMENTS)(v0)
    addiu sp, sp, -0x18
    lhu   v0, 0(v0)
    sw    ra, 0x10(sp)
    bnez  v0, @@done
    nop
    jal   speech_stop
    nop
@@done:
    lw    ra, 0x10(sp)
    j     0x8002AD48
    addiu sp, sp, 0x18

speech_stop:
    lui   v0, hi(speech_clip)
    addiu v0, v0, lo(speech_clip)
    lw    a0, 8(v0)
    sw    zero, 0(v0)
    sw    zero, 4(v0)
    bnez  a0, speech_erase
    sw    zero, 8(v0)
    jr    ra
    nop

; ---- speech_erase(a0 = subtitle): its rows see-through. The windows of the script are elsewhere (tools/speech.py)
speech_erase:
    addiu sp, sp, -0x20
    sw    ra, 0x18(sp)
    lbu   a2, 6(a0)
    lui   a0, hi(LAYER)
    addiu a0, a0, lo(LAYER)
    li    a1, 0
    li    a3, 320
    li    v0, SPEECH_ROWS
    sw    v0, 0x10(sp)
    jal   fill
    sw    zero, 0x14(sp)
    lw    ra, 0x18(sp)
    nop
    jr    ra
    addiu sp, sp, 0x20

; ---- after every frame
speech_frame:
    lui   a0, hi(speech_next)
    lw    a0, lo(speech_next)(a0)
    nop
    bnez  a0, @@go
    nop
    jr    ra
    nop
@@go:
    addiu sp, sp, -0x20
    sw    ra, 0x18(sp)
    sw    s0, 0x10(sp)
    lui   t1, hi(TICKS)
    lw    t1, lo(TICKS)(t1)
@@find:                         ; the last one ends at FFFF, more than the counter reaches in a scene
    lhu   v0, 2(a0)
    nop
    sltu  v0, t1, v0
    beqz  v0, @@find
    addiu a0, a0, 8
    addiu s0, a0, -8
    lui   v1, hi(speech_next)
    addiu v1, v1, lo(speech_next)
    lhu   v0, 0(s0)
    sw    s0, 0(v1)
    lw    a0, 4(v1)             ; a0 = the one on the screen
    sltu  v0, t1, v0
    beqz  v0, @@begun
    nop
    li    s0, 0
@@begun:
    beq   a0, s0, @@done
    sw    s0, 4(v1)
    beqz  a0, @@erased
    nop
    jal   speech_erase
    nop
@@erased:
    beqz  s0, @@done
    nop
    jal   speech_draw
    move  a0, s0
@@done:
    lw    ra, 0x18(sp)
    lw    s0, 0x10(sp)
    jr    ra
    addiu sp, sp, 0x20

; ---- speech_draw(a0 = subtitle)
speech_draw:
    addiu sp, sp, -0x28
    sw    ra, 0x20(sp)
    sw    s0, 0x18(sp)
    jal   show_layer
    move  s0, a0
    lui   a0, hi(INK_BITS)
    addiu a0, a0, lo(INK_BITS)
    jal   clear                 ; both bitmaps
    li    a1, BITS * SPEECH_ROWS * 2 / 16
    lhu   a1, 4(s0)
    lui   a0, hi(INK_BITS)
    addiu a0, a0, lo(INK_BITS)
    addu  a1, a1, s0
    jal   render
    li    a2, 1
    jal   outline
    nop

    lui   t0, hi(INK_BITS)      ; the two bitmaps -> the layer's pixels, 4 a halfword, the left one lowest
    addiu t0, t0, lo(INK_BITS)
    lui   t1, hi(SPEECH_PIX)
    addiu t1, t1, lo(SPEECH_PIX)
    lui   t2, hi(nibbles)
    addiu t2, t2, lo(nibbles)
    li    t3, BITS * SPEECH_ROWS / 2
@@word:
    lhu   t4, 0(t0)
    lhu   t5, BITS * SPEECH_ROWS(t0)
    li    t6, 12
@@four:
    srlv  v0, t4, t6
    andi  v0, v0, 15
    sll   v0, v0, 1
    addu  v0, v0, t2
    lhu   v0, 0(v0)             ; FFFF where all four are ink
    srlv  v1, t5, t6
    andi  v1, v1, 15
    sll   v1, v1, 1
    addu  v1, v1, t2
    lhu   v1, 0(v1)
    nop
    andi  v1, v1, SPEECH_EDGE   ; the ink's colour, 15, covers the edge's
    or    v0, v0, v1
    sh    v0, 0(t1)
    addiu t6, t6, -4
    bgez  t6, @@four
    addiu t1, t1, 2
    addiu t3, t3, -1
    bnez  t3, @@word
    addiu t0, t0, 2

    lui   v1, hi(LAYER)
    addiu v1, v1, lo(LAYER)
    lhu   v0, 4(v1)
    lhu   v1, 6(v1)
    lbu   t0, 6(s0)
    sh    v0, 0x10(sp)
    addu  v1, v1, t0
    sh    v1, 0x12(sp)
    li    v0, 320 / 4
    sh    v0, 0x14(sp)
    li    v0, SPEECH_ROWS
    sh    v0, 0x16(sp)
    addiu a0, sp, 0x10
    lui   a1, hi(SPEECH_PIX)
    jal   load_image
    addiu a1, a1, lo(SPEECH_PIX)
    lw    ra, 0x20(sp)
    lw    s0, 0x18(sp)
    jr    ra
    addiu sp, sp, 0x28

; ---- clear(a0 = address, a1 = number of 16-byte blocks)
clear:
    addiu a1, a1, -1
    sw    zero, 0(a0)
    sw    zero, 4(a0)
    sw    zero, 8(a0)
    sw    zero, 12(a0)
    bnez  a1, clear
    addiu a0, a0, 16
    jr    ra
    nop

; ---- render(a0 = bitmap, a1 = text, a2 = 1 bold, 0 not): proportional letters. In the text, 1 y x moves the pen
render:
    move  t8, a0                ; t8 = row of the bitmap, t9 = x
    li    t9, 0
@@next:
    lbu   v0, 0(a1)
    addiu a1, a1, 1
    beqz  v0, @@end
    li    v1, 1
    beq   v0, v1, @@move
    addiu v0, v0, -0x20
    sll   t0, v0, 4             ; * 26 (record size)
    sll   t1, v0, 3
    addu  t0, t0, t1
    sll   t1, v0, 1
    addu  t0, t0, t1
    lui   t1, hi(FONT)
    addiu t1, t1, lo(FONT)
    addu  t0, t0, t1            ; t0 = glyph
    lbu   t1, 0(t0)             ; t1 = advance
    srl   t2, t9, 4
    sll   t2, t2, 1
    addu  t2, t2, t8            ; t2 = halfword
    andi  t3, t9, 15
    li    t4, 16
    subu  t4, t4, t3
    li    t5, 12
@@row:
    lhu   t6, 2(t0)
    lhu   t7, 0(t2)
    srlv  v0, t6, a2            ; bold: each pixel once more on its right
    or    t6, t6, v0
    srlv  v0, t6, t3
    or    v0, v0, t7
    sh    v0, 0(t2)
    lhu   t7, 2(t2)
    sllv  v0, t6, t4
    or    v0, v0, t7
    sh    v0, 2(t2)
    addiu t0, t0, 2
    addiu t5, t5, -1
    bnez  t5, @@row
    addiu t2, t2, BITS
    addu  t9, t9, a2
    b     @@next
    addu  t9, t9, t1
@@move:
    lbu   v0, 0(a1)
    lbu   t9, 1(a1)
    addiu a1, a1, 2
    sll   t8, v0, 5
    sll   v0, v0, 3
    addu  t8, t8, v0
    b     @@next
    addu  t8, t8, a0
@@end:
    jr    ra
    nop

; ---- outline(): EDGE_BITS = INK_BITS grown by a pixel on all sides (its first and last row are empty)
outline:
    lui   t0, hi(INK_BITS + BITS)
    addiu t0, t0, lo(INK_BITS + BITS)
    lui   t1, hi(EDGE_BITS)
    addiu t1, t1, lo(EDGE_BITS)
    li    t2, BITS * (SPEECH_ROWS - 2) / 2
@@word:
    lhu   v0, 0(t0)
    lhu   t3, -2(t0)
    lhu   t4, 2(t0)
    sll   v1, v0, 1
    or    v1, v1, v0
    srl   v0, v0, 1
    or    v1, v1, v0
    sll   t3, t3, 15
    or    v1, v1, t3
    srl   t4, t4, 15
    or    v1, v1, t4
    lhu   t3, 0(t1)
    lhu   t4, BITS(t1)
    or    t3, t3, v1
    sh    t3, 0(t1)
    or    t4, t4, v1
    sh    t4, BITS(t1)
    lhu   t3, BITS * 2(t1)
    addiu t2, t2, -1
    or    t3, t3, v1
    sh    t3, BITS * 2(t1)
    addiu t0, t0, 2
    bnez  t2, @@word
    addiu t1, t1, 2
    jr    ra
    nop

nibbles:                        ; 4 bits, the left pixel highest -> 4 pixels, the left one lowest
    .halfword 0x0000, 0xF000, 0x0F00, 0xFF00, 0x00F0, 0xF0F0, 0x0FF0, 0xFFF0
    .halfword 0x000F, 0xF00F, 0x0F0F, 0xFF0F, 0x00FF, 0xF0FF, 0x0FFF, 0xFFFF
.align 4
