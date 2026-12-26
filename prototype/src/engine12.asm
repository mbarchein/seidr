; =============================================================================
; Engine test, second version: 12 x 16 sprites in eight directions with a walk
; cycle, 256-pixel-wide window, HUD of two rows in a 3 x 5 font.
; The sprites are composed on the background ring (bank 2) with their graphics
; paged at $C000, the ring is copied to the hidden screen, then it is restored.
; No collisions, no rules. From the command line: WROWS, LIGHT, ISR_T, BOSSCOL,
; CAM0, NSPR.
; Object: +0 type, +1 x, +2 y+32, +3 direction (0 north, clockwise), +4 timer,
;         +5 animation, +6 slowness mask, +7 x limit
; =============================================================================
        DEVICE ZXSPECTRUM128
WCOLS   equ 32
WH      equ WROWS*8
MAPROWS equ 64
T_BOLT  equ 6
T_BOSS  equ 7

        org $4000
        incbin "panel.scr"
        org $5B00
map:    incbin "map.bin"
tiles:  incbin "tiles.bin"

        org $8000
start:  di
        ld sp,$BFFE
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
        ld a,7
        call page
        ld hl,$4000
        ld de,$C000
        ld bc,6912
        ldir
        ld b,WH/2+4
.f:     push bc
        call scroll_step
        pop bc
        djnz .f
        ei

main:   ld hl,tick
        inc (hl)
        call wizard
        ld a,(scr)
        or a
        call nz,scroll_step
        call objects
        call draw_all
        ld a,7
        call page
        call copy_window
        call copy_attrs
        call restore_all
        ld a,(sync)
        or a
        jr z,.flip
.w:     halt                            ; one update every RATE frames
        ld a,(frames)
        ld hl,last
        sub (hl)
        ld hl,rate
        cp (hl)
        jr c,.w
        ld a,(frames)
        ld (last),a
.flip:  ld a,(port)
        xor 8
        ld (port),a
        ld a,7
        call page
        ld hl,(updates)
        inc hl
        ld (updates),hl
        jr main

sync:   db 1
rate:   db 3
last:   db 0
port:   db $10
frames: dw 0
updates: dw 0
always: db BOSSCOL
force:  db 0
demo:   db 1
tick:   db 0
scr:    db 0
nspr:   db NSPR
cam:    dw CAM0+WH+8
top:    db 0
ctop:   db 0
akey5:  ds 3,255
akey7:  ds 3,255
seed:   dw $1D2B

page:   push hl                         ; bank A at $C000, the display unchanged
        ld hl,port
        or (hl)
        ld bc,$7FFD
        out (c),a
        pop hl
        ret

isr:    push af
        push hl
        ld hl,(frames)
        inc hl
        ld (frames),hl
        IF ISR_T > 0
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

back:   ld a,(port)
        and 8
        ld a,$C0
        ret z
        ld a,$40
        ret

rnd:    push hl
        ld hl,(seed)
        ld a,h
        rra
        ld a,l
        rra
        xor h
        ld h,a
        ld a,l
        rra
        ld a,h
        rra
        xor l
        ld l,a
        xor h
        ld h,a
        ld (seed),hl
        pop hl
        ret

; --- movement --------------------------------------------------------------------
dxt:    db 0,2,2,2,0,-2,-2,-2
dyt:    db -2,-2,0,2,2,2,0,-2
; keys (bits up, down, left, right) to direction, 255 none
keydir: db 255,0,4,255,6,7,5,6,2,1,3,2,255,0,4,255
; sign of x (0 left, 1 near, 2 right) * 3 + sign of y (0 above, 1, 2 below)
toward: db 7,6,5, 0,4,4, 1,2,3

wizard: xor a
        ld (scr),a
        ld ix,objs
        ld e,0
        ld bc,$FBFE
        in a,(c)
        rra
        jr c,$+4
        set 0,e
        ld b,$FD
        in a,(c)
        rra
        jr c,$+4
        set 1,e
        ld b,$DF
        in a,(c)
        rra
        jr c,$+4
        set 3,e
        rra
        jr c,$+4
        set 2,e
        ld a,e
        or a
        jr z,.nokey
        xor a
        ld (demo),a
        jr .key
.nokey: ld a,(demo)
        or a
        jr z,.idle
        ld a,(tick)                     ; attract: the eight directions in turn
        rrca
        rrca
        rrca
        rrca
        and 7
        jr .dir
.key:   ld d,0
        ld hl,keydir
        add hl,de
        ld a,(hl)
        cp 255
        jr z,.idle
.dir:   ld (ix+3),a
        inc (ix+5)
        ld e,a
        ld d,0
        ld hl,dxt
        add hl,de
        ld a,(ix+1)
        add a,(hl)
        cp (ix+7)
        jr nc,.nx
        ld (ix+1),a
.nx:    ld hl,dyt
        add hl,de
        ld a,(hl)
        or a
        jr z,.idle
        jp p,.dn
        ld a,(ix+2)
        cp 32+WH*9/16
        jr nc,.dn
        ld a,2                          ; the level moves instead of the wizard
        ld (scr),a
        ret
.dn:    ld a,(ix+2)
        add a,(hl)
        cp 32+WH-15
        ret nc
        ld (ix+2),a
.idle:  ld a,(force)
        or a
        ret z
        ld a,2
        ld (scr),a
        ret

objects:
        ld a,(nspr)
        or a
        ret z
        ld b,a
        ld ix,objs+8
.o:     push bc
        call object
        pop bc
        ld de,8
        add ix,de
        djnz .o
        ret
object: ld a,(scr)
        add a,(ix+2)
        ld (ix+2),a
        ld a,(ix+0)
        cp T_BOSS
        jp z,boss
        ld a,(tick)
        and (ix+6)
        ret nz
        inc (ix+5)
        ld a,(ix+0)
        cp T_BOLT
        jp z,bolt
        call step
        jr nc,.in
        ld a,8                          ; a side of the window: mirror
        sub (ix+3)
        and 7
        ld (ix+3),a
.in:    ld a,(ix+2)
        cp 32+WH
        jr c,.low
        call rnd                        ; left by the bottom: back at the top
        and $7E
        add a,56
        ld (ix+1),a
        ld (ix+2),12
        ld (ix+3),4
        ret
.low:   cp 12
        jr nc,.t
        ld (ix+3),4
.t:     dec (ix+4)
        ret nz
        call rnd
        and 15
        add a,10
        ld (ix+4),a
        call rnd
        cp 96
        jr nc,.chase
        and 7
        ld (ix+3),a
        ret
.chase: ld a,(objs+1)
        sub (ix+1)
        call .sign
        ld c,a
        add a,a
        add a,c
        ld c,a
        ld a,(objs+2)
        sub (ix+2)
        call .sign
        add a,c
        ld e,a
        ld d,0
        ld hl,toward
        add hl,de
        ld a,(hl)
        ld (ix+3),a
        ret
.sign:  jr c,.neg                       ; A = object minus me: 0, 1 (near), 2
        cp 10
        ld a,1
        ret c
        inc a
        ret
.neg:   cp -10
        ld a,1
        ret nc
        dec a
        ret
; one step in its direction; carry: the side stopped it
step:   ld e,(ix+3)
        ld d,0
        ld hl,dyt
        add hl,de
        ld a,(ix+2)
        add a,(hl)
        ld (ix+2),a
        ld hl,dxt
        add hl,de
        ld a,(ix+1)
        add a,(hl)
        cp (ix+7)
        ccf
        ret c
        ld (ix+1),a
        ret
bolt:   call step
        call nc,step
        call nc,step
        jr c,.new
        ld a,(ix+2)
        cp 20
        jr c,.new
        cp 32+WH
        ret c
.new:   ld a,(objs+1)
        add a,2
        ld (ix+1),a
        ld a,(objs+2)
        add a,4
        ld (ix+2),a
        ld a,(objs+3)
        ld (ix+3),a
        ret
boss:   ld a,(scr)                      ; stays with the window
        neg
        add a,(ix+2)
        ld (ix+2),a
        ld a,(tick)
        and 1
        ret nz
        inc (ix+5)
        ld a,(ix+2)
        ld c,a
        call step
        ld a,(ix+2)
        cp 34
        jr c,.turn
        cp 32+44
        jr nc,.turn
        dec (ix+4)
        ret nz
        ld (ix+4),14
        ld a,(ix+3)
        inc a
        and 7
        ld (ix+3),a
        ret
.turn:  ld (ix+2),c
        ld a,(ix+3)
        add a,4
        and 7
        ld (ix+3),a
        ret

; --- sprites on the ring ----------------------------------------------------------
        MACRO CELL last
        ld a,(hl)
        ld (bc),a
        inc bc
        ex de,hl
        and (hl)
        inc hl
        or (hl)
        inc hl
        ex de,hl
        ld (hl),a
        IF last == 0
        inc l
        ENDIF
        ENDM
        MACRO NEXTROW w
        ld a,l
        add a,33-w
        ld l,a
        jr nc,$+3
        inc h
        dec ixl
        ENDM

draw_all:
        ld hl,save
        ld (savep),hl
        ld hl,recs
        ld (recp),hl
        ld a,(nspr)
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,objs
        add hl,de
        ld a,(nspr)
        inc a
        ld b,a
.o:     push bc
        push hl
        push hl
        pop ix
        call draw
        pop hl
        ld de,-8
        add hl,de
        pop bc
        djnz .o
        ret                             ; the wizard, object 0, is the last

draw:   ld a,(ix+0)
        add a,a
        add a,a
        add a,a
        add a,a
        ld l,a
        ld h,high types
        ld a,(hl)
        call page
        inc l
        ld a,(hl)
        ld (.h),a
        ld a,l
        add a,3
        ld l,a
        ld a,(ix+1)
        and 6
        ld e,a
        rrca
        add a,l
        ld l,a
        ld a,(hl)
        ld (wid),a
        ld a,l                          ; +8 + shift * 2
        and $F0
        add a,8
        add a,e
        ld l,a
        ld e,(hl)
        inc l
        ld d,(hl)
        push de                         ; offset of the shift
        ld a,(ix+5)                     ; frame: 0 1 0 2
        rrca
        and 3
        ld c,0
        cp 1
        jr c,.fr
        jr z,.f1
        cp 3
        jr nz,.fr
        inc c
.f1:    inc c
.fr:    ld a,(ix+3)
        ld b,a
        add a,a
        add a,b
        add a,c                         ; direction * 3 + frame
        add a,a
        ld e,a
        ld d,0
        ld a,(ix+0)
        ld l,a
        ld h,d
        add hl,hl                       ; type * 48
        add hl,hl
        add hl,hl
        add hl,hl
        ld b,h
        ld c,l
        add hl,hl
        add hl,bc
        add hl,de
        ld de,ftab
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        pop de
        add hl,de
        ex de,hl                        ; DE = graphic
.h equ $+1
        ld c,0                          ; C rows left, B y
        ld a,(ix+2)
        sub 32
        jr nc,.top
        neg                             ; rows over the window
        cp c
        ret nc
        ld b,a
        ld a,c
        sub b
        ld c,a
        ld a,(wid)
        add a,a
        ld l,a
        ld h,0
        ex de,hl
.sk:    add hl,de
        djnz .sk
        ex de,hl
        xor a
.top:   cp WH
        ret nc
        ld b,a
        ld a,WH
        sub b
        cp c
        jr nc,.bot
        ld c,a
.bot:   ld a,(top)
        add a,b
        jr c,.wr
        cp WH
        jr c,.nw
.wr:    sub WH
.nw:    ld b,a                          ; ring row
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,(ix+1)
        rrca
        rrca
        rrca
        and 31
        ld (.col),a
        or l
        ld l,a
        ld a,h
        add a,high ring
        ld h,a
        ld a,WH
        sub b
        cp c
        jr nc,.one
        ld b,a
        ld a,c
        sub b
        push af
        ld a,b
        call seg
        pop af
.col equ $+1
        ld hl,ring
        jp seg
.one:   ld a,c

; A rows of the graphic DE to HL, WID bytes wide, saving what was there
seg:    ld ixl,a
        ld bc,(savep)
        push hl
        ld hl,(recp)
        ld (hl),c
        inc hl
        ld (hl),b
        inc hl
        ld (recp),hl
        pop hl
        ld (.r),a
        ld a,l
        ld (bc),a
        inc bc
        ld a,h
        ld (bc),a
        inc bc
        ld a,(wid)
        ld (bc),a
        inc bc
.r equ $+1
        ld a,0
        ld (bc),a
        inc bc
        ld a,(wid)
        cp 3
        jr z,.w3
        jp nc,.w7
.w2:    CELL 0
        CELL 1
        NEXTROW 2
        jp nz,.w2
        ld (savep),bc
        ret
.w3:    CELL 0
        CELL 0
        CELL 1
        NEXTROW 3
        jp nz,.w3
        ld (savep),bc
        ret
.w7:
        DUP 6
        CELL 0
        EDUP
        CELL 1
        NEXTROW 7
        jp nz,.w7
        ld (savep),bc
        ret

restore_all:
        ld hl,(recp)
.n:     ld de,recs
        or a
        sbc hl,de
        ret z
        add hl,de
        dec hl
        ld d,(hl)
        dec hl
        ld e,(hl)
        push hl
        ex de,hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld a,(hl)
        inc hl
        ld c,(hl)
        ld ixl,c
        inc hl
        cp 3
        jr z,.w3
        jr nc,.w7
.w2:    ldi
        ldi
        ld a,e
        add a,30
        ld e,a
        jr nc,$+3
        inc d
        dec ixl
        jr nz,.w2
        pop hl
        jr .n
.w3:    ldi
        ldi
        ldi
        ld a,e
        add a,29
        ld e,a
        jr nc,$+3
        inc d
        dec ixl
        jr nz,.w3
        pop hl
        jr .n
.w7:
        DUP 7
        ldi
        EDUP
        ld a,e
        add a,25
        ld e,a
        jr nc,$+3
        inc d
        dec ixl
        jr nz,.w7
        pop hl
        jp .n

; --- two new rows at the top of the ring --------------------------------------------
scroll_step:
        ld hl,(cam)
        dec hl
        dec hl
        ld a,h
        and MAPROWS*16/256-1
        ld h,a
        ld (cam),hl
        ld a,l
        and 7
        cp 2                            ; the middle of the top cell is a new row
        call z,colour_row
        ld a,(top)
        sub 2
        jr nc,.nw
        add a,WH
.nw:    ld (top),a
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,ring
        add hl,de
        ex de,hl
        ld bc,(cam)
        call .row
        ld bc,(cam)
        inc c
.row:   ld a,c
        and 15
        add a,a
        add a,low tiles
        ld (.sub),a
        ld a,high tiles
        adc a,0
        ld (.sub+1),a
        call map_row
        ld a,16
.t:     ld c,(hl)
        inc hl
        push hl
        ld l,c
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
.sub equ $+1
        ld bc,0
        add hl,bc
        ldi
        ldi
        pop hl
        dec a
        jr nz,.t
        ret
map_row:                                ; HL = map + (BC / 16) * 16
        ld a,c
        and $F0
        ld l,a
        ld h,b
        push de
        ld de,map
        add hl,de
        pop de
        ret
colour_row:                             ; colours of the cell row at CAM + 4
        ld a,(ctop)
        or a
        jr nz,$+4
        ld a,WROWS
        dec a
        ld (ctop),a
        call crow_addr
        ld de,cdim
        add hl,de
        ex de,hl
        ld bc,(cam)
        inc c                           ; (CAM and 7 is 2: no carry)
        inc c
        inc c
        inc c
        call map_row
        ld b,16
.c:     push hl
        ld l,(hl)
        ld h,high tilecol
        ld a,(hl)
        ld (de),a
        inc de
        ld (de),a
        dec de
        set 4,l
        ld a,(hl)
        ld hl,clit-cdim
        add hl,de
        ld (hl),a
        inc hl
        ld (hl),a
        inc de
        inc de
        pop hl
        inc hl
        djnz .c
        ret
crow_addr:                              ; HL = A * 32
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ret

; --- the ring to the hidden screen ------------------------------------------------------
        MACRO COPYLINE
        DUP 31
        ldi
        EDUP
        ld b,(hl)                       ; a last LDI would carry into D
        inc hl
        ex de,hl
        ld (hl),b
        ex de,hl
        ENDM
copy_window:
        ld a,(top)
        ld c,a
        ld a,WH
        sub c
        ld iyl,a
        ld a,(top)
        call crow_addr
        ld de,ring
        add hl,de
        call back
        ld d,a
        ld e,0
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

; --- colours: the dim ring, then the lit one inside the halo ---------------------------------
copy_attrs:
        ld a,(objs+1)
        add a,7
        rrca
        rrca
        rrca
        and 31
        ld (wxc),a
        ld c,a
        ld a,(objs+2)
        sub 24
        rrca
        rrca
        rrca
        and 31
        ld (wyc),a
        ld b,a
        ld hl,akey5
        ld a,(port)
        and 8
        jr nz,$+5
        ld hl,akey7
        ld a,(ctop)
        ld e,a
        ld a,(always)
        ld d,a
        ld a,(hl)
        cp e
        jr z,$+3
        inc d
        ld (hl),e
        inc hl
        ld a,(hl)
        cp c
        jr z,$+3
        inc d
        ld (hl),c
        inc hl
        ld a,(hl)
        cp b
        jr z,$+3
        inc d
        ld (hl),b
        ld a,d
        or a
        ret z
        call back
        add a,$18
        ld d,a
        ld e,0
        ld a,(ctop)
        push af
        call crow_addr
        IF LIGHT
        ld bc,cdim
        ELSE
        ld bc,clit
        ENDIF
        add hl,bc
        pop bc
        ld a,WROWS
        sub b
        push bc
        call .rows
        pop af
        IF LIGHT
        ld hl,cdim
        ELSE
        ld hl,clit
        ENDIF
        or a
        call nz,.rows
        IF LIGHT
        ld a,(wyc)
        sub 5
        ld c,a                          ; C row, IXL how many left
        ld ixl,11
        ld de,halo
.h:     push de
        ld a,(de)
        ld b,a                          ; half width
        ld a,c
        cp WROWS
        jr nc,.skip
        ld a,(wxc)
        sub b
        jr nc,$+3
        xor a
        ld e,a                          ; first column
        ld a,(wxc)
        add a,b
        cp 32
        jr c,$+4
        ld a,31
        sub e
        inc a
        ld b,a                          ; how many
        push bc
        ld a,(ctop)
        add a,c
        cp WROWS
        jr c,$+4
        sub WROWS
        call crow_addr
        ld d,0
        add hl,de
        push de
        ld de,clit
        add hl,de
        pop de
        ld a,c
        push hl
        call crow_addr
        add hl,de
        call back
        add a,$18
        add a,h
        ld h,a
        ex de,hl
        pop hl
        ld c,b
        ld b,0
        ldir
        pop bc
.skip:  pop de
        inc de
        inc c
        dec ixl
        jr nz,.h
        ENDIF
        IF BOSSCOL
        ld a,(objs+8+2)
        sub 32
        rrca
        rrca
        rrca
        and 31
        call crow_addr
        ld a,(objs+8+1)
        rrca
        rrca
        rrca
        and 31
        or l
        ld l,a
        call back
        add a,$18
        add a,h
        ld h,a
        ld de,32-7
        ld b,7
        ld a,BOSSCOL
.b:     DUP 7
        ld (hl),a
        inc hl
        EDUP
        add hl,de
        djnz .b
        ENDIF
        ret
.rows:  ld ixl,a
.rw:    DUP 32
        ldi
        EDUP
        dec ixl
        jp nz,.rw
        ret
halo:   db 2,4,5,6,6,6,6,6,5,4,2
wxc:    db 0
wyc:    db 0
wid:    db 0
savep:  dw 0
recp:   dw 0

        include "objs.inc"
        include "sprites.inc"           ; ftab: 24 graphics a type
        ALIGN 256
types:  include "types.inc"
        ALIGN 256
tilecol: incbin "tilecol12.bin"         ; +0 dim, +16 lit
recs:   ds 128
cdim:   ds WROWS*32
clit:   ds WROWS*32
save:   ds 33*52+7*48+16
        ALIGN 256
ring:   ds 32*WH
        ASSERT $ <= $BD00
        SLOT 3
        PAGE 0
        org $C000
        incbin "bank0.bin"
        PAGE 1
        org $C000
        incbin "bank1.bin"
        PAGE 3
        org $C000
        incbin "bank3.bin"
        PAGE 4
        org $C000
        incbin "bank4.bin"
        PAGE 6
        org $C000
        incbin "bank6.bin"
        PAGE 0
        SAVESNA SNAFILE,start
