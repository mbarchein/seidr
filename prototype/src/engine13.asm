; =============================================================================
; Seidr, engine test, third version: every enemy attacks in its own way, the
; bosses follow scripts, shots hit the wizard and his fire hits them. While the
; level does not scroll only the cells that changed are copied to the screen.
; Solid tiles stop the wizard and the troops, tall ones also the shots. Guards rise
; from behind the parapets to shoot. Traps, food and six powers (keys 1 to 6) are
; tiles that act under the wizard's feet.
; From the command line: WROWS, CAM0, NSPR; from scene.inc: BOSSID...
; Object (16 bytes): +0 type, +1 x, +2 y+32, +3 direction (0 north, clockwise),
;   +4 timer, +5 animation, +6 slowness mask, +7 x limit, +8 attack timer,
;   +9 state (0 walks, 1 prepares, 2 rushes, 3 boss returns, 4 guard behind a
;   parapet), +10 its timer, +11 hits, +12 rows shown (0 all), +13 step of a guard
;   +0 = 255: nobody there
; Shot (16 bytes): +0 type (255 free), +1 x, +2 y+32, +3 direction, +4 life,
;   +5 animation, +6 +7 fractions of x and y, +8 vx, +10 vy (8.8), +12 kind,
;   +13 heading in 16ths, or y on the ground, +14 spins, +15 colour
; =============================================================================
        DEVICE ZXSPECTRUM128
        include "scene.inc"
WCOLS   equ 32
WH      equ WROWS*8
MAPROWS equ 64
        IF BOSSID
NSHOT   equ 11
        ELSE
NSHOT   equ 8                           ; fewer where the level scrolls: it keeps 16.7 fps
        ENDIF
SOLID   equ 1
TALL    equ 2
SPECIAL equ 4
SPIKES  equ 15                          ; tiles, as EXTRA in art12.py
PLATE   equ 16
SNARE   equ 17
HORN    equ 18
APPLE   equ 19
POWER1  equ 20
LIFE    equ 37
T_BOLT  equ 6
T_BOSS  equ 7
T_ARROW equ 8
T_SPEAR equ 9
T_AXE   equ 10
T_ORB   equ 11
T_BOULDER equ 12
T_FLAME equ 13
T_VENOM equ 14
T_STAR  equ 15
T_HAMMER equ 16
T_PUFF  equ 17
T_MARKER equ 18
T_CLOUD equ 19
T_DRAGON equ 20
K_STRAIGHT equ 0
K_HOMING equ 1
K_LOB   equ 2
K_RETURN equ 3
K_FX    equ 4
K_BOLT  equ 5

        org $4000
        incbin "panel.scr"
        org $5B00
map:    incbin "map.bin"
tiles:  incbin "tiles.bin"

; --- code that runs seldom, in contended memory -----------------------------------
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
        ld hl,shots
        ld de,16
        ld b,NSHOT
.s:     ld (hl),255
        add hl,de
        djnz .s
        IF BOSSID == 0
        ld a,(cam)
        neg
        and 15
        add a,32
        ld c,a
        ld hl,(cam)
        ld de,15
        add hl,de
        call hl16
        ld b,10
.g:     push bc
        push af
        call post_at
        pop af
        pop bc
        inc a
        and 63
        ld e,a
        ld a,c
        add a,16
        ld c,a
        ld a,e
        djnz .g
        ENDIF
        IF BOSSID
        ld hl,song_boss
        ELSE
        ld hl,song_stage
        ENDIF
        call music_play
        ei
        jp main
hl16:   ld a,l                          ; A = HL / 16, the map row
        srl h
        rra
        srl h
        rra
        rra
        rra
        and 63
        ret

; the guard of the map row A, whose top is at the height C (+32), takes a free place
post_at: ld e,a
        ld d,0
        ld hl,posts
        add hl,de
        ld a,(hl)
        inc a
        ret z
        dec a
        ld e,a
        ld ix,objs+16
        ld a,(ix+0)
        inc a
        jr z,.ok
        ld ix,objs+32
        ld a,(ix+0)
        inc a
        ret nz
.ok:    ld a,e
        and 15
        ld (ix+0),a
        ld a,e
        and $F0
        add a,2
        ld (ix+1),a
        ld a,c
        sub 6
        ld (ix+2),a
        ld (ix+3),4
        ld (ix+5),0
        ld (ix+9),4
        ld (ix+10),20
        ld (ix+11),2
        ld (ix+12),6
        ld (ix+13),0
        ret
post_scan:                              ; a whole map row has just come into view
        IF BOSSID == 0
        ld a,(cam)
        and 15
        ret nz
        ld hl,(cam)
        call hl16
        ld c,32
        jr post_at
        ELSE
        ret
        ENDIF

; the guard IX: crouches, rises, shoots, stays exposed, crouches
post:   ld a,(ix+2)
        cp 32+WH-4
        jr c,.on
        ld (ix+0),255
        ret
.on:    dec (ix+10)
        ret nz
        ld a,(ix+13)
        inc a
        ld (ix+13),a
        dec a
        jr z,.rise
        dec a
        jr z,.shoot
        ld (ix+13),0
        ld a,(ix+2)
        add a,6
        ld (ix+2),a
        ld (ix+12),6
        call rnd
        and 15
        add a,22
        ld (ix+10),a
        ret
.rise:  ld a,(ix+2)
        sub 6
        ld (ix+2),a
        ld (ix+12),12
        ld (ix+10),8
        call source
        call aim
        ld a,(a_idx)
        inc a
        rrca
        and 7
        ld (ix+3),a
        ret
.shoot: ld (ix+10),14
        ld a,(ix+0)
        dec a
        jp z,a_infantry.spear
        dec a
        jp z,a_archer
        jp a_mage

; --- what the tile under the feet does ----------------------------------------------------
; A tile, HL its place in the map, IX the wizard
special: cp SPIKES
        jr nz,.n1
        ld a,7
        jp hurt
.n1:    push af
        push hl
        ld a,h                          ; the floor that stays: slabs in the temple
        cp high map
        ld a,0
        jr nz,$+4
        ld a,7
        call set_tile
        pop hl
        pop af
        cp PLATE
        jr z,.plate
        cp SNARE
        jr z,.snare
        cp HORN
        jr z,.horn
        cp APPLE
        jr z,.apple
        sub POWER1
        ld e,a
        ld d,0
        ld hl,pcount
        add hl,de
        ld a,(hl)
        cp 9
        jr nc,.pts
        inc (hl)
.pts:   ld a,$20
        jp points
.snare: ld a,20
        ld (snared),a
        ld a,3
        jp hurt
.horn:  ld a,8
        jr .heal
.apple: ld a,16
.heal:  ld hl,life
        add a,(hl)
        cp LIFE
        jr c,$+4
        ld a,LIFE
        ld (hl),a
        jr .pts
.plate: ld a,T_ARROW                    ; two darts, one from each side
        ld (s_type),a
        ld a,(ix+1)
        sub 72
        jr nc,$+4
        ld a,20
        ld b,a
        ld a,(ix+2)
        add a,4
        ld c,a
        push bc
        call aimed_bc
        pop bc
        ld a,(ix+1)
        add a,72
        jr c,.far
        cp 224
        jr c,.nf
.far:   ld a,224
.nf:    ld b,a
        jp aimed_bc

; tile A at HL in the map, on the ring and in the colours
set_tile: ld (hl),a
        ld c,a
        ld a,l
        and 15
        add a,a
        ld (.col),a
        ld de,map
        or a
        sbc hl,de
        ld a,l
        and $F0
        ld l,a                          ; HL = height in the level
        push hl
        ld l,c
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,tiles
        add hl,de
        ex (sp),hl                      ; stack: graphic
        push hl
        ld a,(cam)                      ; cell row in the window
        add a,4
        rrca
        rrca
        rrca
        and 31
        ld e,a
        srl h
        rr l
        srl h
        rr l
        srl h
        rr l
        ld a,(cam+1)
        ld d,a
        ld a,(cam)
        add a,4
        jr nc,$+3
        inc d
        ld a,d
        and 3
        rrca
        rrca
        rrca
        or e
        ld e,a
        ld a,l
        sub e
        and 127
        ld e,a
        ld a,c
        ld d,high tilecol
        push af
        call .cell
        pop af
        inc e
        call .cell
        ld a,255
        ld (akey5),a
        ld (akey7),a
        pop hl
        ld de,(cam)
        or a
        sbc hl,de
        ld a,h
        and 3
        ld h,a
        cp 3
        ld c,l                          ; C = y of the first line in the window
        jr z,.sg                        ; over the top
        or a
        jr nz,.out
        ld a,c
        cp WH
        jr nc,.out
.sg:    pop de                          ; graphic
        ld a,255
        ld (trect),a
        ld b,16
.ln:    ld a,c
        cp WH
        jr nc,.nx
        ld hl,trect                     ; the rectangle: first y, rows
        bit 7,(hl)
        jr z,.has
        ld (hl),a
        inc hl
        ld (hl),0
        jr .cnt
.has:   inc hl
.cnt:   inc (hl)
        ld hl,top
        add a,(hl)
        jr c,.w
        cp WH
        jr c,.nw
.w:     sub WH
.nw:    call crow_addr
        ld a,l
.col equ $+1
        or 0
        ld l,a
        ld a,h
        add a,high ring
        ld h,a
        ld a,(de)
        ld (hl),a
        inc hl
        inc de
        ld a,(de)
        ld (hl),a
        dec de
.nx:    inc de
        inc de
        inc c
        djnz .ln
        ld a,(.col)
        ld (trect+2),a
        ret
.out:   pop de
        ret
.cell:  ld b,a                          ; colours of tile A in the window cell row E
        ld a,e
        cp WROWS
        ret nc
        push de
        ld hl,ctop
        add a,(hl)
        cp WROWS
        jr c,$+4
        sub WROWS
        call crow_addr
        ld a,(.col)
        or l
        ld l,a
        ld de,cdim
        add hl,de
        ex de,hl
        ld h,high tilecol
        ld l,b
        ld a,(hl)
        ld (de),a
        inc de
        ld (de),a
        dec de
        set 5,l
        ld a,(hl)
        ld hl,clit-cdim
        add hl,de
        ld (hl),a
        inc hl
        ld (hl),a
        pop de
        ret
trect:  db 255,0,0,2

; --- the powers: 1 ring of fire, 2 sudden death, 3 dragon, 4 frost, 5 poison, 6 double --------
powers: ld hl,flash
        ld a,(hl)
        or a
        jr z,.keys
        dec (hl)
        ld a,(hl)
        ld hl,clit
        ld e,7
        cp 3
        jr nc,.lit
        ld hl,cdim
        ld e,0
.lit:   ld (csrc),hl
        ld (always),a                   ; 0 at the end: colours only when they change
        ld a,e
        out ($FE),a
.keys:  ld bc,$F7FE
        in a,(c)
        cpl
        and 31
        ld e,a
        ld b,$EF
        in a,(c)
        cpl
        and 16
        add a,a
        or e
        ld hl,pkey
        ld e,(hl)
        ld (hl),a
        ld d,a
        ld a,e
        cpl
        and d
        jr z,.nk
        ld b,0
.fb:    inc b
        rra
        jr nc,.fb
        ld a,b
        ld (cast),a
.nk:    ld a,(cast)
        or a
        jp z,.run
        ld e,a
        xor a
        ld (cast),a
        ld d,a
        ld hl,pcount-1
        add hl,de
        ld a,(hl)
        or a
        jp z,.run
        dec (hl)
        ld a,2
        ld (hudd),a
        ld hl,.run
        push hl
        dec e
        jr z,.fire
        dec e
        jr z,.death
        dec e
        jr z,.dragon
        dec e
        jr z,.frost
        dec e
        jr z,.cloud
        ld a,110                        ; his double, mirrored on the line beside him
        ld (twint),a
        ld a,(objs+1)
        add a,12
        ld (axis),a
        ret
.frost: ld a,80
        ld (frozen),a
        ret
.death: ld a,5
        ld (flash),a
        ld a,24
        ld (bdam),a
        ld hl,slay
        jp foes
.dragon: ld a,1
        ld (bdam),a
        ld a,(objs+1)
        sub 18
        jr nc,$+3
        xor a
        cp 200
        jr c,$+4
        ld a,200
        ld (drake+1),a
        ld a,32+WH-2
        ld (drake+2),a
        ret
.fire:  ld a,5
        ld (flash),a
        ld hl,shots                     ; it burns every shot in the air
        ld de,16
        ld b,NSHOT
.fs:    ld (hl),255
        add hl,de
        djnz .fs
        ld b,8
.fl:    push bc
        ld a,b
        add a,a
        call heading
        ld a,(objs+1)
        add a,2
        ld b,a
        ld a,(objs+2)
        add a,4
        ld c,a
        ld a,T_FLAME
        ld (s_type),a
        call launch
        ld (iy+12),K_BOLT
        ld (iy+4),30
        pop bc
        djnz .fl
        ret
.cloud: ld a,64
        ld (cloudt),a
        ld a,(objs+3)                   ; two tiles ahead of him
        ld e,a
        ld d,0
        ld hl,dxt
        add hl,de
        ld a,(hl)
        add a,a
        add a,a
        add a,a
        add a,a
        ld b,a
        ld hl,dyt
        add hl,de
        ld a,(hl)
        add a,a
        add a,a
        add a,a
        add a,a
        ld c,a
        ld a,(objs+1)
        add a,6
        add a,b
        cp 226
        jr c,$+4
        ld a,226
        cp 30
        jr nc,$+4
        ld a,30
        ld (cloudx),a
        ld a,(objs+2)
        add a,8
        add a,c
        cp 32+WH-28
        jr c,$+4
        ld a,32+WH-28
        cp 62
        jr nc,$+4
        ld a,62
        ld (cloudy),a
        ld hl,.puffs
        ld b,3
.cp:    push bc
        ld a,(cloudx)
        add a,(hl)
        ld b,a
        inc hl
        ld a,(cloudy)
        add a,(hl)
        ld c,a
        inc hl
        push hl
        ld a,T_CLOUD
        call still
        pop hl
        pop bc
        ld (iy+5),b
        djnz .cp
        ret
.puffs: db -20,-18, 8,-12, -10,4

.run:   ld hl,frozen
        ld a,(hl)
        or a
        jr z,$+3
        dec (hl)
        ld hl,cloudt
        ld a,(hl)
        or a
        jr z,.nc
        dec (hl)
        ld a,(scr)
        ld hl,cloudy
        add a,(hl)
        ld (hl),a
        cp 32+WH
        jr c,.ci
        xor a
        ld (cloudt),a
        jr .nc
.ci:    sub 28
        ld (zone+2),a
        ld a,(cloudx)
        sub 28
        ld (zone+1),a
        ld ix,zone
        ld a,$44
        ld bc,$0707
        call paint
        ld a,(cloudt)
        and 7
        ld hl,poison
        call z,foes
.nc:    ld ix,drake
        ld a,(ix+2)
        or a
        jr z,.nd
        sub 4
        cp 5
        jr nc,$+3
        xor a
        ld (ix+2),a
        jr z,.nd
        inc (ix+5)
        ld a,(ix+1)
        push af
        ld (ix+1),0                     ; fire from side to side of the window
        ld a,(tick)
        and 1
        add a,a
        add a,a
        add a,$42
        ld bc,$0520
        call paint
        pop af
        ld (ix+1),a
        ld hl,burn
        call foes
.nd:    ld hl,(objs+1)
        ld (tgx),hl
        ld a,(twint)
        or a
        ret z
        dec a
        ld (twint),a
        ld ix,twin
        ld a,(objs+1)
        ld e,a
        ld a,(axis)
        sub e
        ld e,a
        ld a,(axis)
        add a,e                         ; 2 * axis - x
        ld d,a
        rra                             ; (carry: beyond 255)
        cp 119
        ld a,d
        jr c,$+4
        ld a,238
        bit 7,e
        jr z,.tx                        ; the wizard is past the line
        ld a,(axis)
        add a,e
        jr c,.tx
        ld a,2
.tx:    ld (ix+1),a
        ld a,(objs+2)
        ld (ix+2),a
        ld a,(objs+3)
        neg
        and 7
        ld (ix+3),a
        ld a,(objs+5)
        ld (ix+5),a
        ld a,$47
        ld bc,$0302
        call paint
        ld a,(tick)                     ; half of the time the enemy goes for him
        and 16
        ret z
        ld hl,(twin+1)
        ld (tgx),hl
        ret

; HL on every enemy in the window, IY
foes:   ld (.c+1),hl
        ld a,(nspr)
        or a
        ret z
        ld b,a
        ld iy,objs+16
.l:     ld a,(iy+0)
        inc a
        jr z,.n
        ld a,(iy+2)
        cp 24
        jr c,.n
        cp 32+WH
        jr nc,.n
        push bc
        push iy
.c:     call 0
        pop iy
        pop bc
.n:     ld de,16
        add iy,de
        djnz .l
        ret
burn:   ld a,(drake+2)                  ; the row the dragon is over
        sub (iy+2)
        add a,24
        cp 48
        ret nc
slay:   ld a,(iy+0)
        cp T_BOSS
        jr z,.boss
        push iy
        ld b,(iy+1)
        ld c,(iy+2)
        ld a,T_PUFF
        call still
        pop iy
        jp kill
.boss:  ld a,(bdam)
        jp bossdmg
poison: ld a,(iy+0)
        cp T_BOSS
        jr nz,.t
        ld a,(cloudx)
        sub (iy+1)
        cp BOSSW*8
        ret nc
        ld a,(cloudy)
        sub (iy+2)
        add a,16
        cp 80
        ret nc
        ld a,3
        jp bossdmg
.t:     ld a,(cloudx)
        sub (iy+1)
        add a,28
        cp 68
        ret nc
        ld a,(cloudy)
        sub (iy+2)
        add a,28
        cp 72
        ret nc
        dec (iy+11)
        ret nz
        jr slay
pkey:   db 0
bdam:   db 0
axis:   db 0
cloudx: db 0
cloudy: db 0
zone:   db 0,0,0

; one attack of the enemy IX, by type
attack: ld a,(ix+0)
        dec a
        jr z,a_infantry
        dec a
        jr z,a_archer
        dec a
        jr z,a_mage
        dec a
        jr z,a_horse
        ; the catapult: a boulder over the troops to where the wizard is now
        call source
lob:    push bc
        ld a,(tgx)
        add a,2
        ld (ltx),a
        sub b
        call .v
        ld (a_vx),hl
        ld a,(tgy)
        add a,6
        ld (lty),a
        sub c
        call .v
        ld (a_vy),hl
        ld a,T_BOULDER
        ld (s_type),a
        call launch
        pop bc
        ret c
        ld (iy+13),c
        ld a,(ltx)
        ld b,a
        ld a,(lty)
        ld c,a
        ld a,T_MARKER
        jp still
.v:     ld l,a                          ; signed distance * 8: there in 32 steps
        sbc a,a
        ld h,a
        add hl,hl
        add hl,hl
        add hl,hl
        ret
a_infantry:                             ; now and then: a rush or its spear
        call rnd
        and 1
        jr nz,.spear
        ld (ix+9),2
        ld (ix+10),9
        ret
.spear: ld a,T_SPEAR
        jr aimed
a_archer: ld a,T_ARROW
        jr aimed
a_horse: ld (ix+9),2                    ; gallops at him and throws an axe
        ld (ix+10),14
        ld a,T_AXE
        jr aimed
a_mage: call source                     ; an orb that turns after him
        call aim
        ld a,T_ORB
        ld (s_type),a
        ld a,(a_idx)
        call heading
        jp launch
; shot A from IX straight at the wizard
aimed:  ld (s_type),a
        call source
aimed_bc: call aim
        jp launch
source: ld a,(ix+0)                     ; BC = where the shot of IX is born
        cp T_BOSS
        jr z,.b
        ld a,(ix+1)
        add a,2
        ld b,a
        ld a,(ix+2)
        add a,4
        ld c,a
        ret
.b:     ld a,(ix+1)
        add a,BOSSW*4-8
        ld b,a
        ld a,(ix+2)
        add a,28
        ld c,a
        ret

; velocity of length 1 from BC to the wizard, and its heading in 16ths
aim:    ld l,0
        ld a,(tgx)
        add a,2
        sub b
        jr nc,.xp
        neg
        set 0,l
.xp:    ld d,a
        ld a,(tgy)
        add a,4
        sub c
        jr nc,.yp
        neg
        set 1,l
.yp:    ld e,a
        ld a,d
        cp e
        jr nc,.maj
        ld d,e
        ld e,a
        set 2,l                         ; mostly vertical
.maj:   push bc
        ld h,0                          ; H = E * 256 / D
        ld a,d
        or a
        jr z,.done
        cp e
        jr nz,.div
        ld h,255
        jr .done
.div:   ld a,e
        ld b,8
.d:     add a,a
        jr c,.s
        cp d
        jr c,.z
.s:     sub d
        scf
        jr .k
.z:     or a
.k:     rl h
        djnz .d
.done:  ld a,h                          ; 0, 1 or 2 sixteenths off the axis
        ld c,0
        cp 51
        jr c,.o
        inc c
        cp 171
        jr c,.o
        inc c
.o:     ld e,h
        ld d,0
        bit 2,l
        jr nz,.vert
        ld a,4
        sub c
        ld c,a
        ld (a_vy),de
        ld de,256
        ld (a_vx),de
        jr .sg
.vert:  ld (a_vx),de
        ld de,256
        ld (a_vy),de
.sg:    ld a,c                          ; C = sixteenths off the vertical
        bit 1,l
        jr nz,.up
        ld a,8
        sub c
.up:    bit 0,l
        jr z,.ri
        neg
.ri:    and 15
        ld (a_idx),a
        bit 0,l
        ld de,(a_vx)
        call nz,negde
        ld (a_vx),de
        bit 1,l
        ld de,(a_vy)
        call nz,negde
        ld (a_vy),de
        pop bc
        ret
negde:  xor a
        sub e
        ld e,a
        sbc a,a
        sub d
        ld d,a
        ret
; velocity of length 1 on the heading A
heading: and 15
        ld (a_idx),a
        add a,a
        add a,a
        ld e,a
        ld d,0
        ld hl,vec16
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld (a_vx),de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld (a_vy),de
        ret

; an effect A that stays at BC
still:  ld (s_type),a
        ld hl,0
        ld (a_vx),hl
        ld (a_vy),hl
; shot S_TYPE from BC with A_VX, A_VY; IY = the shot, carry if there is no room
launch: ld iy,shots
        ld de,16
        ld h,NSHOT
.f:     ld a,(iy+0)
        inc a
        jr z,.ok
        add iy,de
        dec h
        jr nz,.f
        scf
        ret
.ok:    ld a,(s_type)
        ld (iy+0),a
        ld (iy+1),b
        ld (iy+2),c
        ld l,a
        ld h,0
        ld d,h
        ld e,a
        add hl,hl
        add hl,hl
        add hl,de
        ld de,shotdef-T_BOLT*5
        add hl,de
        ld a,(hl)
        ld (iy+12),a
        inc hl
        ld c,(hl)                       ; speed
        inc hl
        ld a,(hl)
        ld (iy+4),a
        inc hl
        ld a,(hl)
        ld (iy+14),a
        inc hl
        ld a,(hl)
        ld (iy+15),a
        ld (iy+5),0
        ld (iy+6),0
        ld (iy+7),0
        ld de,(a_vx)
        call .mul
        ld (iy+8),l
        ld (iy+9),h
        ld de,(a_vy)
        call .mul
        ld (iy+10),l
        ld (iy+11),h
        ld a,(a_idx)
        ld (iy+13),a
        inc a
        rrca
        and 7
        ld (iy+3),a
        or a
        ret
.mul:   ld hl,0
        ld b,c
.m:     add hl,de
        djnz .m
        ret
;       kind, speed, life, spins, colour
shotdef: db K_BOLT,6,20,0,$46             ; short range, as in Commando
        db 0,0,0,0,0
        db K_STRAIGHT,5,60,0,$47        ; arrow
        db K_STRAIGHT,4,60,0,$47        ; spear
        db K_STRAIGHT,3,70,1,$45        ; axe
        db K_HOMING,2,80,0,$43          ; orb
        db K_LOB,1,32,0,$46             ; boulder
        db K_STRAIGHT,3,70,0,$42        ; flame
        db K_STRAIGHT,3,70,0,$44        ; venom
        db K_STRAIGHT,3,70,0,$46        ; star
        db K_RETURN,4,60,1,$47          ; hammer
        db K_FX,1,8,0,$46               ; burst
        db K_FX,1,32,0,$42              ; where the boulder will fall
        db K_FX,1,64,0,$44              ; poison

        IF BOSSID
; --- the boss: scripts of patterns, pairs pattern and shot --------------------------------
P_FAN3  equ 1
P_FAN5  equ 2
P_RING  equ 3
P_SPIRAL equ 4
P_RAIN  equ 5
P_BURST equ 6
P_PAIR  equ 7
P_CHARGE equ 8
P_LOB   equ 9
P_WALL  equ 10
P_THROW equ 11
script:
        IF BOSSID == 1                  ; Garmr
        db P_FAN3,T_FLAME, P_CHARGE,0
        ENDIF
        IF BOSSID == 2                  ; Starkadr
        db P_RING,T_AXE, P_BURST,T_SPEAR
        ENDIF
        IF BOSSID == 3                  ; Julebukk
        db P_CHARGE,0, P_PAIR,T_ORB
        ENDIF
        IF BOSSID == 4                  ; Gullveig
        db P_RAIN,T_FLAME, P_SPIRAL,T_FLAME
        ENDIF
        IF BOSSID == 5                  ; Jormungandr
        db P_FAN5,T_VENOM, P_WALL,T_VENOM
        ENDIF
        IF BOSSID == 6                  ; Volundr
        db P_THROW,T_HAMMER, P_LOB,T_BOULDER
        ENDIF
        IF BOSSID == 7                  ; Baldr
        db P_RING,T_STAR, P_SPIRAL,T_STAR
        ENDIF
        IF BOSSID == 8                  ; the emperor
        db P_BURST,T_SPEAR, P_PAIR,T_ORB, P_CHARGE,0
        ENDIF
        db 0
bptr:   dw script
bpat:   db 0
btype:  db 0
bcnt:   db 0
bang:   db 0
boss:   ld a,(frozen)
        or a
        ret nz
        ld a,(objs+1)                   ; touching it hurts
        sub (ix+1)
        add a,4
        cp BOSSW*8-12
        jr nc,.nt
        ld a,(objs+2)
        sub (ix+2)
        add a,8
        cp 48
        ld a,6
        call c,hurt
.nt:    ld a,(ix+9)
        or a
        jr z,.calm
        dec a
        jr z,.prep
        dec a
        jr z,.rush
        ld (ix+3),0                     ; back to the top
        inc (ix+5)
        call step
        ld a,(ix+2)
        cp 44
        ret nc
        ld (ix+9),0
        ret
.prep:  dec (ix+10)
        ret nz
        ld (ix+9),2
        ld (ix+10),20
        ret
.rush:  inc (ix+5)
        call step
        call nc,step
        jr c,.end
        ld a,(ix+2)
        cp 32+WH-50
        jr nc,.end
        cp 34
        jr c,.end
        dec (ix+10)
        ret nz
.end:   ld (ix+9),3
        ret
.calm:  ld a,(tick)
        rra
        jr nc,.nm
        inc (ix+5)
        ld c,(ix+2)
        push bc
        call step
        pop bc
        jr c,.turn
        ld a,(ix+2)
        cp 34
        jr c,.turn
        cp 32+44
        jr nc,.turn
        dec (ix+4)
        jr nz,.nm
        ld (ix+4),14
        ld a,(ix+3)
        inc a
        jr .sd
.turn:  ld (ix+2),c
        ld a,(ix+3)
        add a,4
.sd:    and 7
        ld (ix+3),a
.nm:    ld a,(bcnt)                     ; a pattern of several shots goes on
        or a
        jr z,.idle
        ld a,(tick)
        and 3
        ret nz
        ld hl,bcnt
        dec (hl)
        ld a,(bpat)
        cp P_BURST
        jr z,.burst
        cp P_RAIN
        jr z,.rain
        ld hl,bang                      ; spiral
        ld a,(hl)
        add a,3
        ld (hl),a
        jp .one
.burst: ld a,(btype)
        jp aimed
.rain:  call rnd
        and $7E
        ld b,a
        call rnd
        and $7E
        add a,b
        cp 236
        jr c,$+3
        rrca
        ld b,a
        ld c,34
        ld a,8
        call heading
        jp launch
.idle:  dec (ix+8)
        ret nz
        call rnd
        and 15
        add a,30
        ld (ix+8),a
        ld hl,(bptr)
        ld a,(hl)
        or a
        jr nz,.go
        ld hl,script
        ld a,(hl)
.go:    ld (bpat),a
        inc hl
        ld c,(hl)
        inc hl
        ld (bptr),hl
        ld b,a
        ld a,c
        ld (btype),a
        ld (s_type),a
        ld a,b
        cp P_CHARGE
        jr z,.charge
        cp P_RING
        jp z,.ring
        cp P_THROW
        ld a,(btype)
        jp z,aimed
        ld a,b
        cp P_LOB
        jr z,.lob
        cp P_WALL
        jp z,.wall
        cp P_FAN5
        ld e,5
        jr z,.fan
        cp P_FAN3
        ld e,3
        jr z,.fan
        cp P_PAIR
        jr z,.pair
        cp P_BURST
        ld a,3
        jr z,$+4
        ld a,9
        ld (bcnt),a
        ret
.charge: ld (ix+9),1
        ld (ix+10),10
        call source
        call aim
        ld a,(a_idx)
        inc a
        rrca
        and 7
        ld (ix+3),a
        ret
.lob:   call source
        jp lob
.pair:  ld e,2                          ; to both sides of him
        call source
        call aim
        ld a,(a_idx)
        sub 3
        ld (bang),a
        call .one
        ld a,(bang)
        add a,6
        ld (bang),a
        jr .one
.fan:   push de
        call source
        call aim
        pop de
        ld a,e
        srl a
        ld c,a
        ld a,(a_idx)
        sub c
        ld (bang),a
        ld b,e
        ld c,1
        jr .many
.ring:  ld a,(bang)                     ; every other time between the last ones
        xor 1
        ld (bang),a
        ld b,8
        ld c,2
.many:  push bc
        call .one
        pop bc
        ld a,(bang)
        add a,c
        ld (bang),a
        djnz .many
        ret
.one:   ld a,(btype)
        ld (s_type),a
        ld a,(bang)
        call heading
        call source
        jp launch
.wall:  call rnd                        ; a row that comes down with one gap
        and 7
        ld e,a
        ld b,8
.wl:    push bc
        push de
        ld a,b
        dec a
        cp e
        jr z,.gap
        rrca
        rrca
        rrca
        add a,12
        ld b,a
        ld c,(ix+2)
        ld a,8
        push bc
        call heading
        pop bc
        call launch
.gap:   pop de
        pop bc
        djnz .wl
        ret
        ENDIF

; --- HUD: bars and score, on the hidden screen ---------------------------------------------
hud:    ld hl,hudd
        ld a,(hl)
        or a
        ret z
        dec (hl)
        ld de,WROWS*256+256+21          ; how many of each power
        call scradr
        inc h
        inc h
        ld de,pcount
        ld b,6
.pc:    push bc
        push de
        ld a,(de)
        rlca
        rlca
        rlca
        rlca
        or 15
        ld b,a
        call digits
        pop de
        pop bc
        inc de
        inc l
        djnz .pc
        ld a,(life)
        ld c,a
        ld b,5
        ld de,WROWS*256+256+2
        call bar
        IF BOSSID
        ld a,(bosshp)
        ld c,a
        ld b,BARN
        ld de,WROWS*256+BARX
        call bar
        ENDIF
        ld hl,score                     ; digits two a cell from the half cell 1
        ld de,WROWS*256+3
        call scradr
        inc h
        inc h
        ld a,(score)
        ld c,a
        rrca
        rrca
        rrca
        rrca
        and 15
        or $F0
        ld b,a
        call digits
        ld a,(score+1)
        ld b,c
        ld c,a
        rrca
        rrca
        rrca
        rrca
        ld d,a
        ld a,b
        ld b,d
        rlca
        rlca
        rlca
        rlca
        and $F0
        ld d,a
        ld a,b
        and 15
        or d
        ld b,a
        call digits
        ld a,(score+2)
        ld b,c
        ld c,a
        rrca
        rrca
        rrca
        rrca
        and 15
        ld d,a
        ld a,b
        rlca
        rlca
        rlca
        rlca
        and $F0
        or d
        ld b,a
        call digits
        ld a,c
        rlca
        rlca
        rlca
        rlca
        or 15
        ld b,a
digits: push hl                         ; digits of B at HL, F is a blank
        push bc
        ld a,b
        rrca
        rrca
        rrca
        rrca
        call .adr
        push de
        ld a,b
        call .adr
        pop ix
        ld b,5
.r:     ld a,(ix+0)
        rlca
        rlca
        rlca
        rlca
        ld c,a
        ld a,(de)
        or c
        ld (hl),a
        inc h
        inc ix
        inc de
        djnz .r
        pop bc
        pop hl
        inc l
        ret
.adr:   and 15
        ld de,blank
        cp 15
        ret z
        ld e,a
        add a,a
        add a,a
        add a,e
        ld e,a
        ld d,0
        push hl
        ld hl,dfont
        add hl,de
        ex de,hl
        pop hl
        ret
blank:  ds 5
; bar at row D, column E: B cells, C pixels full
bar:    call scradr
        inc h
        inc h
        inc h
        ld d,$80                        ; left edge
.c:     ld a,c
        cp 8
        jr c,.part
        sub 8
        ld c,a
        ld a,255
        jr .put
.part:  push bc
        ld b,a
        xor a
        inc b
.sh:    dec b
        jr z,.sd
        scf
        rra
        jr .sh
.sd:    pop bc
        ld c,0
.put:   or d
        ld d,0
        dec b
        jr nz,.in
        and $FC
        or 4                            ; right edge
.in:    inc b
        ld (hl),a
        inc h
        ld (hl),a
        inc h
        ld (hl),a
        dec h
        dec h
        inc l
        djnz .c
        ret
scradr: ld a,d                          ; HL = hidden screen, cell row D, column E
        rrca
        rrca
        rrca
        and $E0
        or e
        ld l,a
        call back
        ld h,a
        ld a,d
        and $18
        or h
        ld h,a
        ret
        include "objs.inc"
        include "music.asm"
        include "songs.inc"
ltx:    db 0
lty:    db 0
        DISPLAY "free under $8000: ",/D,$7FF0-$
        ASSERT $ <= $7FF0

        org $8000
main:   ld a,(hold)                     ; tests stop here, with no sprites on the ring
        or a
        jr nz,main
        ld hl,tick
        inc (hl)
        ld hl,anew
        ld (anewp),hl
        call wizard
        ld a,(scr)
        or a
        jr z,.ns
        call scroll_step
        call post_scan
.ns:    call powers
        call objects
        call move_shots
        call draw_all
        ld a,7
        call page
        call show_window
        call copy_attrs
        call hud
        call restore_all
        ld a,(sync)
        or a
        jr z,.flip
.w:     ld a,(frames)                   ; one update every RATE frames; a late one does not
        ld hl,last                      ; wait, and the next ones make up for it
        sub (hl)
        ld hl,rate
        cp (hl)
        jr nc,.due
        halt
        jr .w
.due:   ld c,a
        ld a,(last)
        add a,(hl)
        ld (last),a
        ld a,c
        sub (hl)
        cp 3
        jr c,.flip
        ld a,(frames)                   ; too late to make up for
        ld (last),a
.flip:  ld a,(port)
        xor 8
        ld (port),a
        ld a,7
        call page
        ld hl,(updates)
        inc hl
        ld (updates),hl
        jp main

sync:   db 1
hold:   db 0
rate:   db 3
last:   db 0
port:   db $10
frames: dw 0
updates: dw 0
always: db 0
force:  db 0
demo:   db 1
tick:   db 0
cast:   db 0                            ; power to invoke, 1 to 6
pcount: db 1,1,1,1,1,1
flash:  db 0
frozen: db 0
snared: db 0
cloudt: db 0
twint:  db 0
csrc:   dw cdim
tgx:    db 0
tgy:    db 0
twin:   ds 16
drake:  db T_DRAGON,0,0,0,0,0,0,0
scr:    db 0
nspr:   db NSPR
cam:    dw CAM0+WH+8
top:    db 0
ctop:   db 0
akey5:  ds 3,255
akey7:  ds 3,255
seed:   dw $1D2B
life:   db LIFE
bosshp: db BARN*8-3
inv:    db 0
reloadt: db 0
hudd:   db 2
score:  db 0,0,0
s_type: db 0
a_vx:   dw 0
a_vy:   dw 0
a_idx:  db 0

page:   push hl                         ; bank A at $C000, the display unchanged
        ld hl,port
        or (hl)
        ld bc,$7FFD
        out (c),a
        pop hl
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

; --- the wizard ------------------------------------------------------------------------
dxt:    db 0,2,2,2,0,-2,-2,-2
dyt:    db -2,-2,0,2,2,2,0,-2
keydir: db 255,0,4,255,6,7,5,6,2,1,3,2,255,0,4,255
toward: db 7,6,5, 0,4,4, 1,2,3

wizard: xor a
        ld (scr),a
        ld hl,inv
        ld a,(hl)
        or a
        jr z,$+3
        dec (hl)
        ld ix,objs
        ld hl,reloadt
        ld a,(hl)
        or a
        jr z,.can
        dec (hl)
        jr .move
.can:   ld a,(demo)
        or a
        jr nz,.fire
        ld a,$7F                        ; space
        in a,($FE)
        rra
        jr c,.move
.fire:  ld (hl),9
        ld a,(ix+3)
        add a,a
        call heading
        ld b,(ix+1)
        inc b
        inc b
        ld a,(ix+2)
        add a,4
        ld c,a
        ld a,T_BOLT
        ld (s_type),a
        call launch
        ld a,(twint)
        or a
        jr z,.move
        ld hl,(twin+1)
        ld b,l
        inc b
        inc b
        ld a,h
        add a,4
        ld c,a
        ld a,(twin+3)
        add a,a
        push bc
        call heading
        pop bc
        call launch
.move:  ld e,0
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
        ld d,a
        ld hl,keydir
        add hl,de
        ld a,(hl)
        cp 255
        jp z,.idle
        jr .dir
.nokey: ld a,(demo)
        or a
        jp z,.idle
        ld a,(tick)                     ; attract: the eight directions in turn
        rrca
        rrca
        rrca
        rrca
        and 7
.dir:   ld (ix+3),a
        ld hl,snared
        ld a,(hl)
        or a
        jr z,.free
        dec (hl)
        jp .idle
.free:  inc (ix+5)
        ld a,(ix+1)                     ; inside something solid he can always leave
        add a,6
        ld b,a
        ld a,(ix+2)
        add a,13
        ld c,a
        call tile_at
        and SOLID
        ld (.in),a
        ld e,(ix+3)
        ld d,0
        ld hl,dxt
        add hl,de
        ld a,(hl)
        or a
        jr z,.nx
        ld b,2                          ; feet: x+2 to x+9, y+10 to y+15
        jp m,$+5
        ld b,9
        add a,(ix+1)
        cp (ix+7)
        jr nc,.nx
        ld (.x),a
        add a,b
        ld b,a
        ld a,(ix+2)
        add a,10
        ld c,a
        push bc
        call .stop
        pop bc
        jr nz,.nx
        ld a,c
        add a,5
        ld c,a
        call .stop
        jr nz,.nx
.x equ $+3
        ld (ix+1),0
.nx:    ld e,(ix+3)
        ld d,0
        ld hl,dyt
        add hl,de
        ld a,(hl)
        or a
        jr z,.under
        ld (.dy),a
        ld c,10
        jp m,$+5
        ld c,15
        add a,(ix+2)
        add a,c
        ld c,a
        ld a,(ix+1)
        add a,2
        ld b,a
        push bc
        call .stop
        pop bc
        jr nz,.under
        ld a,b
        add a,7
        ld b,a
        call .stop
        jr nz,.under
.dy equ $+1
        ld a,0
        IF BOSSID == 0                  ; (the arena of a boss does not scroll)
        or a
        jp p,.dn
        ld a,(ix+2)
        cp 32+WH*9/16
        jr nc,.dn
        ld a,2                          ; the level moves instead of the wizard
        ld (scr),a
        jr .under
        ENDIF
.dn:    ld a,(.dy)
        add a,(ix+2)
        cp 34
        jr c,.under
        cp 32+WH-15
        jr nc,.under
        ld (ix+2),a
.under: ld a,(ix+1)
        add a,6
        ld b,a
        ld a,(ix+2)
        add a,13
        ld c,a
        call tile_at
        and SPECIAL
        jr z,.idle
        ld a,(hl)
        call special
.idle:  ld a,(force)
        or a
        ret z
        ld a,2
        ld (scr),a
        ret
.stop:  call tile_at                    ; Z if he can step on the point BC
.in equ $+1
        ld b,0
        dec b
        ret z
        and SOLID
        ret
; A = properties of the tile at the point BC (y+32), HL its place in the map
tile_at: ld hl,(cam)
        ld e,c
        ld d,0
        add hl,de
        ld de,-32
        add hl,de
        ld a,l
        and $F0
        ld l,a
        ld a,h
        and 3
        ld h,a
        ld a,b
        rrca
        rrca
        rrca
        rrca
        and 15
        or l
        ld l,a
        ld de,map
        add hl,de
        push hl
        ld a,(hl)
        add a,64
        ld l,a
        ld h,high tilecol
        ld a,(hl)
        pop hl
        ret
; the wizard loses A of his life, unless he was hit a moment ago
hurt:   ld l,a
        ld a,(inv)
        or a
        ret nz
        ld a,(life)
        sub l
        jr z,.new
        jr nc,.ok
.new:   ld a,LIFE                       ; (test: he starts again)
.ok:    ld (life),a
        ld a,20
        ld (inv),a
        ld a,2
        ld (hudd),a
        ret

; --- the enemies -------------------------------------------------------------------------
objects:
        ld a,(nspr)
        or a
        ret z
        ld b,a
        ld ix,objs+16
.o:     push bc
        call object
        pop bc
        ld de,16
        add ix,de
        djnz .o
        ret
object: ld a,(ix+0)
        inc a
        ret z
        ld a,(scr)
        add a,(ix+2)
        ld (ix+2),a
        IF BOSSID
        ld a,(ix+0)
        cp T_BOSS
        jp z,boss
        ENDIF
        ld a,(frozen)
        or a
        jr nz,.ice
        ld a,(ix+9)
        cp 4
        jp z,post
        ld a,(tick)
        and (ix+6)
        ret nz
        jr .act
.ice:   ld a,$45
        ld bc,$0202
        call paint
        ld a,(ix+2)
        cp 32+WH
        ret c
        ld a,(ix+9)
        cp 4
        jp z,post
        jp respawn
.act:
        ld a,(objs+1)                   ; contact
        sub (ix+1)
        add a,8
        cp 17
        jr nc,.nt
        ld a,(objs+2)
        sub (ix+2)
        add a,10
        cp 21
        ld a,4
        call c,hurt
.nt:    ld a,(ix+9)
        or a
        jr z,.walk
        dec a
        jr z,.prep
        inc (ix+5)                      ; rushing: twice as fast, straight
        call stepw
        call nc,stepw
        jr c,.end
        dec (ix+10)
        jr nz,.in
.end:   ld (ix+9),0
        jr .in
.prep:  ld a,$42                        ; it warns: red for a moment
        ld bc,$0303
        call paint
        dec (ix+10)
        ret nz
        ld (ix+9),0
        jp attack
.walk:  inc (ix+5)
        call stepw
        jr nc,.in
        ld a,8                          ; a side of the window: mirror
        sub (ix+3)
        and 7
        ld (ix+3),a
.in:    ld a,(ix+2)
        cp 32+WH
        jp nc,respawn
        cp 12
        jr nc,.t
        ld (ix+3),4
.t:     ld a,(ix+9)
        or a
        ret nz
        dec (ix+8)
        jr nz,.steer
        call reload
        ld a,(ix+2)                     ; only from inside the window
        cp 36
        ret c
        cp 32+WH-14
        ret nc
        ld (ix+9),1
        ld (ix+10),6
        call source
        call aim
        ld a,(a_idx)
        inc a
        rrca
        and 7
        ld (ix+3),a
        ret
.steer: dec (ix+4)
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
.chase: ld a,(tgx)
        sub (ix+1)
        call .sign
        ld c,a
        add a,a
        add a,c
        ld c,a
        ld a,(tgy)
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
.sign:  jr c,.neg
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
; the enemy IY is dead
kill:   push ix
        push iy
        pop ix
        ld a,(ix+9)
        cp 4
        jr nz,.r
        ld (ix+0),255
        jr .p
.r:     call respawn
.p:     pop ix
        ld a,$50
        jp points
        IF BOSSID
bossdmg: ld e,a                         ; the boss loses A
        ld a,(bosshp)
        sub e
        jr c,.z
        cp 3
        jr nc,.ok
.z:     ld a,BARN*8-3                   ; (test: it starts again)
.ok:    ld (bosshp),a
        ld a,2
        ld (hudd),a
        ret
        ELSE
bossdmg: ret
        ENDIF
respawn: call rnd                       ; back at the top
        and $7E
        add a,56
        ld (ix+1),a
        ld (ix+2),14
        ld (ix+3),4
        ld (ix+9),0
        ld (ix+12),0
        ld l,(ix+0)
        ld h,0
        ld de,hits-1
        add hl,de
        ld a,(hl)
        ld (ix+11),a
reload: ld l,(ix+0)                     ; until the next attack
        ld h,0
        ld de,waits-1
        add hl,de
        call rnd
        and 31
        cp (hl)
        jr c,$+3
        rrca
        add a,(hl)
        ld (ix+8),a
        ret
hits:   db 1,1,2,2,3
;       lancer, archer, mage, rider, catapult (in its own steps)
waits:  db 34,16,24,46,9
; a step of a trooper: a solid tile turns him, unless he came out of one
stepw:  ld l,(ix+1)
        ld h,(ix+2)
        push hl
        call step
        pop hl
        ret c
        push hl
        ld a,(ix+1)
        ld b,a
        ld c,(ix+2)
        call .solid
        pop bc
        ret z
        push bc
        call .solid
        pop bc
        ret nz
        ld (ix+1),b
        ld (ix+2),c
        call rnd
        and 2
        add a,(ix+3)
        inc a
        inc a
        and 7
        ld (ix+3),a
        ld (ix+4),7
        or a
        ret
.solid: ld a,b
        add a,6
        ld b,a
        ld a,c
        add a,13
        ld c,a
        call tile_at
        and SOLID                       ; (and no carry)
        ret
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
; colour A on the B x C cells of IX, this update
paint:  ld hl,(anewp)
        ex af,af'
        ld a,(ix+2)
        sub 32
        ret c
        rrca
        rrca
        rrca
        and 31
        cp WROWS
        ret nc
        ld (hl),a                       ; row, column, rows, columns, colour
        ld e,a
        inc hl
        ld a,(ix+1)
        rrca
        rrca
        rrca
        and 31
        ld (hl),a
        ld d,a
        inc hl
        ld a,WROWS
        sub e
        cp b
        jr c,$+3
        ld a,b
        ld (hl),a
        inc hl
        ld a,32
        sub d
        cp c
        jr c,$+3
        ld a,c
        ld (hl),a
        inc hl
        ex af,af'
        ld (hl),a
        inc hl
        ld (anewp),hl
        ret

; --- the shots --------------------------------------------------------------------------------
move_shots:
        ld ix,shots
        ld b,NSHOT
.s:     ld a,(ix+0)
        inc a
        jr z,.free
        push bc
        call shot
        pop bc
.free:  ld de,16
        add ix,de
        djnz .s
        ret
shot:   inc (ix+5)
        ld a,(ix+14)
        or a
        jr z,.ns
        ld a,(ix+3)
        inc a
        and 7
        ld (ix+3),a
.ns:    ld a,(scr)
        add a,(ix+2)
        ld (ix+2),a
        ld a,(ix+12)
        cp K_LOB
        jp z,.lob
        dec (ix+4)
        jp z,.die
        cp K_FX
        jp z,.col
        cp K_HOMING
        jr z,.home
        cp K_RETURN
        jr nz,.go
        ld a,(ix+4)
        cp 30
        jr nz,.go
        ld e,(ix+8)
        ld d,(ix+9)
        call negde
        ld (ix+8),e
        ld (ix+9),d
        ld e,(ix+10)
        ld d,(ix+11)
        call negde
        ld (ix+10),e
        ld (ix+11),d
        jr .go
.home:  ld a,(ix+4)
        and 3
        jr nz,.go
        ld b,(ix+1)
        ld c,(ix+2)
        call aim
        ld a,(a_idx)
        sub (ix+13)
        and 15
        jr z,.go
        cp 8
        ld a,1
        jr c,$+4
        ld a,-1
        add a,(ix+13)
        and 15
        ld (ix+13),a
        call heading
        ld hl,(a_vx)                    ; speed 2
        add hl,hl
        ld (ix+8),l
        ld (ix+9),h
        ld hl,(a_vy)
        add hl,hl
        ld (ix+10),l
        ld (ix+11),h
.go:    call .fly
        ld a,(ix+1)
        cp 244
        jp nc,.die
        ld a,(ix+2)
        cp 22
        jp c,.die
        cp 32+WH
        jp nc,.die
        ld a,(ix+1)                     ; trees and walls stop it
        add a,4
        ld b,a
        ld a,(ix+2)
        add a,4
        ld c,a
        cp 32
        jr c,.open
        call tile_at
        and TALL
        jp nz,burst
.open:  ld a,(ix+12)
        cp K_BOLT
        jp z,bolt
        ld a,(objs+1)                   ; the wizard's box, 6 x 8
        sub (ix+1)
        add a,8
        cp 13
        jp nc,.col
        ld a,(objs+2)
        sub (ix+2)
        add a,12
        cp 15
        jp nc,.col
        ld a,5
        call hurt
        jp burst
.lob:   ld a,(scr)                      ; +13 is the ground, y the height over it
        add a,(ix+13)
        ld (ix+2),a
        call .fly
        ld a,(ix+2)
        ld (ix+13),a
        ld e,(ix+4)
        ld d,0
        ld hl,arc
        add hl,de
        sub (hl)
        jr nc,$+3
        xor a
        ld (ix+2),a
        dec (ix+4)
        jr nz,.col
        ld a,(ix+13)
        ld (ix+2),a
        ld a,(objs+1)                   ; it falls: a wider box
        sub (ix+1)
        add a,14
        cp 25
        jr nc,.bst
        ld a,(objs+2)
        sub (ix+2)
        add a,17
        cp 25
        ld a,9
        call c,hurt
.bst:   jp burst
.die:   ld (ix+0),255
        ret
.fly:   ld l,(ix+6)
        ld h,(ix+1)
        ld e,(ix+8)
        ld d,(ix+9)
        add hl,de
        ld (ix+6),l
        ld (ix+1),h
        ld l,(ix+7)
        ld h,(ix+2)
        ld e,(ix+10)
        ld d,(ix+11)
        add hl,de
        ld (ix+7),l
        ld (ix+2),h
        ret
.col:   ld a,(ix+15)
        ld bc,$0202
        jp paint
; the shot IX ends in a burst
burst:  ld (ix+0),T_PUFF
        ld (ix+12),K_FX
        ld (ix+4),8
        ld (ix+5),0
        ld (ix+14),0
        ld (ix+15),$46
        ld a,(ix+1)
        cp 238
        ret c
        ld (ix+1),238
        ret
; the wizard's fire against the enemies
bolt:   ld a,(nspr)
        or a
        jr z,.no
        ld b,a
        ld hl,objs+16+1
        ld de,16
.e:     ld a,(ix+1)
        IF BOSSID
        ld c,a
        ld a,b
        ld (.b+1),a
        ld a,(nspr)
        cp b
        ld a,c
        jr nz,.troop
        sub (hl)                        ; the boss is the first
        cp BOSSW*8-12
        jr nc,.next
        inc hl
        ld a,(ix+2)
        sub (hl)
        dec hl
        cp 40
        jr nc,.next
        ld a,(ix+0)
        cp T_FLAME
        ld a,2
        jr nz,$+4
        ld a,6
        call bossdmg
        ld a,$10
        call points
        jp burst
.troop:
        ENDIF
        sub (hl)
        add a,6
        cp 17
        jr nc,.next
        inc hl
        ld a,(ix+2)
        sub (hl)
        dec hl
        add a,6
        cp 21
        jr c,.hit
.next:  add hl,de
.b:     ld a,0
        djnz .e
.no:    ld a,(ix+15)
        ld bc,$0202
        jp paint
.hit:   dec hl
        ld a,(hl)
        inc a
        jr z,.none
        push hl
        pop iy
        ld a,(iy+12)                    ; a crouched guard: the parapet takes it
        cp 6
        jp z,burst
        ld a,(ix+0)
        cp T_FLAME
        jr z,.dead
        dec (iy+11)
        jp nz,burst
.dead:  call kill
        jp burst
.none:  inc hl
        jr .next
points: ld hl,score+2                   ; A more, in BCD
        add a,(hl)
        daa
        ld (hl),a
        dec hl
        ld a,(hl)
        adc a,0
        daa
        ld (hl),a
        dec hl
        ld a,(hl)
        adc a,0
        daa
        ld (hl),a
        ld a,2
        ld (hudd),a
        ret

isr:    push af
        push bc
        push de
        push hl
        push ix
        ld hl,(frames)
        inc hl
        ld (frames),hl
        call music_frame
        pop ix
        pop hl
        pop de
        pop bc
        pop af
        ei
        reti
back:   ld a,(port)
        and 8
        ld a,$C0
        ret z
        ld a,$40
        ret

; --- sprites on the ring ------------------------------------------------------------------------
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
        ld hl,rnew
        ld (rnewp),hl
        ld a,(nspr)
        or a
        jr z,.wiz
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,objs
        add hl,de
        ld b,a
.o:     push bc
        push hl
        push hl
        pop ix
        ld a,(ix+0)
        inc a
        jr z,.nb
        ld a,(ix+12)
        ld (hcut),a
        push ix
        call draw
        pop ix
        IF BOSSID
        ld a,(ix+0)
        cp T_BOSS
        jr nz,.nb
        ld a,(ix+9)                     ; white while it prepares its rush
        dec a
        ld a,BOSSCOL
        jr nz,$+4
        ld a,$47
        ld e,a
        ld a,(frozen)
        or a
        ld a,e
        jr z,$+4
        ld a,$45
        ld bc,$0700+BOSSW
        call paint
        ENDIF
.nb:
        pop hl
        ld de,-16
        add hl,de
        pop bc
        djnz .o
        xor a
        ld (hcut),a
.wiz:   ld hl,trect                     ; a tile that changed: both screens copy it
        ld a,(hl)
        inc a
        jr z,.nt
        ld de,(rnewp)
        push hl
        ldi
        ldi
        ldi
        ldi
        pop hl
        ld (hl),255
        ld (rnewp),de
.nt:    ld a,(twint)
        ld ix,twin
        cp 20                           ; it flickers before it goes
        jr nc,.tw
        and 2
        jr z,.ntw
.tw:    call draw
.ntw:   ld ix,objs
        ld a,(inv)
        and 2
        call z,draw
        ld ix,shots
        ld b,NSHOT
.s:     ld a,(ix+0)
        inc a
        jr z,.free
        push bc
        push ix                         ; (DRAW uses IXL)
        call draw
        pop ix
        pop bc
.free:  ld de,16
        add ix,de
        djnz .s
        ld ix,drake
        ld a,(ix+2)
        or a
        ret z
        jp draw
hcut:   db 0

draw:   ld l,(ix+0)
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,types
        add hl,de
        ld a,(hl)
        call page
        inc l
        ld a,(hcut)
        or a
        jr nz,$+3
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
.bot:   ld hl,(rnewp)
        ld (hl),b                       ; y, rows, column, width
        inc hl
        ld (hl),c
        inc hl
        ld a,(ix+1)
        rrca
        rrca
        rrca
        and 31
        ld (hl),a
        inc hl
        ld a,(wid)
        ld (hl),a
        inc hl
        ld (rnewp),hl
        ld a,(top)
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
        jr c,.w2
        cp 7
        jp z,.w7
        jp nc,.w9
        jp .w4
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

.w4:
        DUP 3
        CELL 0
        EDUP
        CELL 1
        NEXTROW 4
        jp nz,.w4
        ld (savep),bc
        ret

.w9:
        DUP 8
        CELL 0
        EDUP
        CELL 1
        NEXTROW 9
        jp nz,.w9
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
        jr c,.w2
        cp 7
        jp z,.w7
        jp nc,.w9
        jp .w4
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

.w4:
        DUP 4
        ldi
        EDUP
        ld a,e
        add a,28
        ld e,a
        jr nc,$+3
        inc d
        dec ixl
        jr nz,.w4
        pop hl
        jp .n

.w9:
        DUP 9
        ldi
        EDUP
        ld a,e
        add a,23
        ld e,a
        jr nc,$+3
        inc d
        dec ixl
        jr nz,.w9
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
        set 5,l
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


; --- the whole window if it scrolled since this screen was drawn, else the rectangles -------------
show_window:
        ld hl,rl5
        ld de,stamp5
        ld a,(port)
        and 8
        jr nz,$+8
        ld hl,rl7
        ld de,stamp7
        push hl
        ld a,(de)
        ld c,a
        ld a,(cam)
        ld (de),a
        cp c
        jr z,.part
        call copy_window
        jr .keep
.part:  pop hl
        push hl
        call copy_list
        ld hl,(rnewp)
        ld (hl),255
        ld hl,rnew
        call copy_list
.keep:  ld hl,(rnewp)
        ld (hl),255
        inc hl
        ld de,rnew
        or a
        sbc hl,de
        ld b,h
        ld c,l
        ex de,hl
        pop de
        ldir
        ret
stamp5: db 1                            ; (CAM is even: never equal at first)
stamp7: db 1
copy_list:                              ; y, rows, column, width ... 255
        ld a,(hl)
        inc a
        ret z
        ld b,(hl)
        inc hl
        ld c,(hl)
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        call copy_rect
        pop hl
        jr copy_list
copy_rect:                              ; B y, C rows, E column, D width
        ld a,32
        sub d
        ld (.add+1),a
        ld a,9                          ; into the row of LDI, two bytes each
        sub d
        add a,a
        ld (.jump+1),a
        ld ixl,c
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
        or e
        ld l,a
        push hl
        ld a,(top)                      ; ring address
        add a,b
        jr c,.wr
        cp WH
        jr c,.nw
.wr:    sub WH
.nw:    ld c,a
        ld a,WH
        sub c
        ld ixh,a                        ; rows before the ring wraps
        ld a,c
        call crow_addr
        ld d,0
        add hl,de
        ld (.col+1),de
        ld de,ring
        add hl,de
        pop de
.row:   push de
.jump:  jr $+2
        DUP 9
        ldi
        EDUP
.add:   ld a,0
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        dec ixh
        jr nz,.nowrap
        ld hl,ring
.col:   ld de,0
        add hl,de
.nowrap: pop de
        inc d
        ld a,d
        and 7
        jr nz,.ok
        ld a,e
        add a,32
        ld e,a
        jr c,.ok
        ld a,d
        sub 8
        ld d,a
.ok:    dec ixl
        jr nz,.row
        ret

; --- colours: the dim ring, the lit one inside the halo, then what has its own -------------------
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
        jr z,.cells
        call back
        add a,$18
        ld d,a
        ld e,0
        ld a,(ctop)
        push af
        call crow_addr
        ld bc,(csrc)
        add hl,bc
        pop bc
        ld a,WROWS
        sub b
        push bc
        call .rows
        pop af
        ld hl,(csrc)
        or a
        call nz,.rows
        jr .halo
.cells: call alist                      ; undo the cells of this screen
.u:     ld a,(hl)
        inc a
        jr z,.halo
        call acell
.ur:    push bc
        push hl
        push de
        ld a,c
        call dimrow
        ld b,0
        ld c,ixl
        ldir
        pop de
        ld hl,32
        add hl,de
        ex de,hl
        pop hl
        pop bc
        inc c
        djnz .ur
        jr .u
.halo:  ld a,(wyc)
        sub 5
        ld c,a
        ld ixl,11
        ld de,halo
.h:     push de
        ld a,(de)
        ld b,a
        ld a,c
        cp WROWS
        jr nc,.skip
        ld a,(wxc)
        sub b
        jr nc,$+3
        xor a
        ld e,a
        ld a,(wxc)
        add a,b
        cp 32
        jr c,$+4
        ld a,31
        sub e
        inc a
        ld b,a
        push bc
        ld a,c
        call dimrow0
        push de
        ld de,clit-cdim
        add hl,de
        pop de
        push hl
        ld a,c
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
        ld hl,(anewp)                   ; paint the new cells
        ld (hl),255
        ld hl,anew
.p:     ld a,(hl)
        inc a
        jr z,.done
        call acell
        dec hl
        ld c,(hl)
        inc hl
        ex de,hl
.pr:    push bc
        push hl
        ld b,ixl
        ld a,c
.pc:    ld (hl),a
        inc hl
        djnz .pc
        pop hl
        ld bc,32
        add hl,bc
        pop bc
        djnz .pr
        ex de,hl
        jr .p
.done:  call alist
        ex de,hl
        ld hl,(anewp)
        inc hl
        ld bc,anew
        or a
        sbc hl,bc
        push hl
        pop bc
        ld hl,anew
        ldir
        ret
.rows:  ld ixl,a
.rw:    DUP 32
        ldi
        EDUP
        dec ixl
        jp nz,.rw
        ret
alist:  ld hl,al5
        ld a,(port)
        and 8
        ret nz
        ld hl,al7
        ret
; entry HL: C row, B rows, IXL columns, DE colour cell of the hidden screen; HL next
acell:  ld c,(hl)
        inc hl
        ld e,(hl)
        inc hl
        ld b,(hl)
        inc hl
        ld a,(hl)
        ld ixl,a
        inc hl
        inc hl
        push hl
        ld a,e
        ld (acol),a
        ld a,c
        call crow_addr
        ld d,0
        add hl,de
        call back
        add a,$18
        add a,h
        ld h,a
        ex de,hl
        pop hl
        ret
dimrow: push de                         ; HL = dim colours, row A, column ACOL
        ld de,(acol)
        ld d,0
        call dimrow0
        pop de
        ret
dimrow0: ld hl,ctop                     ; the same, column DE
        add a,(hl)
        cp WROWS
        jr c,$+4
        sub WROWS
        call crow_addr
        ld d,0
        add hl,de
        push de
        ld de,cdim
        add hl,de
        pop de
        ret
acol:   db 0
halo:   db 2,4,5,6,6,6,6,6,5,4,2
wxc:    db 0
wyc:    db 0
wid:    db 0
savep:  dw 0
recp:   dw 0
rnewp:  dw 0
anewp:  dw 0
rl5:    db 255
        ds 4*28
rl7:    db 255
        ds 4*28
rnew:   ds 4*28+1
al5:    db 255
        ds 5*24
al7:    db 255
        ds 5*24
anew:   ds 5*24+1
shots:  ds 16*NSHOT
recs:   ds 2*60
        include "sprites.inc"           ; ftab: 24 graphics a type
        ALIGN 16
types:  include "types.inc"
        ALIGN 256
tilecol: incbin "tilecol12.bin"
cdim:   ds WROWS*32
clit:   ds WROWS*32
        IF BOSSID
save:   ds 9*48+8+5*60+4*7*8+64+NSHOT*28+64
        ELSE
save:   ds 9*76+4*7*8+64+NSHOT*28+64
        ENDIF
        ALIGN 256
ring:   ds 32*WH
        ASSERT $ <= $BD00
        DISPLAY "free in bank 2: ",/D,$BD00-$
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
        PAGE 7
        org $DB00
        incbin "bank7.bin"
        PAGE 0
        SAVESNA SNAFILE,start
