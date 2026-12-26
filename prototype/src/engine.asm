; =============================================================================
; Engine test for the proposals: vertical scroll, 2 px per update, double
; buffer (banks 5 and 7), masked sprites and light by attributes.
; Not the game: no rules, no collisions, no clipping (sprites stay inside).
; Set from the command line: WCOLS, WROWS (window, cells), XOFF, LIGHT, ISR_T.
; =============================================================================
        DEVICE ZXSPECTRUM128
WH      equ WROWS*8
TW      equ WCOLS/2
MAPROWS equ 64
MAXSPR  equ 32

        org $4000                       ; the panel, drawn by tools/art.py
        incbin "panel.scr"
        org $5B00                       ; contended, read little
map:    incbin "map.bin"
tiles:  incbin "tiles.bin"
tilecol: incbin "tilecol.bin"
light:                                  ; AND masks, 2*WROWS x 2*WCOLS, wizard at the middle
lgy = -WROWS
        DUP WROWS*2
lgx = -WCOLS
        DUP WCOLS*2
lgd = lgx*lgx+lgy*lgy
        IF LIGHT == 0 || lgd <= 20
        db $47
        ELSE
        IF lgd <= 58
        db $07
        ELSE
        db $05
        ENDIF
        ENDIF
lgx = lgx+1
        EDUP
lgy = lgy+1
        EDUP
        ASSERT $ <= $8000

        org $8000
start:  di
        ld sp,$BFFE
        ld a,$17
        ld (port),a
        ld bc,$7FFD
        out (c),a
        ld hl,$BE00
        ld de,$BE01
        ld bc,256
        ld (hl),$BD
        ldir
        ld a,$C3
        ld ($BDBD),a
        ld hl,isr
        ld ($BDBE),hl
        ld a,$BE
        ld i,a
        im 2
        xor a
        out ($FE),a
        IF 0
        ld hl,$4000
        ld de,$4001
        ld bc,6911
        ld (hl),0
        ldir
        ENDIF
        ld hl,$4000                     ; the panel goes to both screens
        ld de,$C000
        ld bc,6912
        ldir
        ; fill the ring: WH/2 steps of the scroll
        ld b,WH/2
.f:     push bc
        call scroll_step
        pop bc
        djnz .f
        ei

main:   call scroll_step
        call move_all
        call copy_window
        call copy_attrs
        IF BOSSCOL
        call boss_colour
        ENDIF
        call draw_all
        ld a,(sync)
        or a
        jr z,.flip
.w:     halt                            ; 25 fps: two frames an update
        ld a,(frames)
        ld hl,last
        sub (hl)
        cp 2
        jr c,.w
        ld a,(frames)
        ld (last),a
.flip:  ld a,(port)
        xor 8
        ld (port),a
        ld bc,$7FFD
        out (c),a
        ld hl,(updates)
        inc hl
        ld (updates),hl
        jr main

sync:   db 1
last:   db 0
always: db 0
akey5:  dw 0
akey7:  dw 0
port:   db 0
frames: dw 0
updates: dw 0
nspr:   db 16
cam:    dw CAM0                            ; level row at the top of the window
top:    db 0                            ; ring row at the top of the window
wx:     db WCOLS*4-8
wy:     db WH-40

isr:    push af
        push hl
        ld hl,(frames)
        inc hl
        ld (frames),hl
        IF ISR_T > 0                    ; stands for the music and effects
        push bc
        ld bc,ISR_T/26
.d:     dec bc
        ld a,b
        or c
        jr nz,.d
        pop bc
        ENDIF
        pop hl
        pop af
        ei
        reti

; back buffer high byte offset in A: $40 when bank 7 is on display, else $C0
back:   ld a,(port)
        and 8
        ld a,$C0
        ret z
        ld a,$40
        ret

; --- two new rows at the top ---------------------------------------------------
scroll_step:
        ld hl,(cam)
        dec hl
        dec hl
        ld a,h
        and MAPROWS*16/256-1
        ld h,a
        ld (cam),hl
        ld a,(top)
        sub 2
        jr nc,.nw
        add a,WH
.nw:    ld (top),a
        call ring_addr
        ex de,hl                        ; DE = ring row
        ld bc,(cam)
        call .row
        ld bc,(cam)
        inc c
.row:   ; row BC of the level to DE
        push de
        ld a,c
        and 15
        add a,a
        ld (.sub),a
        call map_row                    ; HL = map row of BC
        pop de
        ld b,TW
.t:     push bc
        push hl
        ld l,(hl)
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
.sub equ $+1
        ld bc,0
        add hl,bc
        ld bc,tiles
        add hl,bc
        ldi
        ldi
        pop hl
        pop bc
        inc hl
        djnz .t
        ret
map_row:                                ; HL = map + (BC/16)*TW
        ld h,b
        ld a,c
        and $F0
        ld l,a
        add hl,hl                       ; H = row (BC*16/256)
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,h
        add a,a
        ld l,a
        ld h,high maprows
        ld a,(hl)
        inc l
        ld h,(hl)
        ld l,a
        ret
ring_addr:                              ; HL = ring + A*WCOLS
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        IF WCOLS == 32
        add hl,hl
        add hl,hl
        ELSE
        IF WCOLS == 24
        ld d,h
        ld e,l
        add hl,hl
        add hl,de
        ELSE
        srl h                           ; A*4
        rr l
        ld d,h
        ld e,l
        add hl,hl
        add hl,hl
        add hl,de
        ENDIF
        ENDIF
        ld de,ring
        add hl,de
        ret

; --- the window, from the ring to the back buffer ------------------------------
        IF STACKCOPY == 0
        MACRO COPYLINE                  ; at 32 columns a last LDI would carry into D
        IF WCOLS == 32
        DUP 31
        ldi
        EDUP
        ld b,(hl)
        inc hl
        ex de,hl
        ld (hl),b
        ex de,hl
        ELSE
        DUP WCOLS
        ldi
        EDUP
        ENDIF
        ENDM
copy_window:
        ld a,(top)
        ld c,a
        ld a,WH
        sub c
        ld iyl,a                        ; lines before the ring wraps
        ld a,(top)
        call ring_addr
        call back
        ld d,a
        ld e,XOFF
        ld ixl,WROWS
.cell:  ld a,iyl
        or a
        jr nz,.nz
        ld hl,ring
        ld a,WH
        ld iyl,a
.nz:    cp 8
        jp c,.slow
        sub 8
        ld iyl,a
        ld a,e
        DUP 7
        COPYLINE
        ld e,a
        inc d
        EDUP
        COPYLINE
        ld e,a
.next:  add a,32
        ld e,a
        jr c,.third
        ld a,d
        sub 7
        ld d,a
        dec ixl
        jp nz,.cell
        ret
.third: inc d
        dec ixl
        jp nz,.cell
        ret
.slow:  ld a,8
.sl:    ex af,af'
        push de
        ld bc,WCOLS
        ldir
        pop de
        inc d
        dec iyl
        jr nz,.sn
        ld hl,ring
        ld a,WH
        ld iyl,a
.sn:    ex af,af'
        dec a
        jr nz,.sl
        dec d
        ld a,e
        jp .next

        ELSE
copy_window:
; Stack copy: 12 or 8 bytes a round, interrupts off (test only: longer than a
; frame it would lose one; the measure counts T-states, not interrupts).
; Every source address is written into the unrolled code first.
        MACRO POP6
        pop af
        pop bc
        pop de
        pop hl
        pop ix
        pop iy
        ENDM
        MACRO PUSH6
        push iy
        push ix
        push hl
        push de
        push bc
        push af
        ENDM
        MACRO POP4
        pop af
        pop bc
        pop de
        pop hl
        ENDM
        MACRO PUSH4
        push hl
        push de
        push bc
        push af
        ENDM
        di
        ld (.sp),sp
        ld a,(top)
        call ring_addr                  ; HL = first source
        call back
        cp $40
        ld a,(top)
        jp z,.to5
        ld ix,code7
        jr .go
.to5:   ld ix,code5
.go:    ld c,a
        ld a,WH
        sub c
        ld b,a                          ; lines before the wrap
        ld c,WH
.p:     ld (ix+1),l
        ld (ix+2),h
        ld de,12
        add hl,de
        ld (ix+LEN1+1),l
        ld (ix+LEN1+2),h
        IF WCOLS == 32
        add hl,de
        ld (ix+LEN1*2+1),l
        ld (ix+LEN1*2+2),h
        ld de,8
        ENDIF
        IF WCOLS == 20
        ld de,8
        ENDIF
        add hl,de
        ld de,LINELEN
        add ix,de
        djnz .nw
        ld hl,ring
.nw:    dec c
        jr nz,.p
        call back
        cp $40
        jp z,code5
        jp code7
.sp equ copy_sp+1
copy_end:
copy_sp: ld sp,0
        ei
        ret
        MACRO COPYCODE base
cl = 0
        DUP WH
ca = base+((cl&$C0)<<5)+((cl&7)<<8)+((cl&$38)<<2)+XOFF
        ld sp,0
        POP6
        ld sp,ca+12
        PUSH6
        ld sp,0
        IF WCOLS == 20
        POP4
        ld sp,ca+20
        PUSH4
        ELSE
        POP6
        ld sp,ca+24
        PUSH6
        ENDIF
        IF WCOLS == 32
        ld sp,0
        POP4
        ld sp,ca+32
        PUSH4
        ENDIF
cl = cl+1
        EDUP
        jp copy_end
        ENDM
LEN1    equ 22
LINELEN equ (WCOLS==32)*(-58)+(WCOLS==24)*(-44)+(WCOLS==20)*(-36)
code5:  COPYCODE $4000
code7 equ code5
        ENDIF
; --- attributes: colour of the tile AND the light around the wizard ------------
copy_attrs:
        ld a,(cam)
        add a,4
        and $F8
        ld b,a
        ld a,(wx)
        and $F8
        ld c,a
        ld a,(wy)
        rrca
        rrca
        rrca
        and 31
        or b
        ld b,a                          ; (row bits mixed: any change differs)
        ld a,(wy)
        rlca
        rlca
        and 3
        or c
        ld c,a
        ld hl,akey5
        ld a,(port)
        and 8
        jr nz,$+5
        ld hl,akey7
        ld a,(always)
        or a
        jr nz,.do
        ld a,(hl)
        cp b
        jr nz,.do
        inc hl
        ld a,(hl)
        cp c
        ret z
        dec hl
.do:    ld (hl),b
        inc hl
        ld (hl),c
        ; light table corner: row WROWS - wy/8, column WCOLS - wx/8
        ld a,(wy)
        rrca
        rrca
        rrca
        and 31
        ld c,a
        ld a,WROWS-1
        sub c
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        IF WCOLS == 32
        add hl,hl
        add hl,hl
        ELSE
        IF WCOLS == 24
        ld d,h
        ld e,l
        add hl,hl
        add hl,de
        ELSE
        srl h                           ; *8, + *32
        rr l
        ld d,h
        ld e,l
        add hl,hl
        add hl,hl
        add hl,de
        ENDIF
        ENDIF
        ld a,(wx)
        rrca
        rrca
        rrca
        and 31
        ld c,a
        ld a,WCOLS-1
        sub c
        ld c,a
        ld b,0
        add hl,bc
        ld bc,light
        add hl,bc
        push hl
        call back
        add a,$18
        ld h,a
        ld l,XOFF
        push hl
        ld bc,(cam)                     ; the cell shows the row of its middle
        inc c
        inc c
        inc c
        inc c
        jr nz,$+3
        inc b
        ld ixl,WROWS
.row:   push bc
        call map_row
        ld de,colbuf                    ; colours of the row, two cells a tile
        ld b,TW
.c:     push hl
        ld l,(hl)
        ld h,high tilecol2
        ld a,(hl)
        pop hl
        inc hl
        ld (de),a
        inc e
        ld (de),a
        inc e
        djnz .c
        pop bc
        pop hl                          ; screen
        pop de                          ; light
        push bc
        ld b,high colbuf
        ld c,low colbuf
        DUP WCOLS
        ld a,(bc)
        ex de,hl
        and (hl)
        ex de,hl
        ld (hl),a
        inc c
        inc de
        inc l
        EDUP
        ex de,hl                        ; next light row
        ld bc,WCOLS
        add hl,bc
        ex de,hl
        ld bc,32-WCOLS                  ; next screen row (INC L wrapped if 32)
        IF WCOLS == 32
        ld a,l
        or a
        jr nz,$+3
        inc h
        ELSE
        add hl,bc
        ENDIF
        pop bc
        push de
        push hl
        ld a,c
        add a,8
        ld c,a
        jr nc,.nc
        inc b
        ld a,b
        and MAPROWS*16/256-1
        ld b,a
.nc:    dec ixl
        jp nz,.row
        pop hl
        pop de
        ret

boss_colour:                            ; 6 x 6 cells of the first object
        ld a,(objs+2)
        rrca
        rrca
        rrca
        and 31
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,(objs+1)
        add a,4
        rrca
        rrca
        rrca
        and 31
        add a,XOFF
        ld e,a
        call back
        add a,$18
        ld d,a
        add hl,de
        ld de,32-6
        ld b,7
        ld a,BOSSCOL
.r:     DUP 6
        ld (hl),a
        inc hl
        EDUP
        add hl,de
        djnz .r
        ret

; --- movement: enemies drift and bounce, the wizard follows QAOP ---------------
move_all:
        ld ix,objs
        ld b,MAXSPR
.m:     ld a,(ix+1)
        add a,(ix+3)
        ld (ix+1),a
        cp (ix+5)
        jr c,.yok
        ld a,(ix+3)
        neg
        ld (ix+3),a
        add a,(ix+1)
        ld (ix+1),a
.yok:   ld a,(ix+2)
        add a,(ix+4)
        cp (ix+6)
        jr c,.vok
        xor a
.vok:   ld (ix+2),a
        ld de,8
        add ix,de
        djnz .m
        ld hl,wx
        ld bc,$DFFE
        in a,(c)
        rra                             ; P right
        jr c,.nr
        ld d,a
        ld a,(hl)
        cp WCOLS*8-24
        jr nc,.nr0
        add a,2
        ld (hl),a
.nr0:   ld a,d
.nr:    rra                             ; O left
        jr c,.nl
        ld a,(hl)
        or a
        jr z,.nl
        sub 2
        ld (hl),a
.nl:    inc hl
        ld b,$FB
        in a,(c)
        rra                             ; Q up
        jr c,.nu
        ld a,(hl)
        cp 9
        jr c,.nu
        sub 2
        ld (hl),a
.nu:    ld b,$FD
        in a,(c)
        rra                             ; A down
        ret c
        ld a,(hl)
        cp WH-18
        ret nc
        add a,2
        ld (hl),a
        ret

; --- sprites ---------------------------------------------------------------------
draw_all:
        ld ix,objs
        ld a,(nspr)
        or a
        jr z,.wiz
        ld b,a
.o:     push bc
        ld c,(ix+1)
        ld b,(ix+2)
        ld a,(ix+0)
        call draw
        pop bc
        ld de,8
        add ix,de
        djnz .o
.wiz:   ld bc,(wx)
        xor a
        ; fall into draw
; A type, C x, B y
draw:   add a,a
        add a,a
        add a,a
        ld l,a
        ld h,high types
        ld e,(hl)
        inc l
        ld d,(hl)                       ; DE graphic
        inc l
        ld a,(hl)
        inc l
        ld (sp_w),a
        ld a,(hl)
        inc l
        ld (sp_h),a
        ld a,(hl)
        inc l
        ld h,(hl)
        ld l,a                          ; HL = bytes a shift
        ex de,hl
        ld a,c
        and 6
        jr z,.s0
.sh:    add hl,de
        sub 2
        jr nz,.sh
.s0:    ex de,hl
        ld a,b                          ; screen address
        rrca
        rrca
        rrca
        and $18
        ld h,a
        ld a,b
        and 7
        or h
        ld h,a
        call back
        or h
        ld h,a
        ld a,b
        add a,a
        add a,a
        and $E0
        ld l,a
        ld a,c
        rrca
        rrca
        rrca
        and 31
        add a,XOFF
        or l
        ld l,a
sp_h equ $+1
        ld b,0
sp_w equ $+1
        ld a,0
        cp 4
        jp z,draw_4
        cp 3
        jp nz,draw_any
.l3:    ld a,l
        ld iyl,a
        DUP 3
        ld a,(de)
        and (hl)
        ld c,a
        inc de
        ld a,(de)
        or c
        ld (hl),a
        inc de
        inc l
        EDUP
        ld a,iyl
        ld l,a
        inc h
        ld a,h
        and 7
        jr z,.nx
        djnz .l3
        ret
.nx:    ld a,l
        add a,32
        ld l,a
        jr c,.n2
        ld a,h
        sub 8
        ld h,a
.n2:    djnz .l3
        ret
draw_4:
.l4:    ld a,l
        ld iyl,a
        DUP 4
        ld a,(de)
        and (hl)
        ld c,a
        inc de
        ld a,(de)
        or c
        ld (hl),a
        inc de
        inc l
        EDUP
        ld a,iyl
        ld l,a
        inc h
        ld a,h
        and 7
        jr z,.nx
        djnz .l4
        ret
.nx:    ld a,l
        add a,32
        ld l,a
        jr c,.n2
        ld a,h
        sub 8
        ld h,a
.n2:    djnz .l4
        ret
draw_any:
        ld iyh,a
.ln:    ld a,l
        ld iyl,a
        push bc
        ld b,iyh
.b:     ld a,(de)
        and (hl)
        ld c,a
        inc de
        ld a,(de)
        or c
        ld (hl),a
        inc de
        inc l
        djnz .b
        pop bc
        ld a,iyl
        ld l,a
        inc h
        ld a,h
        and 7
        jr nz,.n
        ld a,l
        add a,32
        ld l,a
        jr c,.n
        ld a,h
        sub 8
        ld h,a
.n:     djnz .ln
        ret

        include "sprites.inc"
        MACRO TYPE n,w,h
        dw gfx+n
        db w,h
        dw w*h*2
        dw 0
        ENDM
        ALIGN 256
types:  TYPE SPR_WIZARD,SPR_WIZARD_W,SPR_WIZARD_H
        TYPE SPR_INFANTRY,SPR_INFANTRY_W,SPR_INFANTRY_H
        TYPE SPR_ARCHER,SPR_ARCHER_W,SPR_ARCHER_H
        TYPE SPR_MAGE,SPR_MAGE_W,SPR_MAGE_H
        TYPE SPR_HORSE,SPR_HORSE_W,SPR_HORSE_H
        TYPE SPR_CATAPULT,SPR_CATAPULT_W,SPR_CATAPULT_H
        TYPE SPR_BOSS,SPR_BOSS_W,SPR_BOSS_H
        TYPE SPR_BOLT,SPR_BOLT_W,SPR_BOLT_H
        ALIGN 32
colbuf: ds 32
        ALIGN 256
maprows:
mr = 0
        DUP MAPROWS
        dw map+mr*TW
mr = mr+1
        EDUP
        ; type, x, y, dx, dy, x limit, y limit
objs:   include "objs.inc"
        ALIGN 256
tilecol2: incbin "tilecol_b.bin"
gfx:
        IF STACKCOPY
        incbin "sprites.bin",0,SPR_ARCHER
        ELSE
        incbin "sprites.bin"
        ENDIF
ring:   ds WCOLS*WH
        ASSERT $ <= $BD00
        SAVESNA SNAFILE,start
