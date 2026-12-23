; The English cards of the opening movie MOV036, drawn into the decoded picture before it goes to the screen (docs/re/engine.md).
; Included by engine.asm. The data are the file ZMOV/CARDS.BIN: tools/opening.py has its layout, and in draw() the same
; arithmetic. Without that file, as on another disc, the movie plays as it is.
; The player decodes a frame as 20 strips, 16 px wide and 240 high, 3 bytes a pixel, and its interrupt sends each to the screen
; as it comes. While a card is on, the strips go to PICTURE instead; when all are there, the card is drawn and they are sent.
; PICTURE, the data and COLOURS lie in the pool chunks 2 and 3: they hold a battle or the pictures of a digest scene, never
; anything while this movie runs.

sprintf     equ 0x800209D0
read_file   equ 0x80020DE0      ; (name, where, bytes or -1 for all)
dec_dct_in  equ 0x8004C8FC
dec_dct_out equ 0x8004C978
dec_wait    equ 0x80030394
movie_after equ 0x8005A798
vsync       equ 0x800568D8      ; (0): waits for the next one
SETTLE      equ 15              ; vblanks
DEC         equ 0x8006F5C0     ; the player's state: +18 two screen rectangles (s16 x, y, w, h), +28 the one in use
MOV_FRAME   equ 0x8006CC6C      ; number of the frame decoded, from 1
MOV_STOP    equ 0x8006CA28      ; not 0: the movie has stopped
CHUNK2      equ 0x8007D7B0      ; pointer to the chunk
STRIP_SIZE  equ 48 * 240
PICTURE_END equ STRIP_SIZE * 20
COLOURS_SIZE equ 256 * 8        ; the colours of one layer at the strength of this frame, behind the picture

C_FIRST     equ 0x00            ; a card's record, as opening.FIELDS
C_LAST      equ 0x04
C_IN        equ 0x08
C_OUT       equ 0x0C
C_RUNS      equ 0x10
C_SOFT      equ 0x14            ; a layer: spans, index, colours, count
C_SOLID     equ 0x24            ; (without a count)
C_CHANGE    equ 0x30
C_JAPANESE  equ 0x40
C_NEAR      equ 0x50            ; spans, index, ways: the staff cards; 0 = the logo, which has C_RUNS, C_SOLID and C_CHANGE
C_SIZE      equ 0x5C

movie_cards:                    ; the data, 0 = this movie has none
    .word 0
movie_card:                     ; the record of the card in the frame being decoded, 0 = none
    .word 0
movie_strip:                    ; where its next strip goes
    .word 0
movie_number:                   ; that frame's number, from 0: when it is drawn, MOV_FRAME already has the next one's
    .word 0
cards_name:
    .asciiz "ZMOV\CARDS.BIN"
.align 4

; ---- instead of the player's sprintf(name, format, number of the movie)
movie_begin:
    lui   v0, hi(movie_cards)
    sw    zero, lo(movie_cards)(v0)
    lui   v0, hi(movie_card)
    li    v1, 36
    beq   a2, v1, @@read
    sw    zero, lo(movie_card)(v0)
    j     sprintf
    nop
@@read:
    addiu sp, sp, -0x28
    sw    ra, 0x20(sp)
    sw    a0, 0x10(sp)
    sw    a1, 0x14(sp)
    sw    a2, 0x18(sp)
    lui   a0, hi(cards_name)
    addiu a0, a0, lo(cards_name)
    lui   a1, hi(CHUNK2)
    lw    a1, lo(CHUNK2)(a1)
    li    v0, PICTURE_END + COLOURS_SIZE
    addu  a1, a1, v0
    sw    a1, 0x1C(sp)
    jal   read_file             ; (name, where, size): bytes read, -1 = there is no such file
    li    a2, -1
    blez  v0, @@none
    lw    a1, 0x1C(sp)
    li    v1, 0x44524143        ; "CARD"
    lw    v0, 0(a1)
    nop
    bne   v0, v1, @@none
    lui   v0, hi(movie_cards)
    sw    a1, lo(movie_cards)(v0)
@@none:
    li    v0, SETTLE            ; the drive still carries out the pause that ends the read: a movie started before that gets
@@settle:                       ; no data, and the player tries again only after 3 seconds
    sw    v0, 0x1C(sp)
    jal   vsync
    li    a0, 0
    lw    v0, 0x1C(sp)
    nop
    addiu v0, v0, -1
    bgtz  v0, @@settle
    nop
    lw    ra, 0x20(sp)
    lw    a0, 0x10(sp)
    lw    a1, 0x14(sp)
    lw    a2, 0x18(sp)
    j     sprintf
    addiu sp, sp, 0x28

; ---- instead of the call after the movie
movie_end:
    lui   v0, hi(movie_cards)
    sw    zero, lo(movie_cards)(v0)
    lui   v0, hi(movie_card)
    j     movie_after
    sw    zero, lo(movie_card)(v0)

; ---- instead of DecDCTin(a0, a1), as a frame's decoding starts: is there a card in it?
movie_frame:
    lui   v0, hi(movie_cards)
    lw    v0, lo(movie_cards)(v0)
    lui   t9, hi(movie_card)
    beqz  v0, @@none
    lui   t0, hi(MOV_FRAME)
    lw    t0, lo(MOV_FRAME)(t0)
    lw    t1, 4(v0)             ; number of cards
    addiu t0, t0, -1            ; the frame, from 0 as in the data
    addiu v0, v0, 8
@@card:
    lw    t2, C_FIRST(v0)
    lw    t3, C_LAST(v0)
    slt   t2, t0, t2
    bnez  t2, @@none            ; they are in order
    slt   t3, t3, t0
    beqz  t3, @@found
    addiu t1, t1, -1
    bnez  t1, @@card
    addiu v0, v0, C_SIZE
@@none:
    j     dec_dct_in
    sw    zero, lo(movie_card)(t9)
@@found:
    sw    v0, lo(movie_card)(t9)
    lui   v1, hi(movie_number)
    sw    t0, lo(movie_number)(v1)
    lui   v0, hi(CHUNK2)
    lw    v0, lo(CHUNK2)(v0)
    lui   v1, hi(movie_strip)
    j     dec_dct_in
    sw    v0, lo(movie_strip)(v1)

; ---- instead of DecDCTout(a0 where, a1 words); also in the interrupt
movie_out:
    lui   v0, hi(movie_card)
    lw    v0, lo(movie_card)(v0)
    lui   v1, hi(movie_strip)
    beqz  v0, @@out
    nop
    lw    a0, lo(movie_strip)(v1)
    nop
    addiu v0, a0, STRIP_SIZE
    sw    v0, lo(movie_strip)(v1)
@@out:
    j     dec_dct_out
    nop

; ---- instead of LoadImage(a0 rectangle, a1 strip) in the interrupt
movie_load:
    lui   v0, hi(movie_card)
    lw    v0, lo(movie_card)(v0)
    nop
    bnez  v0, @@later
    nop
    j     load_image
    nop
@@later:
    jr    ra
    nop

; ---- instead of the player's wait for the last strip
movie_wait:
    addiu sp, sp, -0x38
    sw    ra, 0x34(sp)
    jal   dec_wait
    sw    s0, 0x18(sp)
    lui   s0, hi(movie_card)
    lw    s0, lo(movie_card)(s0)
    lui   v0, hi(MOV_STOP)
    beqz  s0, @@out
    lw    v0, lo(MOV_STOP)(v0)
    sw    s1, 0x1C(sp)
    bnez  v0, @@stopped
    sw    s2, 0x20(sp)
    sw    s3, 0x24(sp)
    jal   draw_card             ; s0 = record; the picture as strips
    sw    s4, 0x28(sp)
    lui   s0, hi(DEC)
    addiu s0, s0, lo(DEC)
    lw    v0, 0x28(s0)
    lui   s1, hi(CHUNK2)
    sll   v0, v0, 3
    addu  s0, s0, v0
    lw    s1, lo(CHUNK2)(s1)    ; s1 = strip
    lhu   s2, 0x18(s0)          ; s2 = its x in the frame buffer, in halfwords
    lhu   v0, 0x1A(s0)
    li    v1, 24
    sh    v0, 0x12(sp)
    sh    v1, 0x14(sp)
    li    v0, 240
    sh    v0, 0x16(sp)
    li    s3, 20
@@send:
    sh    s2, 0x10(sp)
    addiu a0, sp, 0x10
    jal   load_image
    move  a1, s1
    addiu s3, s3, -1
    addiu s2, s2, 24
    bnez  s3, @@send
    addiu s1, s1, STRIP_SIZE
    lw    s3, 0x24(sp)
    lw    s4, 0x28(sp)
@@stopped:
    lw    s1, 0x1C(sp)
    lw    s2, 0x20(sp)
@@out:
    lw    ra, 0x34(sp)
    lw    s0, 0x18(sp)
    jr    ra
    addiu sp, sp, 0x38

; ---- draws the card s0 into the picture; keeps s0, changes s1-s4
; s1 = picture, s2 = strength 0-256, s3 = data, s4 = weight of the fill
draw_card:
    addiu sp, sp, -0x18
    sw    ra, 0x14(sp)
    lui   s1, hi(CHUNK2)
    lw    s1, lo(CHUNK2)(s1)
    lui   s3, hi(movie_cards)
    lw    s3, lo(movie_cards)(s3)
    lui   t0, hi(movie_number)
    lw    t0, lo(movie_number)(t0)
    lw    t1, C_FIRST(s0)
    lw    t2, C_LAST(s0)
    subu  t1, t0, t1
    addiu t1, t1, 1             ; frame - first + 1
    addiu t2, t2, 1
    subu  t2, t2, t0            ; last + 1 - frame
    lw    t3, C_IN(s0)
    lw    t4, C_OUT(s0)
    sll   t1, t1, 8
    divu  zero, t1, t3
    sll   t2, t2, 8
    mflo  t1
    nop
    nop
    divu  zero, t2, t4
    li    s2, 256
    mflo  t2
    sltu  v0, t1, s2
    beqz  v0, @@in
    nop
    move  s2, t1
@@in:
    sltu  v0, t2, s2
    beqz  v0, @@out
    nop
    move  s2, t2
@@out:
    lw    v0, C_NEAR(s0)
    nop
    beqz  v0, @@logo
    sltiu v0, s2, 128           ; opening.HALF: the staff's lettering is taken out or filled, never both
    beqz  v0, @@near
    nop
    jal   take_out
    nop
    b     @@soft
    nop
@@near:
    jal   fill_near
    nop
    b     @@soft
    nop
@@logo:
    li    s4, 256
    addiu v0, s2, -90           ; opening.UNMIX
    bgez  v0, @@weight
    li    v1, 862
    li    v0, 0
@@weight:
    multu v0, v1
    mflo  v0
    srl   v0, v0, 8
    sltiu v1, v0, 256
    beqz  v1, @@fill
    nop
    jal   take_out
    move  s4, v0
@@fill:
    beqz  s4, @@filled
    nop
    jal   fill_runs
    nop
@@filled:
    li    v1, 256
    bne   s2, v1, @@fades
    nop
    jal   put_solid
    nop
    b     @@soft
    nop
@@fades:
    jal   add_change
    nop
@@soft:
    jal   put_soft
    nop
    lw    ra, 0x14(sp)
    nop
    jr    ra
    addiu sp, sp, 0x18

; The layers below use t0 = spans, t1 = index bytes, t2 = table of colours, t3 = pixel, t4 = pixels left.
; ---- t0-t2 = the layer at s0 + a0, t2 the table in the data, a2 = COLOURS
find_layer:
    addu  v0, s0, a0
    lw    t0, 0(v0)
    lw    t1, 4(v0)
    lw    t2, 8(v0)
    lui   a2, PICTURE_END >> 16
    ori   a2, a2, PICTURE_END & 0xFFFF
    addu  a2, a2, s1
    addu  t0, t0, s3
    addu  t1, t1, s3
    jr    ra
    addu  t2, t2, s3

; ---- the Japanese out of the mixture: (pixel - colour * strength / 256) * 65536 / (256 - opacity * strength / 256) / 256
; COLOURS gets 2 words for each colour: the colour at this strength, and what to multiply by
take_out:
    addiu sp, sp, -0x18
    sw    ra, 0x14(sp)
    jal   find_layer
    li    a0, C_JAPANESE
    lw    t4, C_JAPANESE + 12(s0)
    move  a3, a2
@@colour:                       ; r | g << 8 | b << 16, two at a time
    lw    v0, 0(t2)
    addiu t2, t2, 4
    lui   t9, 0x00FF
    ori   t9, t9, 0x00FF
    and   v1, v0, t9
    multu v1, s2
    srl   t5, v0, 24            ; opacity
    srl   t6, v0, 31
    addu  t5, t5, t6            ; 0 to 256
    srl   v0, v0, 8
    andi  v0, v0, 0xFF
    addiu t4, t4, -1
    mflo  v1
    srl   v1, v1, 8
    and   v1, v1, t9
    multu v0, s2
    addiu a3, a3, 8
    li    t6, 256
    mflo  v0
    andi  v0, v0, 0xFF00
    or    v0, v0, v1
    multu t5, s2
    sw    v0, -8(a3)
    li    v1, 0x10000
    mflo  t5
    srl   t5, t5, 8
    subu  t5, t6, t5
    divu  zero, v1, t5
    mflo  t5                    ; 65536 / (256 - opacity * strength)
    bnez  t4, @@colour
    sw    t5, -4(a3)
@@span:
    lw    v0, 0(t0)
    addiu t0, t0, 4
    beqz  v0, @@done
    srl   t4, v0, 24
    sll   v0, v0, 8
    srl   v0, v0, 8
    addu  t3, s1, v0
@@pixel:
    lbu   v0, 0(t1)
    addiu t1, t1, 1
    sll   v0, v0, 3
    addu  v0, v0, a2
    lw    v1, 0(v0)
    lw    t8, 4(v0)
    lbu   t5, 0(t3)
    andi  a0, v1, 0xFF
    subu  t5, t5, a0
    mult  t5, t8
    lbu   t6, 1(t3)
    srl   a0, v1, 8
    andi  a0, a0, 0xFF
    subu  t6, t6, a0
    mflo  t5
    sra   t5, t5, 8
    sltiu a0, t5, 256
    mult  t6, t8
    beqz  a0, @@clip0
    sb    t5, 0(t3)
@@green:
    lbu   t7, 2(t3)
    srl   v1, v1, 16
    subu  t7, t7, v1
    mflo  t6
    sra   t6, t6, 8
    sltiu a0, t6, 256
    mult  t7, t8
    beqz  a0, @@clip1
    sb    t6, 1(t3)
@@blue:
    addiu t4, t4, -1
    mflo  t7
    sra   t7, t7, 8
    sltiu a0, t7, 256
    beqz  a0, @@clip2
    sb    t7, 2(t3)
@@next:
    bnez  t4, @@pixel
    addiu t3, t3, 3
    b     @@span
    nop
@@clip0:                        ; below 0: 0, above 255: 255
    sra   t5, t5, 31
    nor   t5, t5, zero
    b     @@green
    sb    t5, 0(t3)
@@clip1:
    sra   t6, t6, 31
    nor   t6, t6, zero
    b     @@blue
    sb    t6, 1(t3)
@@clip2:
    sra   t7, t7, 31
    nor   t7, t7, zero
    b     @@next
    sb    t7, 2(t3)
@@done:
    lw    ra, 0x14(sp)
    nop
    jr    ra
    addiu sp, sp, 0x18

; ---- the staff's lettering, each pixel from two clean ones: first + (second - first) * part / 256
fill_near:
    lw    t0, C_NEAR(s0)
    lw    t1, C_NEAR + 4(s0)
    lw    t2, C_NEAR + 8(s0)
    addu  t0, t0, s3
    addu  t1, t1, s3
    addu  t2, t2, s3
@@span:
    lw    v0, 0(t0)
    addiu t0, t0, 4
    beqz  v0, @@done
    srl   t4, v0, 24
    sll   v0, v0, 8
    srl   v0, v0, 8
    addu  t3, s1, v0
@@pixel:
    lhu   v0, 0(t1)
    addiu t1, t1, 2
    sll   v0, v0, 3
    addu  v0, v0, t2
    lh    a0, 0(v0)
    lh    a1, 2(v0)
    lhu   a2, 4(v0)
    addu  a0, a0, t3
    addu  a1, a1, t3
    lbu   t5, 0(a0)             ; t5, t7, t9 = the first pixel, t6, t8, v0 = the second
    lbu   t6, 0(a1)
    lbu   t7, 1(a0)
    subu  t6, t6, t5
    mult  a2, t6
    lbu   t8, 1(a1)
    lbu   t9, 2(a0)
    subu  t8, t8, t7
    mflo  t6
    sra   t6, t6, 8
    addu  t5, t5, t6
    sb    t5, 0(t3)
    mult  a2, t8
    lbu   v0, 2(a1)
    addiu t4, t4, -1
    subu  v0, v0, t9
    mflo  t8
    sra   t8, t8, 8
    addu  t7, t7, t8
    sb    t7, 1(t3)
    mult  a2, v0
    addiu t3, t3, 3
    mflo  v0
    sra   v0, v0, 8
    addu  t9, t9, v0
    bnez  t4, @@pixel
    sb    t9, -1(t3)
    b     @@span
    nop
@@done:
    jr    ra
    nop

; ---- the logo's lettering filled from the pixels left and right of it, s4 of 256 parts
fill_runs:
    lw    t0, C_RUNS(s0)
    li    t9, 256
    addu  t0, t0, s3
@@run:
    lw    v0, 0(t0)
    lw    v1, 4(t0)
    beqz  v0, @@done
    lw    t2, 8(t0)             ; 65536 / distance
    addiu t0, t0, 12
    srl   t1, v0, 24            ; t1 = pieces
    beqz  t1, @@run
    sll   v0, v0, 8
    srl   v0, v0, 8
    addu  v0, v0, s1
    addu  v1, v1, s1
    lbu   a0, 0(v0)             ; a0-a2 = left pixel << 16, t5-t7 = step to the right one
    lbu   t5, 0(v1)
    lbu   a1, 1(v0)
    subu  t5, t5, a0
    mult  t5, t2
    lbu   t6, 1(v1)
    lbu   a2, 2(v0)
    subu  t6, t6, a1
    mflo  t5
    lbu   t7, 2(v1)
    sll   a0, a0, 16
    mult  t6, t2
    subu  t7, t7, a2
    sll   a1, a1, 16
    mflo  t6
    sll   a2, a2, 16
    ori   a0, a0, 0x8000
    mult  t7, t2
    ori   a1, a1, 0x8000
    ori   a2, a2, 0x8000
    mflo  t7
@@piece:
    lw    v0, 0(t0)
    lw    v1, 4(t0)             ; distance from the left pixel
    addiu t0, t0, 8
    mult  v1, t5
    srl   t4, v0, 24
    sll   v0, v0, 8
    mflo  t8
    srl   v0, v0, 8
    addu  t3, s1, v0
    mult  v1, t6
    addu  t8, t8, a0            ; t8, a3, v1 = the colour << 16
    addiu t1, t1, -1
    mflo  a3
    nop
    addu  a3, a3, a1
    mult  v1, t7
    nop
    nop
    mflo  v1
    bne   s4, t9, @@mix
    addu  v1, v1, a2
@@pixel:
    srl   v0, t8, 16
    sb    v0, 0(t3)
    addu  t8, t8, t5
    srl   v0, a3, 16
    sb    v0, 1(t3)
    addu  a3, a3, t6
    srl   v0, v1, 16
    sb    v0, 2(t3)
    addiu t4, t4, -1
    addu  v1, v1, t7
    bnez  t4, @@pixel
    addiu t3, t3, 3
@@more:
    bnez  t1, @@piece
    nop
    b     @@run
    nop
@@mix:                          ; pixel + (fill - pixel) * s4 / 256, rounded down
    addiu sp, sp, -8
    sw    s0, 0(sp)
    sw    s2, 4(sp)
@@mixed:
    lbu   s0, 0(t3)
    srl   v0, t8, 16
    sll   s2, s0, 8
    subu  v0, v0, s0
    mult  v0, s4
    lbu   s0, 1(t3)
    addu  t8, t8, t5
    mflo  v0
    addu  v0, v0, s2
    srl   v0, v0, 8
    sb    v0, 0(t3)
    srl   v0, a3, 16
    subu  v0, v0, s0
    mult  v0, s4
    sll   s2, s0, 8
    lbu   s0, 2(t3)
    addu  a3, a3, t6
    mflo  v0
    addu  v0, v0, s2
    srl   v0, v0, 8
    sb    v0, 1(t3)
    srl   v0, v1, 16
    subu  v0, v0, s0
    mult  v0, s4
    sll   s2, s0, 8
    addu  v1, v1, t7
    addiu t4, t4, -1
    mflo  v0
    addu  v0, v0, s2
    srl   v0, v0, 8
    sb    v0, 2(t3)
    bnez  t4, @@mixed
    addiu t3, t3, 3
    lw    s0, 0(sp)
    lw    s2, 4(sp)
    b     @@more
    addiu sp, sp, 8
@@done:
    jr    ra
    nop

; ---- the pixels the English covers wholly, at full strength
put_solid:
    addiu sp, sp, -0x18
    sw    ra, 0x14(sp)
    jal   find_layer
    li    a0, C_SOLID
@@span:
    lw    v0, 0(t0)
    addiu t0, t0, 4
    beqz  v0, @@done
    srl   t4, v0, 24
    sll   v0, v0, 8
    srl   v0, v0, 8
    addu  t3, s1, v0
@@pixel:
    lbu   v0, 0(t1)
    addiu t1, t1, 1
    sll   v0, v0, 2
    addu  v0, v0, t2
    lw    v0, 0(v0)
    addiu t4, t4, -1
    sb    v0, 0(t3)
    srl   v0, v0, 8
    sb    v0, 1(t3)
    srl   v0, v0, 8
    sb    v0, 2(t3)
    bnez  t4, @@pixel
    addiu t3, t3, 3
    b     @@span
    nop
@@done:
    lw    ra, 0x14(sp)
    nop
    jr    ra
    addiu sp, sp, 0x18

; ---- where the English covers the Japanese in a fade: pixel + (English - Japanese) * strength / 256
add_change:
    addiu sp, sp, -0x18
    sw    ra, 0x14(sp)
    jal   find_layer
    li    a0, C_CHANGE
    lw    t4, C_CHANGE + 12(s0)
    move  a3, a2
    sll   t4, t4, 2             ; halfwords
@@colour:
    lh    v0, 0(t2)
    addiu t2, t2, 2
    mult  v0, s2
    addiu t4, t4, -1
    addiu a3, a3, 2
    mflo  v0
    sra   v0, v0, 8
    bnez  t4, @@colour
    sh    v0, -2(a3)
@@span:
    lw    v0, 0(t0)
    addiu t0, t0, 4
    beqz  v0, @@done
    srl   t4, v0, 24
    sll   v0, v0, 8
    srl   v0, v0, 8
    addu  t3, s1, v0
@@pixel:
    lbu   v0, 0(t1)
    addiu t1, t1, 1
    sll   v0, v0, 3
    addu  v0, v0, a2
    lh    v1, 0(v0)
    lbu   t5, 0(t3)
    lh    a0, 2(v0)
    addu  t5, t5, v1
    sltiu v1, t5, 256
    beqz  v1, @@clip0
    sb    t5, 0(t3)
@@green:
    lbu   t6, 1(t3)
    lh    a1, 4(v0)
    addu  t6, t6, a0
    sltiu v1, t6, 256
    beqz  v1, @@clip1
    sb    t6, 1(t3)
@@blue:
    lbu   t7, 2(t3)
    addiu t4, t4, -1
    addu  t7, t7, a1
    sltiu v1, t7, 256
    beqz  v1, @@clip2
    sb    t7, 2(t3)
@@next:
    bnez  t4, @@pixel
    addiu t3, t3, 3
    b     @@span
    nop
@@clip0:
    sra   t5, t5, 31
    nor   t5, t5, zero
    b     @@green
    sb    t5, 0(t3)
@@clip1:
    sra   t6, t6, 31
    nor   t6, t6, zero
    b     @@blue
    sb    t6, 1(t3)
@@clip2:
    sra   t7, t7, 31
    nor   t7, t7, zero
    b     @@next
    sb    t7, 2(t3)
@@done:
    lw    ra, 0x14(sp)
    nop
    jr    ra
    addiu sp, sp, 0x18

; ---- the pixels the English covers in part, and in a fade the second list too
; colours for this frame: r << 8 | b << 24, then what is kept of the pixel (of 256) | g << 16
put_soft:
    addiu sp, sp, -0x18
    sw    ra, 0x14(sp)
    jal   find_layer
    li    a0, C_SOFT
    lw    t4, C_SOFT + 12(s0)
    move  a3, a2
    lui   t9, 0x00FF
    ori   t9, t9, 0x00FF
@@colour:
    lw    v0, 0(t2)             ; r | g << 8 | b << 16 | alpha << 24
    addiu t2, t2, 4
    and   v1, v0, t9
    multu v1, s2
    srl   t5, v0, 24
    srl   t6, t5, 7
    addu  t5, t5, t6            ; alpha of 256
    mflo  v1
    lui   t6, 0xFF00
    ori   t6, t6, 0xFF00
    multu t5, s2
    and   v1, v1, t6
    sw    v1, 0(a3)
    srl   v0, v0, 8
    mflo  t5
    srl   t5, t5, 8
    andi  v0, v0, 0xFF
    multu v0, s2
    bnez  t5, @@some
    li    t6, 256
    li    t5, 1
@@some:
    mflo  v0
    subu  t6, t6, t5
    srl   v0, v0, 8
    sll   v0, v0, 16
    or    v0, v0, t6
    sw    v0, 4(a3)
    addiu t4, t4, -1
    bnez  t4, @@colour
    addiu a3, a3, 8
    xori  t9, s2, 256           ; t9: is there a second list to draw?
@@span:
    lw    v0, 0(t0)
    addiu t0, t0, 4
    beqz  v0, @@list
    srl   t4, v0, 24
    sll   v0, v0, 8
    srl   v0, v0, 8
    addu  t3, s1, v0
@@pixel:
    lbu   v0, 0(t1)
    addiu t1, t1, 1
    sll   v0, v0, 3
    addu  v0, v0, a2
    lw    v1, 4(v0)
    lw    a3, 0(v0)
    lbu   t5, 0(t3)
    lbu   t6, 2(t3)
    lbu   t7, 1(t3)
    sll   t6, t6, 16
    or    t5, t5, t6
    andi  t8, v1, 0x1FF
    multu t5, t8
    srl   v1, v1, 16
    addiu t4, t4, -1
    mflo  t5
    addu  t5, t5, a3
    srl   t6, t5, 8
    multu t7, t8
    sb    t6, 0(t3)
    srl   t5, t5, 24
    sb    t5, 2(t3)
    mflo  t7
    srl   t7, t7, 8
    addu  t7, t7, v1
    sb    t7, 1(t3)
    bnez  t4, @@pixel
    addiu t3, t3, 3
    b     @@span
    nop
@@list:
    bnez  t9, @@span
    li    t9, 0
    lw    ra, 0x14(sp)
    nop
    jr    ra
    addiu sp, sp, 0x18
