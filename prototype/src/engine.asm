; =============================================================================
; Seidr, the engine: every enemy attacks in its own way, the
; bosses follow scripts, shots hit the wizard and his fire hits them. While the
; level does not scroll only the cells that changed are copied to the screen.
; Solid tiles stop the wizard and the troops, tall ones also the shots. Guards rise
; from behind the parapets to shoot. Traps, food and six powers (keys 1 to 6) are
; tiles that act under the wizard's feet.
; From the command line: QUICK (1: no title, straight into STAGE), SNAFILE.
; =============================================================================
        DEVICE ZXSPECTRUM128
WROWS   equ 22
BOSSHP  equ 61
GLOW    equ 38
WCOLS   equ 32
WH      equ WROWS*8
MAPROWS equ 128
NBOLT   equ 6                           ; the first shots are only for the wizard
NSHOT   equ NBOLT+11                ; (ESLOTS of the last ones are in use)
NRECT   equ 11+NSHOT                    ; rectangles drawn in an update
NCELL   equ 8+NSHOT                     ; groups of cells painted
NSOULS  equ 40                          ; what a boss gives up
RELOAD  equ 3                           ; updates between two bolts of the wizard
SOLID   equ 1
TALL    equ 2
SPECIAL equ 4
SPIKES  equ 15                          ; tiles, as EXTRA in art.py
PLATE   equ 16
SNARE   equ 17
BREAD   equ 18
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
T_SOUL  equ 19
T_DRAGON equ 20
FALLING equ 47                          ; updates of his death, F_DIE
FROST   equ 80                          ; updates the troops stand still; a boss, half of them
T_FOG   equ 26                          ; two tiles
K_STRAIGHT equ 0
K_HOMING equ 1
K_LOB   equ 2
K_RETURN equ 3
K_FX    equ 4
K_BOLT  equ 5
K_SOUL  equ 6
EASE equ 20                             ; see EASY
BLOW    equ 9                           ; the blast of a boulder; on the head, twice
C_BLAST equ $72                         ; red on yellow, then yellow on red

        include "sizes.inc"
        org $4000
        incbin "loading.scr"            ; as the tape leaves it
        org $5B00
; the data of the stage: unpacked here in one go
map:    ds 16*MAPROWS
posts:  ds MAPROWS
p_mix:  ds 8                            ; roaming enemies, drawn by lot
p_roam: db 0                            ; how many
p_light: db 0                           ; updates a point of light lasts
p_wait: db 0                            ; more updates between two attacks, or less (signed)
p_hard: db 0                            ; added to every blow
p_dmg:  dw 0                            ; what a point of damage does to the boss, of 256
b_w:    db 0                            ; the boss: cells, colour, last x
b_col:  db 0
b_lim:  db 0
p_tcol: ds 39
p_name: ds NAME_LEN                     ; texts: its name, that of the boss, its page
p_foe:  ds FOE_LEN
p_page: ds PAGE_LEN
tiles:  ds 13*32
STAGE_END:
        incbin "tilefix.bin"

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
        ld a,(quick)
        or a
        ld hl,f_load                    ; the loading screen stays until a key
        call z,front
        ld a,7
        call page
        ld hl,$C000
        ld de,$4000
        ld bc,6912
        ldir
        ld a,(quick)
        or a
        jr nz,new_game
        ld hl,f_logo
        jr title.on
title:  ld hl,f_title
.on:    call front
        xor a
        ld (stage),a
new_game:
        ld hl,score
        ld de,score+1
        ld bc,2
        ld (hl),0
        ldir
        ld a,3
        ld (lives),a
        xor a
        ld (souls),a
        ld (life),a                     ; they fill in the page of the stage
        ld (glow),a
        ld hl,charges
        ld de,pcount
        ld bc,6
        ldir
do_stage: ld sp,$BFFE
        ld hl,f_stage
        call front
        ld hl,p_wait
        ld a,(easy)
        add a,(hl)
        ld (hl),a
        ld hl,f_init
        call front
        call panel
        ld a,(frames)
        ld (last),a
        jp main
charges: db 1,1,1,1,1,1
easy:   db 0                            ; EASE in an easy game: that much longer between two attacks
; carry: 1, 2 or space pressed, and EASY set by which one; for the title
f_go:   ld a,$F7
        in a,($FE)
        cpl
        rra
        jr nc,.n
        ld a,EASE
        ld (easy),a
        ret
.n:     rra
        jr c,.y
        ld a,$7F
        in a,($FE)
        cpl
        rra
        ret nc
.y:     ld a,0
        ld (easy),a
        ret
play:   di
        call music_play
        ld hl,0                         ; FRAMES counts from the first note
        ld (frames),hl
        xor a
        ld (last),a
        ld (m_beat),a
        ei
        ret
; the code of bank 4: HL, with the screen of bank 5 on view
front:  ld (.to),hl
        ld a,$10
        ld (port),a
        ld a,4
        call page
.to equ $+1
        jp 0
; HL in the bank A unpacked to DE, for the code of bank 4
unpack_from: call page
        call unpack
        ld a,4
        jp page
; things of the scenes of src/front.asm, here because its bank is full
c_cues: dw 64,256,384,C_BACK,896,C_FIRE,1536,1680 ; when the states 5 to 12 end
; one step of A towards C, D the heading if it is over it and E if under; Z: there already
c_walk: and $FE
        cp c
        ret z
        ld (ix+3),e
        jr c,$+5
        ld (ix+3),d
        inc (ix+5)
        call step
        or 255
        ret
f_same: db 0,1,2,3,4,5,6,7
f_down: db 0,0,0,1,1,1,2,5
        ASSERT high f_same = high (f_down+7) ; (F_LAST adds only to the low byte)
c_shots: db T_BOLT,T_FLAME,T_VENOM,T_STAR,T_ORB,T_HAMMER,T_FLAME,T_BOLT
f_pose: ld de,ftab+24                   ; the three frames that look down
        ld bc,6
        ldir
        ret
f_spot:  call rnd                        ; BC = somewhere in the body
        and 31
        ld b,a
        ld a,(bpos)
        add a,b
        ld b,a
        call rnd
        and 31
        ld c,a
        ld a,(bpos+1)
        add a,c
        ld c,a
        ret
; HL to DE in the bank 6, BC bytes, for the code of bank 4
to_bank6: push bc
        ld a,6
        call page
        pop bc
        ldir
        ld a,4
        jp page
; something has ended
events: xor a
        ld (event),a
        dec c
        jr z,.next
        dec c
        jp nz,do_stage
        call best
        ld hl,f_over
        ld a,(stage)                    ; the page of the end is enough for who wins
        cp 8
        call nz,front
        jp title
.next:  ld hl,stage
        inc (hl)
        ld a,(hl)
        cp 8
        jp c,do_stage
        ld hl,f_end
        call front
        ld c,2
        jr events

panel:  ld a,7                          ; screen 5 to screen 7
        call page
        ld hl,$4000
        ld de,$C000
        ld bc,6912
        ldir
        ret
vacate: ld (hl),255
        add hl,de
        djnz vacate
        ret

; the top of the level: the boss, and its name on the screen 5; from there to the other
enter:  ld a,(port)
        push af
        ld a,4
        call page
        call f_enter
        ld hl,song_boss
        call play
        pop af
        ld (port),a
        ld a,7
        call page
        ld hl,$50C0
        ld de,$D0C0
        ld a,8
.l:     push hl
        push de
        ld bc,32
        ldir
        pop de
        pop hl
        inc h
        inc d
        dec a
        jr nz,.l
        ld hl,$5AC0
        ld de,$DAC0
        ld bc,32
        ldir
        ld a,2
        ld (hudd),a
        ret
clear_shots:
        ld hl,shots+16*NBOLT
        ld de,16
        ld b,NSHOT-NBOLT
        jr vacate

; one more soul: a hundred are a life, and the counter, 0 again, flashes in red for a while
soul_in: ld hl,souls                    ; in BCD
        ld a,(hl)
        add a,1
        daa
        ld (hl),a
        ret nc
        ld a,64
        ld (hundred),a
        ld a,SFX_PICK
        call sfx
        ld hl,lives
        ld a,(hl)
        cp 9
        ret nc
        inc (hl)
        ret
; panel: lives and souls
counts: ld de,WROWS*256+256+16
        call scradr
        inc h
        inc h
        ld a,(lives)                    ; in the left half of the cell
        rlca
        rlca
        rlca
        rlca
        or 15
        ld b,a
        call digits
        inc l
        ld a,(souls)
        ld b,a
        call digits
        call back
        add a,$1A
        ld h,a
        ld l,$E0+17                     ; the colour of the icon and the number
        ld a,(hundred)
        or a
        ld a,$47
        jr z,$+4
        ld a,$C2                        ; red, flashing
        ld (hl),a
        inc l
        ld (hl),a
        ret

; every update: the light fades, and in the dark so does he
light:  ld hl,hundred
        ld a,(hl)
        or a
        jr z,.no100
        dec (hl)
        call z,redraw
.no100: ld a,(finev)                    ; it goes out as he falls
        cp 3
        ret nc
        ld hl,gtick
        dec (hl)
        ret nz
        ld a,(arena)
        or a
        ld a,(p_light)
        ld c,a
        jr z,.g
        srl c
        add a,c
.g:     ld (hl),a
        ld a,2
        ld (hudg),a
        ld hl,glow
        ld a,(hl)
        or a
        jr z,.dark
        dec (hl)
        jr halo_size
.dark:  ld a,8                          ; the dark bites faster than the light fades
        ld (gtick),a
        ld hl,life
        ld a,(hl)
        cp 2
        ret c
        dec (hl)
        ret
redraw: ld a,2
        ld (hudd),a
        ret
halo_size:                              ; four sizes, by the light left
        ld a,(glow)
        ld hl,halos
        ld de,11
.s:     sub 10
        jr c,.d
        add hl,de
        jr .s
.d:     ld de,(halop)
        ld (halop),hl
        or a
        sbc hl,de
        ret z
        ld a,255
        ld (akey5),a
        ld (akey7),a
        ret
halos:  db 255,255,255,1,2,2,2,1,255,255,255
        db 255,255,2,3,4,4,4,3,2,255,255
        db 255,2,4,5,5,5,5,5,4,2,255
        db 2,4,5,6,6,6,6,6,5,4,2

; the end of the wizard, FINEV 3: F_DIE, 4: F_LAST; that of a boss, 1: F_WIN
finish: ld a,(finev)
        dec a
        push af
        ld a,4
        call page
        pop af
        jp z,f_win
        jp f_die

hl16:   add hl,hl                       ; A = HL / 16, the map row
        add hl,hl
        add hl,hl
        add hl,hl
        ld a,h
        and MAPROWS-1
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
        ld a,(cam)
        and 15
        ret nz
        ld hl,(cam)
        call hl16
        ld c,32
        jr post_at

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
        add a,14
        ld hl,p_wait
        add a,(hl)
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

; what the tile under the feet does: in bank 4
special: push af
        ld a,4
        call page
        pop af
        jp f_special
trect:  db 255,0,0,2,255
tleft:  db 0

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
        push hl
        ld hl,pbusy-2                   ; not while its last effect goes on
        add hl,de
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld a,(hl)
        pop hl
        or a
        jp nz,.run
        dec (hl)
        ld a,2
        ld (hudd),a
        ld hl,.run
        push hl
        dec e
        jr z,.fire
        dec e
        jr z,.frost
        dec e
        jp z,.cloud
        dec e
        jr z,.dragon
        dec e
        jr nz,.death
        ld a,110                        ; his double, mirrored on the line beside him
        ld (twint),a
        ld a,(objs+1)
        add a,12
        ld (axis),a
        ret
.frost: ld a,FROST
        ld (frozen),a
        ret
.death: ld a,5
        ld (flash),a
        ld (deatht),a
        ld a,(stage)                    ; the powers only scratch a boss, this one less in each stage:
        cpl                             ; 8, 7, 6, 5, 4, 3, 3, 2
        add a,9
        cp 3
        adc a,0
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
        ld a,30
        ld (firet),a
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
.cloud: ld hl,cloudt                    ; ten clouds: they come one by one, stir and go
        ld (hl),40
        ret

.run:   ld hl,firet
        ld a,(hl)
        or a
        jr z,$+3
        dec (hl)
        inc hl                          ; deatht
        ld a,(hl)
        or a
        jr z,$+3
        dec (hl)
        ld hl,frozen
        ld a,(hl)
        or a
        jr z,$+3
        dec (hl)
        ld a,(cloudt)
        or a
        jr z,.nc
        ld a,4
        call page
        call f_clouds
        ld a,(tick)
        and 3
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

pbusy:  dw firet,frozen,cloudt,drake+2,twint,deatht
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
        ld a,(iy+0)
        cp T_BOSS
        jr nz,slay
        ld a,(tick)
        and 3
        ret nz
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
poison: ld a,(iy+0)                     ; he loses strength while a cloud touches him
        cp T_BOSS
        jr z,.boss
        ld bc,$0204
        call .in
        jr c,.hit
        ld bc,$090D
        call .in
        ret nc
.hit:   dec (iy+11)
        ret nz
        jr slay
.boss:  ld a,(tick)
        and 4
        ret nz
        ld c,8
.br:    ld b,8
.bc:    push bc
        call .in
        pop bc
        ld a,1
        jp c,bossdmg
        ld a,b
        add a,16
        ld b,a
        cp 56
        jr c,.bc
        ld a,c
        add a,16
        ld c,a
        cp 56
        jr c,.br
        ret
.in:    ld a,(iy+1)                     ; carry if there is a cloud at (B, C) from him
        add a,b
        ld b,a
        ld a,(iy+2)
        add a,c
        ld c,a
        call tile_at
        ld a,(hl)
        cp T_FOG
        ccf
        ret
pkey:   db 0
bdam:   db 0
axis:   db 0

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
a_mage: call rnd                        ; a fast ball of fire, or an orb that turns after him
        rra
        jp c,fireball
        call source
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
        ld hl,b_src
        add a,(hl)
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
        ld h,NBOLT
        ld a,(s_type)
        cp T_BOLT
        jr z,.f
        ld iy,shots+16*NBOLT
        ld a,(eslots)
        ld h,a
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
shotdef: db K_BOLT,8,16,0,$46             ; short range, as in Commando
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
        db K_SOUL,1,90,0,$47            ; soul

; --- the boss: scripts of patterns, pairs pattern and shot --------------------------------
P_WALL  equ 1                           ; up to LOB, the heavy ones: a longer rest after them
P_FAN5  equ 2
P_RING  equ 3
P_SPIRAL equ 4
P_RAIN  equ 5
P_BURST equ 6
P_LOB   equ 7
P_CHARGE equ 8
P_PAIR  equ 9
P_FAN3  equ 10
P_THROW equ 11
scripts: dw .garmr,.starkadr,.julebukk,.gullveig,.jormungandr,.volundr,.baldr,.emperor
.garmr: db P_FAN3,T_FLAME, P_CHARGE,0, 0
.starkadr: db P_RING,T_AXE, P_BURST,T_SPEAR, 0
.julebukk: db P_CHARGE,0, P_PAIR,T_ORB, 0
.gullveig: db P_RAIN,T_FLAME, P_SPIRAL,T_FLAME, 0
.jormungandr: db P_FAN5,T_VENOM, P_WALL,T_VENOM, 0
.volundr: db P_THROW,T_HAMMER, P_LOB,T_BOULDER, 0
.baldr: db P_RING,T_STAR, P_SPIRAL,T_STAR, 0
.emperor: db P_BURST,T_SPEAR, P_PAIR,T_ORB, P_CHARGE,0, 0
b_script: dw 0
b_w8:   db 0
b_hit:  db 0
b_src:  db 0
bptr:   dw 0
bpat:   db 0
btype:  db 0
bang:   db 0
boss:   ld a,(frozen)
        cp FROST/2+1
        ret nc
        ld a,(objs+1)                   ; touching it hurts
        sub (ix+1)
        add a,4
        ld hl,b_hit
        cp (hl)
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
        cp 32+WH-54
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
        ld a,(btype)                    ; not that of who shot last
        ld (s_type),a
        ld a,8
        call heading
        jp launch
.idle:  dec (ix+8)
        ret nz
        ld hl,(bptr)
        ld a,(hl)
        or a
        jr nz,.go
        ld hl,(b_script)
        ld a,(hl)
.go:    ld (bpat),a
        inc hl
        ld c,(hl)
        inc hl
        ld (bptr),hl
        ld b,a
        call rnd
        and 15
        ld e,a
        ld a,b
        cp P_LOB+1
        ld a,42
        jr c,.rest
        ld a,(p_wait)
        add a,30
.rest:  add a,e
        ld (ix+8),a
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

; the enemy IY is dead
kill:   push ix
        push iy
        pop ix
        ld a,(ix+9)
        cp 4
        jr nz,.r
        ld (ix+0),255
        jr .p
.r:     push hl
        call .soul
        call respawn
        pop hl
        jr .q
.p:     call .soul
.q:     pop ix
        ld a,$50
        jp points
.soul:  ld a,SFX_BLAST
        call sfx
        ld a,(ix+2)
        add a,4
        cp 34
        ret c
        ld c,a
        ld a,(ix+1)
        add a,2
        ld b,a
        ld a,T_SOUL
        jp still
bossdmg: ld b,a                         ; the boss loses A, less the harder it is; nothing while the wizard falls
        ld a,(fin)
        or a
        ret nz
        ld hl,(p_dmg)
        ex de,hl
        ld hl,0
.m:     add hl,de
        djnz .m
        ex de,hl
        ld hl,(bossf)                   ; L = fraction
        ld a,(bosshp)
        ld h,a
        or a
        ret z
        sbc hl,de
        jr c,.z
        ld a,l
        ld (bossf),a
        ld a,h
        ld (bosshp),a
        or a
        jr z,.z
        ld a,2
        ld (hudg),a
        ret
.z:     xor a
        ld (bosshp),a
        ld (bcnt),a
        ld hl,(objs+16+1)
        ld (bpos),hl
        ld a,255
        ld (objs+16),a
        ld a,1
        ld (fin),a
        ld (finev),a
        ld a,NSOULS
        ld (wleft),a
        ld a,8
        ld (flash),a
        push ix
        call clear_shots
        ld hl,slay
        call foes
        ld hl,song_win
        call play
        pop ix
        xor a
        ld (nspr),a
        ld (twint),a
        ld a,$99
        call points
        jp redraw
respawn: call rnd                       ; back at the top, perhaps another one
        and 7
        ld e,a
        ld d,0
        ld hl,p_mix
        add hl,de
        ld a,(hl)
        ld (ix+0),a
        ld e,a
        ld hl,slows-1
        add hl,de
        ld a,(hl)
        ld (ix+6),a
        ld a,236
        ld (ix+7),a
        call rnd
        and $7E                         ; up to 64 pixels to a side of the wizard: no way round
        ld l,a
        ld a,(objs+1)
        srl a
        srl l
        add a,l
        sub 32                          ; (halves, so as not to go past 255)
        jr c,.lo
        cp 14
        jr nc,.hi
.lo:    ld a,14
.hi:    cp 103
        jr c,$+4
        ld a,103
        add a,a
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
        jr c,$+4
        srl a
        add a,(hl)
        ld hl,p_wait
        add a,(hl)
        ld (ix+8),a
        ret
slows:  db 1,1,1,0,3
hits:   db 1,1,2,3,5
;       lancer, archer, mage, rider, catapult (in its own steps)
waits:  db 26,14,18,34,10

; what the boss leaves uncovered since it was drawn on this screen, HL = its rectangle there
boss_edges: ld b,(hl)
        inc hl
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld a,(objs+16+2)
        sub 32
        sub b
        jr z,.side
        push de
        jr c,.up
        cp 48
        jr c,$+4
        ld a,48
        ld c,a                          ; it went down: the rows above
        push bc
        jr .t
.up:    neg
        cp 48
        jr c,$+4
        ld a,48
        ld c,a
        push bc
        ld a,b
        add a,48
        sub c
        ld b,a
.t:     call copy_rect
        pop bc
        pop de
.side:  ld a,(objs+16+1)
        rrca
        rrca
        rrca
        and 31
        sub e
        ret z
        jr c,.left
        cp d
        jr c,$+3
        ld a,d
        ld d,a
        jr .c
.left:  neg
        cp d
        jr c,$+3
        ld a,d
        ld h,a
        ld a,e
        add a,d
        sub h
        ld e,a
        ld d,h
.c:     ld c,48
        jp copy_rect
boss_draw: ld ix,objs+16
        ld a,(ix+0)
        cp T_BOSS
        ret nz
        call draw
        ld ix,objs+16
        ld a,(ix+9)                     ; white while it prepares its rush
        dec a
        ld a,(b_col)
        jr nz,$+4
        ld a,$47
        ld e,a
        ld a,(frozen)
        cp FROST/2+1
        ld a,e
        jr c,$+4
        ld a,$45
        ld hl,b_w
        ld c,(hl)
        ld b,7
        jp paint

; --- HUD: bars and score, on the hidden screen ---------------------------------------------
hud:    ld a,(busy)                     ; not in an update with all the colours to copy: they come in
        or a                            ; pairs, one for each screen, and so the turns are kept
        jr z,.now
        ld a,(cloudt)                   ; (but the clouds change the colours in every update)
        or a
        ret z
.now:   ld hl,hudd
        ld a,(hl)
        or a
        jr nz,.full
        ld hl,hudg                      ; most times only the bars
        ld a,(hl)
        or a
        ret z
        dec (hl)
.bars:  ld a,(life)
        ld c,a
        ld b,5
        ld de,WROWS*256+256+2
        call bar
        ld a,(glow)
        ld c,a
        ld b,5
        ld de,WROWS*256+256+9
        call bar
        ld a,(arena)
        or a
        ret z
        ld a,(bosshp)
        ld c,a
        ld b,8
        ld de,WROWS*256+24
        jp bar
.full:  dec (hl)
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
        call .bars
        call counts
        ld de,WROWS*256+3
        ld bc,score
        call .six
        call best                       ; the best one, as the stage begins and when this one goes over it
        jr z,.high
        ld a,(tick)
        cp 8
        ret nc
.high:  ld de,WROWS*256+10
        ld bc,high_score
.six:   push bc                         ; digits two a cell, from a whole cell
        call scradr
        inc h
        inc h
        pop de
        ld b,3
.two:   push bc
        push de
        ld a,(de)
        ld b,a
        call digits
        pop de
        pop bc
        inc de
        djnz .two
        ret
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
        include "tables.inc"
        include "dzx0.asm"
        include "music.asm"
ltx:    db 0
lty:    db 0
wleft:  db 0                            ; souls the dead boss has yet to give up
wint:   db 0
hundred: db 0                           ; updates the counter still flashes
        include "songs.inc"
        ASSERT $ <= $7FF0

        org $8000
; The screen drawn is shown on its frame, not when the update ends: meanwhile the next one goes on with
; all that does not draw, so an update that takes long lives on what the one before has saved.
main:   ld a,(hold)                     ; tests stop here
        or a
        jr z,.run
        call flip_due
        jr main
.run:
        ld a,(event)
        or a
        jr z,.go
        call flip_wait
        ld a,(event)
        ld c,a
        jp events
.go:    ld hl,tick
        inc (hl)
        ld hl,(apn)
        ld (anewp),hl
        call wizard
        call flip_due
        ld a,(scr)
        or a
        jr z,.ns
        call scroll_step
        call post_scan
.ns:    ld a,(arena)
        or a
        ld hl,(cam)
        jr nz,.na
        ld a,h
        or l
        jr nz,.na
        call flip_wait
        call enter
.na:    call flip_due
        call light
        call powers
        call flip_due
        call objects
        call flip_due
        call move_shots
        call flip_wait
        ld a,7
        call page
        call show_window
        call draw_all
        ld a,7
        call page
        call copy_attrs
        call hud
        ld a,1
        ld (drawn),a
        jr main
flip_wait: call flip_due
        ld a,(drawn)
        or a
        jr nz,flip_wait
        ret
; shows what is drawn, if there is anything and it is time: one update every RATE frames; a late
; one does not wait, and the next ones make up for it
flip_due: ld a,(drawn)
        or a
        ret z
        ld a,(sync)
        or a
        jr z,flip
        ld a,(frames)
        ld hl,last
        sub (hl)
        ld hl,rate
        cp (hl)
        ret c
        ld c,a
        ld a,(last)
        add a,(hl)
        ld (last),a
        ld a,c
        sub (hl)
        cp 3
        jr c,flip
        ld a,(frames)                   ; too late to make up for
        ld (last),a
flip:   ld a,(port)
        xor 8
        ld (port),a
        xor a
        ld (drawn),a
        ld a,7
        call page
        ld hl,(updates)
        inc hl
        ld (updates),hl
        ret
drawn:  db 0
sync:   db 1
hold:   db 0
rate:   db 3
last:   db 0
port:   db $10
quick:  db QUICK
stage:  db 0
warp:   dw 8                            ; CAM before the ring is filled (184 more: 92 steps)
frames: dw 0
updates: dw 0
force:  db 0
demo:   db 0
cast:   db 0                            ; power to invoke, 1 to 6
pcount: ds 6
event:  db 0                            ; 1 the boss is dead, 2 so is the wizard, 3 the stage again
lives:  db 3
souls:  db 0
high_score: db 0,$50,0
csrc:   dw cdim
halop:  dw halos+33
drake:  db T_DRAGON,0,0,0,0,0,0,0
; all these are 0 as a stage begins
vars:
always: db 0
tick:   db 0
flash:  db 0
frozen: db 0
snared: db 0
cloudt: db 0
twint:  db 0
firet:  db 0
deatht: db 0                            ; after firet
arena:  db 0
fin:    db 0
finev:  db 0
bcnt:   db 0
bossf:  db 0
scr:    db 0
top:    db 0
ctop:   db 0
reloadt: db 0
eslots: db 0
glow:   db 0
gtick:  db 0
inv:    db 0
twin:   ds 16
vars_end:
bpos:   dw 0
tgx:    db 0
tgy:    db 0
nspr:   db 0
cam:    dw 0
akey5:  ds 3,255
akey7:  ds 3,255
seed:   dw $1D2B
life:   db LIFE
bosshp: db 0
hudd:   db 2
hudg:   db 0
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
        ld hl,fin
        ld a,(hl)
        or a
        jp nz,finish
.lives: ld hl,reloadt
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
.fire:  ld (hl),RELOAD
        ld a,SFX_BOLT
        call sfx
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
        or a
        jp p,.dn
        ld hl,(cam)                     ; the arena of the boss does not scroll
        ld a,h
        or l
        jr z,.dn
        ld a,(ix+2)
        cp 32+WH*9/16
        jr nc,.dn
        ld a,2                          ; the level moves instead of the wizard
        ld (scr),a
        jr .under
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
        ld hl,(cam)
        ld a,h
        or l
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
        and 7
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
        ld a,(p_hard)
        add a,l
        ld l,a
        ld a,SFX_HURT
        call sfx
        ld a,(life)
        sub l
        jr z,.dead
        jr c,.dead
        ld (life),a
        ld a,(arena)                    ; updates are shorter there
        or a
        ld a,20
        jr z,$+4
        ld a,32
        ld (inv),a
        jp redraw
.dead:  xor a
        ld (life),a
        ld a,5
        ld (flash),a
        ld (twint),a
        ld hl,lives
        dec (hl)
        ld a,3
        ld (finev),a
        inc a
        ld (inv),a                      ; seen, and safe
        ld a,FALLING
        ld (fin),a
        push ix
        call clear_shots
        pop ix
        jp redraw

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
        ld a,(ix+0)
        cp T_BOSS
        jp z,boss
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
; a step of a trooper: a solid tile turns him, unless he came out of one
stepw:  ld l,(ix+2)                     ; where it was, to be taken back as B, C
        ld h,(ix+1)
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
        cp K_SOUL
        jp z,.soul
        dec (ix+4)
        jp z,.die
        cp K_FX
        jp z,.fx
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
.soul:  dec (ix+4)                      ; a soul drifts to the light of the wizard
        jp z,.die
        ld a,(ix+4)
        and 3
        jr nz,.sf
        ld b,(ix+1)
        ld c,(ix+2)
        call aim
        ld hl,(a_vx)
        ld (ix+8),l
        ld (ix+9),h
        ld hl,(a_vy)
        ld (ix+10),l
        ld (ix+11),h
.sf:    call .fly
        ld a,(ix+2)
        cp 32+WH
        jp nc,.die
        ld a,(objs+1)
        sub (ix+1)
        add a,11
        cp 21
        jp nc,.col
        ld a,(objs+2)
        sub (ix+2)
        add a,15
        cp 23
        jp nc,.col
        ld a,SFX_SOUL
        call sfx
        call soul_in
.fd:    ld a,(glow)
        add a,3
        cp GLOW
        jr c,$+4
        ld a,GLOW
        ld (glow),a
        call halo_size
        call redraw
        jp .die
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
        jp falls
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
.fx:    ld a,(ix+15)
        cp C_BLAST
        jp z,blast
.col:   ld a,(ix+15)
        ld bc,$0202
        jp paint
; the shot IX ends in a burst
burst:  ld a,(ix+0)
        cp T_BOLT
        ld a,8
        jr nz,$+4
        ld a,3                          ; the wizard needs the slot soon
        ld (ix+4),a
        ld (ix+0),T_PUFF
        ld (ix+12),K_FX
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
        ld c,a
        ld a,b
        ld (.b+1),a
        dec hl
        ld a,(hl)
        inc hl
        cp T_BOSS
        ld a,c
        jr nz,.troop
        sub (hl)
        push hl
        ld hl,b_hit
        cp (hl)
        pop hl
        jr nc,.next
        inc hl
        ld a,(ix+2)
        sub (hl)
        dec hl
        cp 40
        jr nc,.next
        ld a,(ix+0)
        cp T_FLAME
        ld a,1
        jr nz,$+4
        ld a,2
        call bossdmg
        ld a,$10
        call points_q
        jp burst
.troop:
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
; the best score is at least this one; Z: this is the best
best:   ld hl,score
        ld de,high_score
        ld b,3
.c:     ld a,(de)
        cp (hl)
        jr c,.new
        ret nz
        inc hl
        inc de
        djnz .c
        ret
.new:   ld hl,score
        ld de,high_score
        ld bc,3
        ldir
        xor a
        ret
; a frame of the page of a stage: one in four the two bars fill a little, on the screen 5
fill:   halt
        ld a,c
        and 3
        ret nz
        push bc
        push de
        ld hl,life
        ld a,(hl)
        cp LIFE
        jr nc,$+3
        inc (hl)
        ld hl,glow
        ld a,(hl)
        cp GLOW
        jr nc,$+3
        inc (hl)
        xor a
        ld (arena),a                    ; (no bar of a boss)
        ld hl,port
        set 3,(hl)
        push hl
        call hud.bars
        pop hl
        res 3,(hl)
        pop de
        pop bc
        ret
points: call points_q                   ; A more, in BCD
        jp redraw
points_q: ld hl,score+2                 ; the panel will show it with the next change;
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
        ld hl,hudd                      ; but if only one of the two screens has the last one,
        ld a,(hl)                       ; both again: they would show each its own by turns
        or a
        ret z
        ld (hl),2
        ret

; The stack may be reading a graphic (BLIT): the return address has just been
; written over the word it read last, which BC still holds. Pushing BC puts it
; back; with the ordinary stack it does no harm.
isr:    ld (.hl),hl
        pop hl
        ld (.ret),hl
        push bc
        ld (.sp),sp
        ld sp,isr_stack
        push af
        push de
        push ix
        ld hl,(frames)
        inc hl
        ld (frames),hl
        call music_frame
        pop ix
        pop de
        pop af
.sp equ $+1
        ld sp,0
        pop bc
.hl equ $+1
        ld hl,0
        ei
.ret equ $+1
        jp 0
        ds 36
isr_stack:
back:   ld a,(port)
        and 8
        ld a,$C0
        ret z
        ld a,$40
        ret

; --- sprites on the ring ------------------------------------------------------------------------
draw_all:
        call boss_draw                  ; the first: it wipes what is under it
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
        cp T_BOSS+1
        jr z,.nb
        ld a,(ix+12)
        ld (hcut),a
        push ix
        call draw
        pop ix
.nb:
        pop hl
        ld de,-16
        add hl,de
        pop bc
        djnz .o
        xor a
        ld (hcut),a
.wiz:
        ld a,(twint)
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
        ld ix,objs
        ld a,(inv)
        and 2
        ld a,$47
        ld bc,$0302
        call z,paint
        ld hl,shots
        ld b,NSHOT
.s:     ld a,(hl)
        inc a
        jr z,.free
        push bc
        push hl
        push hl
        pop ix
        call draw
        pop hl
        pop bc
.free:  ld de,16
        add hl,de
        djnz .s
        ld ix,drake
        ld a,(ix+2)
        or a
        call nz,draw
; the rectangles drawn stay with this screen, to be cleaned two updates later
        ld hl,(rnewp)
        ld (hl),255
        ret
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
        ld (.bank),a
        call page
        inc l
        ld a,(hcut)
        or a
        jr nz,$+3
        ld a,(hl)
        ld (.h),a
        inc l
        ld e,(hl)
        inc l
        ld d,(hl)
        ld (.tab),de
        inc l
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
.tab equ $+1
        ld hl,0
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
        ld a,b                          ; screen address of the line B
        rrca
        rrca
        rrca
        and $18
        ld h,a
        ld a,b
        and 7
        or h
        ld h,a
        ld a,b
        add a,a
        add a,a
        and $E0
        ld l,a
        ld a,(ix+1)
        rrca
        rrca
        rrca
        and 31
        or l
        ld l,a
        call back
        or h
        ld h,a
        rla                             ; the screen of bank 5: the graphic can be read in place
        jr c,.far
        ld a,c
        cp 48                           ; only the boss is so tall
        jp nz,blit
        jp compose
.far:
.bank equ $+1
        ld a,0
        cp 7                            ; and so can those that share the bank of the other
        jp z,blit

; the screen of bank 7 hides the graphic: it goes first to BUFFER
        push hl
        ld a,(wid)
        ld b,a
        ld h,0
        ld l,h
        push de
        ld d,h
        ld a,c
        add a,a
        ld e,a
.mul:   add hl,de
        djnz .mul
        pop de
        ld a,c
        ld (.rows),a
        ld b,h                          ; BC = bytes, a row of 32 LDI entered at its place
        ld c,l
        xor a
        sub l
        and 31
        add a,a
        ld (.in+1),a
        ex de,hl
        ld de,buffer
.in:    jr $+2
.ldi:   DUP 32
        ldi
        EDUP
        jp pe,.ldi
        ld a,7
        call page
        ld de,buffer
        pop hl
.rows equ $+1
        ld c,0
        ld a,c
        cp 48
        jp z,compose

; the graphic DE, C rows, WID bytes wide, at the screen address HL
blit:   ld (.sp),sp
        ld a,h                          ; rows to the next line of cells, and the rest
        cpl
        and 7
        inc a
        ld b,a
        ld a,c
        sub b
        jr nc,.rest
        ld b,c
        xor a
.rest:  ld ixl,a
        ld a,b
        dec de
        dec de
        ex de,hl
        di
        ld sp,hl                        ; the word before, so that BC always holds the last one
        pop bc
        ei
        ex de,hl
        ld e,a
        ld d,l
        ld a,(wid)
        cp 3
        jr c,.w2
        jp z,.w3
        cp 7
        jp z,.w7
        jp .w4
        MACRO BYTES n
        DUP n-1
        pop bc
        ld a,(hl)
        and c
        or b
        ld (hl),a
        inc l
        EDUP
        pop bc
        ld a,(hl)
        and c
        or b
        ld (hl),a
        ENDM
        MACRO WIDTH n                   ; E rows of this line of cells, IXL those after it
.loop:  BYTES n
        ld l,d
        inc h
        dec e
        jp nz,.loop
        ld a,ixl
        or a
        jp z,blit.end
        ld e,8
        sub e
        jr nc,.more
        add a,e
        ld e,a
        xor a
.more:  ld ixl,a
        ld a,l
        add a,32
        ld l,a
        ld d,a
        jr c,.loop
        ld a,h
        sub 8
        ld h,a
        jp .loop
        ENDM
.w2:    WIDTH 2
.w3:    WIDTH 3
.w4:    WIDTH 4
.w7:    WIDTH 7
.end:
.sp equ $+1
        ld sp,0
        ret

; the boss, 48 rows, at the screen address HL: background, mask and drawing in one go, so
; that nobody has to clean under it (BOSS_EDGES). It is the first thing drawn.
compose: ld (.sp),sp
        ld (.scr),hl
        ld a,(objs+16+2)                ; ring line
        sub 32
        ld hl,top
        add a,(hl)
        jr c,.wr
        cp WH
        jr c,.nw
.wr:    sub WH
.nw:    ld c,a
        call crow_addr
        ld a,(objs+16+1)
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
        sub c
        ld ixh,a                        ; rows before the ring wraps
        ld ixl,48
        ex de,hl                        ; DE = ring
        dec hl
        dec hl
        ld a,(wid)
        ld (.w1),a
        ld (.w2),a
        cp 9
        di
        ld sp,hl                        ; as in BLIT: BC always holds the last word read
        pop bc
        ei
.scr equ $+1
        ld hl,0
        jr nz,.seven
        ld a,low .nine
        ld (.go+1),a
        ld a,high .nine
        ld (.go+2),a
        jp .nine
.seven: ld a,low .sev
        ld (.go+1),a
        ld a,high .sev
        ld (.go+2),a
        jp .sev
        MACRO MIX
        pop bc
        ld a,(de)
        and c
        or b
        ld (hl),a
        inc e
        inc l
        ENDM
.nine:  MIX
        MIX
.sev:   DUP 7
        MIX
        EDUP
        dec ixl
        jr z,.end
        ld a,e                          ; next line of the ring
.w1 equ $+1
        sub 0
        add a,32
        ld e,a
        jr nc,$+3
        inc d
        dec ixh
        jr nz,.same
        ld d,high ring
.col equ $+1
        ld e,0
.same:  ld a,l
.w2 equ $+1
        sub 0
        ld l,a
        inc h
        ld a,h
        and 7
.go:    jp nz,.sev
        ld a,l
        add a,32
        ld l,a
        jr c,.jump
        ld a,h
        sub 8
        ld h,a
.jump:  ld a,1
        or a
        jr .go
.end:
.sp equ $+1
        ld sp,0
        ret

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
        ld bc,(cam)                     ; CAM is even: both rows are of the same tiles
        ld a,c
        and 14
        add a,a
        add a,low tiles
        ld (.sub),a
        ld a,high tiles
        adc a,0
        ld (.sub+1),a
        call map_row
        push hl
        exx
        pop hl                          ; HL' the map
        exx
        ld ixl,16
.t:     exx
        ld a,(hl)
        inc l
        exx
        rrca                            ; the tile * 32
        rrca
        rrca
        ld l,a
        and 31
        ld h,a
        xor l
        ld l,a
.sub equ $+1
        ld bc,0
        add hl,bc
        ldi
        ldi
        ld a,e                          ; the row under this one, in the same page
        add a,30
        ld e,a
        ldi
        ldi
        ld a,e
        sub 32
        ld e,a
        dec ixl
        jp nz,.t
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
; Lines of 32 LDI. The last one takes DE to the next line of cells, and in the last row of a third of the
; screen into D as well: there the INC D between two lines are made NOP.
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
        cp $E0
        jr nz,.fast
        xor a
        call .patch
        ld a,e
.fast:  DUP 7
        DUP 32
        ldi
        EDUP
        ld e,a
        inc d
        EDUP
        DUP 32
        ldi
        EDUP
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
.third: ld a,$14                        ; INC D
        call .patch
        dec ixl
        jp nz,.cell
        ret
.patch: ld (.fast+65),a
        ld (.fast+65+66),a
        ld (.fast+65+66*2),a
        ld (.fast+65+66*3),a
        ld (.fast+65+66*4),a
        ld (.fast+65+66*5),a
        ld (.fast+65+66*6),a
        ret
.slow:  ld a,8
.sl:    ex af,af'
        push de
        call ldi32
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
        ld a,e
        cp $E0
        jr z,$+3
        dec d
        jp .next


; --- the whole window if it scrolled since this screen was drawn, else what the sprites covered ---
show_window:
        ld hl,rl5                       ; its old list is read here, then the new one goes over it
        ld de,stamp5
        ld a,(port)
        and 8
        jr nz,$+8
        ld hl,rl7
        ld de,stamp7
        ld (rnewp),hl
        ld a,(de)
        ld c,a
        ld a,(cam)
        ld (de),a
        cp c
        jp nz,copy_window
        ld a,(objs+16)                  ; the boss paints its own background
        cp T_BOSS
        jr nz,.list
        inc hl
        ld a,(hl)
        dec hl
        cp 48
        jr nz,.list
        push hl
        call boss_edges
        pop hl
        ld de,4
        add hl,de
.list:  call copy_list
        ld hl,tleft                     ; a tile that changed: both screens copy it
        ld a,(hl)
        or a
        ret z
        dec (hl)
        ld hl,trect
        jp copy_list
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
        ld a,d
        cp 2
        jr nz,.any
        ld a,(top)
        add a,b
        jr c,.any
        add a,c
        jr c,.any
        cp WH+1
        jr nc,.any                      ; (the ring wraps inside)
        sub c
        call crow_addr
        ld d,high ring
        add hl,de                       ; (the ring begins a page)
        ld a,b                          ; screen address
        rrca
        rrca
        rrca
        and $18
        ld d,a
        ld a,b
        and 7
        or d
        ld d,a
        call back
        or d
        ld d,a
        ld a,b
        add a,a
        add a,a
        and $E0
        or e
        ld e,a
        ld a,c
        ld bc,31
        ld ixl,a
.two:   ld a,(hl)
        ld (de),a
        inc l
        inc e
        ld a,(hl)
        ld (de),a
        dec e
        add hl,bc
        inc d
        ld a,d
        and 7
        jr z,.next
        dec ixl
        jp nz,.two
        ret
.next:  ld a,e
        add a,32
        ld e,a
        jr c,.ok2
        ld a,d
        sub 8
        ld d,a
.ok2:   dec ixl
        jp nz,.two
        ret
.any:   ld a,32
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
        jr nc,$+3
        xor a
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
        ld a,0
        jr z,$+4
        inc d
        inc a
        ld (busy),a
        ld (hl),e
        inc hl
        ld a,(hl)
        ld (.ox),a
        ld (hl),c
        inc hl
        ld a,(hl)
        ld (.oy),a
        ld (hl),b
        ld a,d
        or a
        jr z,.box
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
        jp .halo
.box:   ld a,(.ox)                      ; the light has moved: undo the old one
        cp c
        jr nz,.mv
        ld a,(.oy)
        cp b
        jr z,.cells
.mv:
.oy equ $+1
        ld a,0
        sub 5
        jr nc,$+3
        xor a
        ld c,a                          ; rows C to OY + 5
        ld a,(.oy)
        add a,6
        cp WROWS
        jr c,$+4
        ld a,WROWS
        sub c
        ld b,a
.ox equ $+1
        ld a,0
        sub 6
        jr nc,$+3
        xor a
        ld e,a
        ld (acol),a
        ld a,(.ox)
        add a,7
        cp 32
        jr c,$+4
        ld a,32
        sub e
        ld ixl,a
        ld a,c
        call crow_addr
        ld d,0
        add hl,de
        call back
        add a,$18
        add a,h
        ld h,a
        ex de,hl
        call .undo
.cells: call alist                      ; undo the cells of this screen
.u:     ld a,(hl)
        inc a
        jr z,.halo
        call acell
        call .undo
        jr .u
.undo:  push hl                         ; the B rows of IXL cells at DE, from the dim ring
        ld a,c
        call dimrow
        ld a,32
        sub ixl
        ld (.gap+1),a
.ur:    push bc
        ld b,0
        ld c,ixl
        ldir
.gap:   ld c,0
        add hl,bc
        ex de,hl
        add hl,bc
        ex de,hl
        ld a,h                          ; past the end of the ring of colours
        cp high (cdim+WROWS*32)
        jr c,.uw
        jr nz,.uo
        ld a,l
        cp low (cdim+WROWS*32)
        jr c,.uw
.uo:    ld bc,-WROWS*32
        add hl,bc
.uw:    pop bc
        djnz .ur
        pop hl
        ret
.halo:  ld a,(wyc)                      ; eleven rows, those in the window
        ld c,0
        sub 5
        jr nc,.hin
        neg
        ld c,a
        xor a
.hin:   ld b,a
        ld a,11
        sub c
        ld e,a
        ld a,WROWS
        sub b
        cp e
        jr c,$+3
        ld a,e
        ld ixl,a
        ld hl,(halop)
        ld e,b
        ld b,0
        add hl,bc
        push hl
        ld a,e
        push af
        call crow_addr
        call back
        add a,$18
        add a,h
        ld h,a
        pop af
        push hl
        ld de,clit-cdim
        call dimrow0
        pop de                          ; HL the lit row, DE that of the screen, both at column 0
        exx
        pop hl                          ; HL' the widths, D' the column of the light
        ld a,(wxc)
        ld d,a
.h:     ld a,(hl)
        inc hl
        inc a
        jr z,.skip
        ld b,a
        ld a,d
        inc a
        sub b
        jr nc,$+3
        xor a
        ld e,a                          ; from the column E
        ld a,d
        add a,b
        cp 33
        jr c,$+4
        ld a,32
        sub e
        ex af,af'                       ; so many
        ld a,e
        exx
        push hl
        push de
        ld c,a
        or l
        ld l,a
        ld a,c
        or e
        ld e,a
        ex af,af'
        ld c,a
        ld b,0
        ldir
        pop de
        pop hl
        jr .adv
.skip:  exx
.adv:   ld bc,32
        add hl,bc
        ex de,hl
        add hl,bc
        ex de,hl
        ld a,l
        cp low (clit+WROWS*32)
        jr nz,.nw
        ld a,h
        cp high (clit+WROWS*32)
        jr nz,.nw
        ld hl,clit
.nw:    exx
        dec ixl
        jp nz,.h
        ASSERT !(cdim & 31)
        ld hl,(anewp)                   ; paint the new cells
        ld (hl),255
        ld hl,(apn)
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
.done:  ld hl,ap5                       ; the new list is now that of this screen, and the old one is free
        ld a,(port)
        and 8
        jr nz,$+5
        ld hl,ap7
        ld de,(apn)
        ld c,(hl)
        ld (hl),e
        inc hl
        ld b,(hl)
        ld (hl),d
        ld (apn),bc
        ret
.rows:  ld ixl,a
.rw:    DUP 32
        ldi
        EDUP
        dec ixl
        jp nz,.rw
        ret
alist:  ld hl,(ap5)
        ld a,(port)
        and 8
        ret nz
        ld hl,(ap7)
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
dimrow0: ld hl,ctop                     ; the same, DE = column + offset from CDIM
        add a,(hl)
        cp WROWS
        jr c,$+4
        sub WROWS
        call crow_addr
        add hl,de
        push de
        ld de,cdim
        add hl,de
        pop de
        ret
acol:   db 0
wxc:    db 0
wyc:    db 0
busy:   db 0
wid:    db 0
rnewp:  dw 0
anewp:  dw 0
ap5:    dw al5
ap7:    dw al7
apn:    dw anew
al5:    db 255
        ds 5*NCELL
al7:    db 255
        ds 5*NCELL
anew:   ds 5*NCELL+1
shots:  ds 16*NSHOT
        include "sprites.inc"           ; ftab: 24 graphics a type
        ALIGN 16
types:  include "types.inc"
        ALIGN 256
tilecol: incbin "tilecol.bin",0,96
objs:   ds 16*7                         ; the wizard, then the enemies
        ds 48
cdim:   ds WROWS*32
clit:   ds WROWS*32
        dw 0
buffer: ds 2*9*48
        ALIGN 256
ring:   ds 32*WH

; --- the last of the attacks, here for want of room -----------------------------------------
; the mage IX throws a fireball, twice as fast as the flames of a boss
fireball:
        ld a,T_FLAME
        call aimed
        ret c
        sla (iy+8)
        rl (iy+9)
        sla (iy+10)
        rl (iy+11)
        ret
; the boulder IX lands
falls:
        ld a,(objs+1)                   ; how far from him, the larger of both ways
        add a,2
        sub (ix+1)
        jr nc,$+4
        neg
        ld e,a
        ld a,(objs+2)
        add a,5
        sub (ix+2)
        jr nc,$+4
        neg
        cp e
        jr nc,$+3
        ld a,e
        cp 13
        ld e,BLOW*2+1                   ; on him (P_HARD, 1 where there are boulders, comes on top)
        jr c,.hit
        cp 25                           ; on a tile next to his: half
        jr nc,.bst
        ld e,BLOW
.hit:   ld a,e
        call hurt
.bst:   ld a,SFX_BLAST
        call sfx
        call burst
        ld (ix+15),C_BLAST
        push ix
        ld hl,.foe                      ; his own troops, as near as that, fall too
        call foes
        pop ix
        ret
.foe:   ld a,(iy+0)
        cp T_BOSS
        ret z
        ld a,(iy+1)
        add a,2
        sub (ix+1)
        jr nc,$+4
        neg
        cp 25
        ret nc
        ld a,(iy+2)
        sub (ix+2)
        add a,5+24
        cp 49
        ret nc
        jp slay
; what is left of it, for a moment: its tile and the eight around it
blast:
        ld b,(ix+1)
        ld c,(ix+2)
        push bc
        ld a,b
        sub 16
        jr nc,$+3
        xor a
        ld (ix+1),a
        ld a,c
        sub 16
        cp 32
        jr nc,$+4
        ld a,32
        ld (ix+2),a
        bit 0,(ix+4)
        ld a,C_BLAST
        jr z,$+4
        ld a,$56
        ld bc,$0606
        call paint
        pop bc
        ld (ix+1),b
        ld (ix+2),c
        ret
ldi32:  DUP 32
        ldi
        EDUP
        ret
m_log:                                  ; free, up to $BD00
rl5     equ $BD00                       ; under the jump of the interrupt; set as a stage begins
        ASSERT rl5+4*NRECT+1 <= $BDBD
rl7     equ $BF01                       ; over the table of the interrupt, under the stack
        ASSERT rl7+4*NRECT+1 <= $BF80
        ASSERT $ <= $BD00
        DISPLAY "end of the buffer: ",buffer+864
        DISPLAY "free in bank 2: ",/D,$BD00-$,", before the ring ",/D,ring-buffer-864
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
        include "front.inc"
        org FRONT
        include "front.asm"
        PAGE 6
        org $C000
        incbin "bank6.bin"
        PAGE 7
        org $C000
        incbin "panel.scr"              ; its first picture: it goes to the screen 5 as the game begins
        org $DB00
        incbin "bank7.bin"
        PAGE 0
        SAVESNA SNAFILE,start
