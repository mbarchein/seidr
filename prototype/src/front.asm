; =============================================================================
; What is not played: title, stages, ends. It runs in bank 4 and draws on the
; screen of bank 5, the only one it can see; rows 22 and 23 are the panel.
; =============================================================================
f_load: call f_song
.w:     ld hl,seed                      ; until any key is pressed
        inc (hl)
        halt
        xor a
        in a,($FE)
        cpl
        and 31
        jr z,.w
        ret
f_song: ld a,25
        call f_tune
        jp play
f_title: call f_song
f_logo: call f_clear                    ; (the music goes on from the loading screen)
        ld a,16                         ; the logo, and the texts
        ld b,128
        call f_image
        call page_text
f_key:  ld hl,seed                      ; until space, 1 or 2 is pressed anew
        inc (hl)
        halt
        call f_go
        jr c,f_key
.r:     ld hl,seed
        inc (hl)
        halt
        call f_go
        jr nc,.r
        ret
f_space: ld a,$7F                       ; carry: pressed
        in a,($FE)
        cpl
        rra
        ret
; the tune of the blob A; HL = its first song
f_tune: push af
        call music_off
        pop af
        ld de,TUNE
        push de
        call blob_at
        pop hl
        ret
f_over: call f_clear
        ld a,28                         ; the wizard on the ground, and the text
        ld b,80
        call f_image
        jr f_end.text
f_end:  call f_clear                    ; the music of the crown goes on
        ld a,16
        call blob
        ld hl,x_end
        call page_text
        ld b,60
        call f_wait
        ld bc,700                       ; fifteen seconds in all, or until space is pressed
.t:     halt
        call f_space
        jr c,.pic
        dec bc
        ld a,b
        or c
        jr nz,.t
.pic:   call f_clear                    ; and the wizard before the dawn, with the same music
        ld a,29
        ld b,152
        call f_image
.text:  call page_text
        ld b,60
        call f_wait
        jr f_key
; the packed picture A, B lines, at the top of the screen: by columns, then its colours; HL what follows
f_image: push bc
        call blob
        pop bc
        ld hl,ring
        ld de,$4000
.col:   push bc
        push de
.row:   ld a,(hl)
        ld (de),a
        inc hl
        inc d
        ld a,d
        and 7
        jr nz,.nx
        ld a,e
        add a,32
        ld e,a
        jr c,.nx
        ld a,d
        sub 8
        ld d,a
.nx:    djnz .row
        pop de
        pop bc
        inc e
        bit 5,e
        jr z,.col
        push hl
        ld l,b
        ld h,0
        add hl,hl
        add hl,hl
        ld b,h
        ld c,l
        pop hl
        ld de,$5800
        ldir
        ret
f_wait: halt
        djnz f_wait
        ret

; the stage STAGE: its page, while it is unpacked
f_stage: call f_clear
        ld a,(stage)
        add a,17
        call f_tune
        call play
        ld a,(stage)                    ; map, guards, colours, texts, tiles
        ld de,map
        call blob_at
        ld hl,p_page
        call page_text
        ld hl,p_tcol
        ld de,tilecol
        call .thirteen
        ld de,tilecol+32
        call .thirteen
        ld de,tilecol+64
        call .thirteen
        ld a,(stage)
        add a,8
        ld de,ring+2816
        call blob_at
        call f_shift
        ld hl,$50C0+14                  ; its name in the panel
        call f_wipe
        ld hl,p_name
        call page_text
        ld a,(quick)
        or a
        ret nz
        ld bc,400                       ; eight seconds, or until space is pressed anew
        ld e,0
.w:     call fill
        call f_space
        jr c,.pr
        ld e,1
        jr .n
.pr:    bit 0,e
        ret nz
.n:     dec bc
        ld a,b
        or c
        jr nz,.w
        ret
.thirteen: ld bc,13
        ldir
        ret
; the name of the boss instead of that of the stage
f_boss: ld hl,$50C0+18
        call f_wipe
        ld hl,$5AC0+24                  ; and the colour of its bar
        ld b,8
.b:     ld (hl),$43
        inc hl
        djnz .b
        ld hl,p_foe
        jp page_text
f_wipe: ld b,8                          ; from HL to the end of the row
.l:     push hl
.c:     ld (hl),0
        inc l
        ld a,l
        and 31
        jr nz,.c
        pop hl
        inc h
        djnz .l
        ret


; the stage has just been unpacked: the wizard at its foot
f_init: ld hl,walk4                     ; the wizard's own frames again
        call f_pose
        ld hl,vars
        ld de,vars+1
        ld bc,vars_end-vars-1
        ld (hl),0
        ldir
        ld a,2
        ld (hudd),a
        ld a,3
        ld (rate),a
        ld a,8
        ld (eslots),a
        ld a,LIFE
        ld (life),a
        ld a,GLOW
        ld (glow),a
        ld a,1
        ld (gtick),a
        ld a,40
        ld (inv),a
        ld a,255
        ld (akey5),a
        ld (akey7),a
        ld (rl5),a
        ld (rl7),a
        ld (al5),a                      ; the three lists
        ld (al7),a
        ld (anew),a
        ld (trect),a
        ld a,(p_roam)
        add a,2
        ld (nspr),a
        ld hl,cdim
        ld (csrc),hl
        ld hl,(warp)
        ld (cam),hl
        ld b,WH/2+4
.f:     push bc
        call scroll_step
        pop bc
        djnz .f
        ld a,(cam)
        inc a                           ; (CAM is even: never equal at first)
        ld (stamp5),a
        ld (stamp7),a
        ld hl,shots
        ld b,NSHOT
        ld de,16
        call vacate
        ld hl,objs
        ld b,7
        call vacate
        ld hl,wizard0
        ld de,objs
        ld bc,16
        ldir
        ld ix,objs+48
        ld a,(p_roam)
        ld b,a
.e:     push bc
        call respawn
        pop bc
        ld a,b
        add a,a
        add a,a
        add a,a
        add a,a
        add a,a
        ld (ix+2),a
        ld de,16
        add ix,de
        djnz .e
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
        and MAPROWS-1
        ld e,a
        ld a,c
        add a,16
        ld c,a
        ld a,e
        djnz .g
        ret
wizard0: db 0,122,32+130,0,1,0,0,240,0,0,0,0,0,0,0,0
boss0:  db T_BOSS,104,40,2,14,0,0,200,40,0,0,0,0,0,0,0
; the top of the level: the boss
f_enter: ld a,2                         ; nothing scrolls here: 25 updates a second
        ld (rate),a
        ld a,1
        ld (arena),a
        ld a,11
        ld (eslots),a
        ld a,3
        ld (nspr),a
        ld a,BOSSHP
        ld (bosshp),a
        ld a,30
        ld (inv),a
        ld a,5
        ld (flash),a
        ld a,2
        ld (hudd),a
        call clear_shots
        ld hl,objs+16
        ld b,6
        call vacate
        ld ix,objs+32
        call respawn
        ld ix,objs+48
        call respawn
        ld hl,boss0
        ld de,objs+16
        ld bc,16
        ldir
        ld a,(b_lim)
        ld (objs+16+7),a
        ld a,(stage)
        add a,a
        ld e,a
        ld d,0
        ld hl,scripts
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld (b_script),hl
        ld (bptr),hl
        ld a,(b_w)                      ; in pixels
        add a,a
        add a,a
        add a,a
        ld (b_w8),a
        sub 12
        ld (b_hit),a
        ld a,(b_w)
        add a,a
        add a,a
        sub 8
        ld (b_src),a
        jp f_boss

; --- the boss is dead: FIN 1, his souls go to the wizard; 2, his gesture; 3, he walks away -------
f_win:  ld a,4                          ; nothing hurts him, and he does not flicker
        ld (inv),a
        ld (gtick),a                    ; nor does his light go down
        ld ix,objs
        ld a,(fin)
        dec a
        jr z,.souls
        dec a
        jr z,.pose
        dec a
        jr z,.walk
        dec a
        jp f_crown
.walk:  inc (ix+5)
        ld a,(ix+1)                     ; clear of the walls of both sides
        cp 32
        jr nc,$+5
        inc (ix+1)
        cp 32
        jr nc,$+5
        inc (ix+1)
        cp 209
        jr c,.up
        dec (ix+1)
        dec (ix+1)
.up:    ld a,(ix+2)
        sub 2
        ld (ix+2),a
        cp 17
        ret nc
        xor a                           ; out of the screen
        ld (fin),a
        inc a
        ld (event),a
        ret
.pose:  ld a,(tick)
        rra
        ret c
        inc (ix+5)
        ld hl,wint
        dec (hl)
        ret nz
        ld (ix+3),0
        ld a,3
        ld (fin),a
        ret
.souls: ld (ix+3),4
        ld (ix+5),0
        ld a,(ix+1)                     ; the pose has only the first of the four shifts
        and 6
        jr z,.al
        dec (ix+1)
        dec (ix+1)
.al:    ld hl,(objs+1)
        ld (tgx),hl
        ld a,(wleft)
        or a
        ld c,a
        jr z,.home
        ld a,(tick)                     ; the body bursts, and gives up a soul an update, if there is room
        and 3
        jr nz,.nb
        ld a,SFX_BLAST
        call sfx
        call f_spot
        ld a,T_PUFF
        call still
.nb:    call rnd
        call heading
        call f_spot
        ld a,T_SOUL
        ld (s_type),a
        call launch
        ld hl,wleft
        jr c,.home
        dec (hl)
.home:  ld ix,shots+16*NBOLT
        ld bc,(NSHOT-NBOLT)*256          ; C: how many there are
.s:     ld a,(ix+0)
        cp T_SOUL
        jr nz,.n
        inc c
        ld (ix+4),3                     ; it neither fades nor steers on its own
        ld a,(ix+5)
        cp 10
        jr c,.n                         ; first it flies away from the body
        push bc
        ld b,(ix+1)
        ld c,(ix+2)
        call aim
        ld hl,(a_vx)
        add hl,hl
        add hl,hl
        ld (ix+8),l
        ld (ix+9),h
        ld hl,(a_vy)
        add hl,hl
        add hl,hl
        ld (ix+10),l
        ld (ix+11),h
        pop bc
.n:     ld de,16
        add ix,de
        djnz .s
        ld a,(wleft)
        or c
        ret nz
        ld a,(stage)                    ; all gathered
        cp 7
        ld a,4
        jr z,.fin
.all:   ld a,2
.fin:   ld (fin),a
        cp 4
        ret z
        ld a,24
        ld (wint),a
        ld a,8
        ld (flash),a
        ld a,SFX_PICK
        call sfx
        ld hl,pose
        jp f_pose

; --- the emperor is dead: his crown. The clock of the music (FRAMES, 0 at its first note) leads it
; all, so that what is seen falls on the bars of the song "end" of tools/music.py. FIN: 4 the crown
; comes, 5 he looks at it, 6 goes under it, 7 up to it, 8 it calls him, 9 he refuses and steps back,
; 10 stands, 11 breaks it, 12 it bursts; then his gesture, as with the others
CROWN   equ 8                           ; the tile of the water, which this arena has not
CROWNAT equ map+3*16+7                  ; x 112 to 127, y 80 to 95
C_BACK  equ 640
C_FIRE  equ 1034                        ; a shot flies 22 frames: it hits on the beat
f_crown: or a                           ; A = FIN - 4
        jp z,.appear
        ld c,a
        ld b,0
        ld hl,c_cues-2
        add hl,bc
        add hl,bc
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld hl,(frames)
        push hl
        or a
        sbc hl,de
        pop hl                          ; HL = the clock
        jr nc,.cue
        ld a,c
        cp 2
        jr z,.under
        cp 3
        jr z,.near
        cp 4
        jr z,.call
        cp 5
        jr z,.back
        cp 7
        jp z,.fire
        ret
; the end of the state C
.cue:   ld hl,fin
        inc (hl)
        ld a,c
        cp 4
        jr z,.refuse
        cp 7
        jp z,.break
        cp 8
        ret nz
        ld (ix+3),4
        ld (ix+5),0
        call f_win.all
        ld a,36                         ; a bar
        ld (wint),a
        ret
.refuse: ld a,SFX_HURT
.hit:   ld hl,flash
        ld (hl),5
        jp sfx
.under: ld c,128                        ; below it, whichever way he comes from
.at:    ld a,(ix+2)
        ld de,$0004
        call c_walk
        ret nz
        ld a,(ix+1)
        ld c,112
        ld de,$0602
        call c_walk
        ret nz
        ld (ix+3),0
        ret
.near:  ld a,l                          ; slowly: 32 lines in 128 frames
        rrca
        rrca
        and 30
        ld c,a
        ld a,126
        sub c
        ld c,a
        jr .at
.call:  ld a,l                          ; its voice, on each beat of the heart
        and 63
        cp 2
        ld a,SFX_SOUL
        jp c,sfx
        ret
.back:  ld de,C_BACK                    ; a step, four lines, on each stroke of the drums; his eyes on it
        or a
        sbc hl,de
        ld a,l
        rrca
        rrca
        and 60
        add a,100
        cp (ix+2)
        ret z
        ret c
        inc (ix+5)
        inc (ix+2)
        inc (ix+2)
        ret
.appear: ld hl,cloudt                   ; the clouds of the poison go first
        ld a,(hl)
        or a
        jr z,.clear
        cp 11
        ret c
        ld (hl),10
        ret
.clear: ld a,(tleft)
        or a
        ret nz
        ld (f_t),a
        ld (wint),a
        ld hl,fin
        inc (hl)
        push ix
        call clear_shots
        ld a,$46                        ; it shines out of the light too
        ld (tilecol+CROWN),a
        ld (tilecol+32+CROWN),a
        ld hl,c_whole
        call c_draw
        ld bc,116*256+84
        ld a,T_PUFF
        call still
        ld a,27
        call f_tune
        call play
        pop ix
        ld a,SFX_BLAST
        jp .hit
.fire:  push hl
        push ix
        ld ix,shots
        ld b,NSHOT
.s:     ld a,(ix+0)
        inc a
        jr z,.n
        ld a,(ix+12)
        or a                            ; K_STRAIGHT
        jr nz,.n
        ld a,(ix+2)
        cp 92
        jr nc,.n
        push bc
        call burst
        ld a,SFX_BLAST
        call sfx
        ld a,2
        ld (flash),a
        ld hl,f_t
        inc (hl)
        ld a,(hl)
        cp 8
        ld hl,c_crack
        call z,c_draw
        pop bc
.n:     ld de,16
        add ix,de
        djnz .s
        pop ix
        pop hl
        ld de,C_FIRE                    ; WINT shots so far, one every 32 frames
        or a
        sbc hl,de
        ld b,5
.sh:    srl h
        rr l
        djnz .sh
        ld a,(wint)
        cp l
        jr z,$+3
        ret nc
        and 7
        ld e,a
        ld d,b
        ld hl,c_shots
        add hl,de
        ld a,(hl)
        ld (s_type),a
        ld a,b
        ld (a_idx),a
        ld h,b
        ld l,b
        ld (a_vx),hl
        ld (a_vy),hl
        ld b,(ix+1)
        inc b
        inc b
        ld a,(ix+2)
        sub 6
        ld c,a
        call launch
        ret c                           ; no room: again in the next update
        ld (iy+12),K_STRAIGHT
        ld (iy+4),60
        ld (iy+11),-6
        ld hl,wint
        inc (hl)
        ld a,SFX_BOLT
        jp sfx
.break: call clear_shots
        ld hl,CROWNAT
        ld a,4                          ; the carpet
        call set_tile
        ld b,11
.r:     push bc
        ld a,b
        add a,a
        add a,b
        call heading
        ld a,T_STAR
        bit 0,b
        jr z,$+4
        ld a,T_FLAME
        ld (s_type),a
        ld bc,116*256+84
        call launch
        pop bc
        djnz .r
        ld a,12
        ld (flash),a
        ld a,SFX_BLAST
        jp sfx
c_draw: ld de,tiles+CROWN*32
        ld bc,32
        ldir
        ld hl,CROWNAT
        ld a,CROWN
        jp set_tile
c_whole:
 db $00,$00,$01,$80,$03,$C0,$01,$80
 db $C7,$E3,$C5,$A3,$4D,$B2,$6F,$EE
 db $7E,$7E,$7C,$3E,$7E,$7E,$7F,$FE
 db $00,$00,$5B,$6C,$7F,$FE,$00,$00
c_crack:
 db $00,$00,$00,$80,$01,$C0,$02,$00
 db $C7,$63,$4D,$33,$69,$72,$76,$F6
 db $3D,$3E,$79,$9E,$7C,$BE,$7E,$FE
 db $00,$00,$59,$34,$7C,$7E,$00,$00

; --- the wizard falls: FIN counts down; four poses, his soul leaves, another one comes ----------
f_die:  ld a,(finev)
        cp 4
        jp z,f_last
        ld hl,fin
        ld a,(arena)                    ; updates are shorter there
        or a
        jr z,.d
        ld a,(tick)
        and 3
        jr z,.see
.d:     dec (hl)
        jp z,.back
        ld a,(hl)
        cp FALLING-1
        jr z,.first
        cp 38
        ld c,1
        jr z,.pose
        inc c
        cp 32
        jr z,.pose
        inc c
        cp 26
        jr z,.heap
        cp 8
        call z,.puff
.see:   ld a,(fin)
        cp 8
        ld a,4
        jr nc,$+4
        ld a,2                          ; nobody to be seen
        ld (inv),a
        ld a,(fin)
        cp 26
        ret nc
        ld iy,(f_soul)                  ; it rises
        ld a,(iy+0)
        cp T_SOUL
        ret nz
        ld a,(iy+2)
        sub 2
        ld (iy+2),a
        cp 24
        ret nc
        ld (iy+0),255
        ret
.first: ld a,(ix+1)                     ; the poses have only the first of the four shifts
        ld (f_x),a
        add a,4
        and $F8
        ld (ix+1),a
        ld (ix+3),4
        ld hl,halos                     ; his light goes out
        call .halo
        ld c,0
.pose:  ld l,c                          ; pose C in the three frames that look down
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld de,fall
        add hl,de
        ex de,hl
        ld hl,ftab+24
        ld b,3
.f:     ld (hl),e
        inc hl
        ld (hl),d
        inc hl
        djnz .f
        jr .see
.heap:  ld a,(lives)
        or a
        jr z,.last
        push bc
        call .at
        ld a,T_SOUL
        call still
        ld (iy+12),K_FX
        ld (iy+4),60
        ld (f_soul),iy
        ld a,SFX_BLAST
        call sfx
        pop bc
        jr .pose
.last:  xor a                           ; there is no other: F_LAST goes on
        ld (cloudt),a
        ld (drake+2),a
        ld (f_t),a
        inc a
        ld (f_own),a
        inc a
        ld (rate),a
        ld a,11
        ld (eslots),a
        ld a,4
        ld (finev),a
        push ix
        ld a,26
        call f_tune
        call play
        pop ix
        ld c,3
        jr .pose
.puff:  call .at
        ld a,T_PUFF
        jp still
.at:    ld b,(ix+1)
        inc b
        inc b
        ld a,(ix+2)
        add a,6
        ld c,a
        ret
.halo:  ld (halop),hl
        ld a,255
        ld (akey5),a
        ld (akey7),a
        ret
.back:  ld hl,(f_soul)
        ld a,(hl)
        cp T_SOUL
        jr nz,$+4
        ld (hl),255
        xor a
        ld (finev),a
        ld (snared),a
        ld (ix+3),a
        ld (ix+5),a
        ld a,LIFE                       ; another one, on the spot
        ld (life),a
        ld a,60
        ld (inv),a
        ld a,(f_x)
        ld (ix+1),a
        ld hl,walk4
        call f_pose
        ld a,(glow)
        cp GLOW/2
        jr nc,$+4
        ld a,GLOW/2
        ld (glow),a
        call halo_size
        jp redraw
; the last one is dead: his soul and all he had gathered leave the body and the screen, and
; the colours go out. F_T counts updates
f_last: ld a,4
        ld (inv),a
        ld a,255                        ; nobody else moves
        ld (frozen),a
        ld hl,f_t
        inc (hl)
        jr nz,$+3
        dec (hl)
        ld a,(hl)
        ld de,f_same
        cp 16
        jr z,.fade
        ld de,f_down
        cp 40
        jr z,.foes
        cp 64
        jr z,.fade
        cp 88
        jr z,.fade
        jr .free
.foes:  ld hl,objs+16
        ld b,6
.fo:    ld (hl),255
        ld a,16
        add a,l
        ld l,a
        djnz .fo
.fade:  ld hl,cdim                      ; both rings of colours
        ld bc,WROWS*64
.fc:    ld a,(hl)
        and 7
        add a,e
        push de
        ld e,a
        ld a,(de)
        pop de
        ld (hl),a
        inc hl
        dec bc
        ld a,b
        or c
        jr nz,.fc
        ld a,255
        ld (akey5),a
        ld (akey7),a
.free:  ld a,(souls)
        ld hl,f_own
        or (hl)
        jr z,.fly
        call rnd
        call heading
        ld hl,(a_vx)                    ; four points an update
        add hl,hl
        add hl,hl
        ld (a_vx),hl
        ld hl,(a_vy)
        add hl,hl
        add hl,hl
        ld (a_vy),hl
        call f_die.at
        ld a,T_SOUL
        ld (s_type),a
        call launch
        jr nc,.got
        ld a,T_BOLT                     ; the slots of his bolts serve too
        ld (s_type),a
        call launch
        jr c,.fly
.got:   ld (iy+0),T_SOUL
        ld (iy+3),0
        ld (iy+4),255
        ld (iy+5),0
        ld (iy+12),K_FX
        ld (iy+14),0
        ld (iy+15),$47
        ld hl,(a_vx)
        ld (iy+8),l
        ld (iy+9),h
        ld hl,(a_vy)
        ld (iy+10),l
        ld (iy+11),h
        ld a,(f_t)
        and 3
        ld a,SFX_SOUL
        call z,sfx
        ld hl,f_own                     ; his own is the first
        ld a,(hl)
        ld (hl),0
        or a
        jr nz,.fly
        ld hl,souls
        ld a,(hl)
        sub 1
        daa
        ld (hl),a
        call redraw
.fly:   ld ix,shots
        ld bc,NSHOT*256                 ; C: how many are still there
.s:     ld a,(ix+0)
        cp T_SOUL
        jr nz,.n
        call shot.fly
        ld a,(ix+1)
        cp 244
        jr nc,.out
        ld a,(ix+2)
        cp 24
        jr c,.out
        cp 32+WH-4
        jr nc,.out
        inc c
        jr .n
.out:   ld (ix+0),255
.n:     ld de,16
        add ix,de
        djnz .s
        ld a,(souls)
        or c
        ret nz
        ld a,(f_t)
        cp 125
        ret c
        xor a
        ld (fin),a
        ld (finev),a
        ld a,2
        ld (inv),a
        ld (event),a
        ret
f_t:    db 0
f_own:  db 0
f_soul: dw shots
f_x:    db 0

; --- what the tile under the feet does ----------------------------------------------------
; A tile, HL its place in the map, IX the wizard
f_special: cp SPIKES
        jr nz,.n1
        ld a,7
        jp hurt
.n1:    push af
        push hl
        xor a                           ; plain floor stays
        call set_tile
        ld a,SFX_PICK
        call sfx
        pop hl
        pop af
        cp PLATE
        jr z,.plate
        cp SNARE
        jr z,.snare
        cp BREAD
        jr z,.bread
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
.bread: ld a,8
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

; a step of the poison: CLOUDT 39 to 30 bring a cloud, 9 to 0 take it away. One tile at a
; time, when both screens have the last one
f_clouds: ld a,(tleft)
        or a
        ret nz
        ld hl,cloudt
        dec (hl)
        ld a,(hl)
        cp 30
        jr nc,.new
        cp 10
        jr c,.off
.m:     sub 10
        cp 10
        jr nc,.m
        call .entry
        ret z
        ex de,hl
        ld a,(hl)
        xor 1
        jp set_tile
.off:   call .entry
        ret z
        ld a,(hl)                       ; the ground that was there
        ex de,hl
        jp set_tile
.entry: ld e,a                          ; DE = place in the map of cloud A, Z if none; HL its tile
        add a,a
        add a,e
        ld e,a
        ld d,0
        ld hl,fogs
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld a,d
        or a
        ret
.new:   cpl
        add a,40
        call .entry
        dec hl
        ld (hl),0
        ld b,40
.try:   call rnd                        ; free ground anywhere in the window
        cp 11*16
        jr nc,.nx
        ld e,a
        push hl
        ld hl,(cam)
        ld a,l
        and $F0
        ld l,a
        ld d,0
        add hl,de
        ld a,h
        and 7
        ld h,a
        ld de,map
        add hl,de
        ex de,hl
        ld a,(de)
        ld c,a
        add a,64
        ld l,a
        ld h,high tilecol
        ld a,(hl)
        pop hl
        or a
        jr nz,.nx
        ld a,c
        cp T_FOG
        jr nc,.nx
        inc hl
        ld (hl),c
        dec hl
        ld (hl),d
        dec hl
        ld (hl),e
        ex de,hl
        ld a,T_FOG
        jp set_tile
.nx:    djnz .try
        ret
fogs:   ds 3*10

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
        and 7
        rrca
        rrca
        rrca
        or e
        ld e,a
        ld a,l
        sub e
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
        and 7
        ld h,a
        cp 7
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
        ld a,2
        ld (tleft),a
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

; packed thing A, to the ring or to DE
blob:   ld de,ring
blob_at: push de
        ld e,a
        ld d,0
        ld hl,blobs
        add hl,de
        add hl,de
        add hl,de
        ld a,(hl)
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ex de,hl
        pop de
        jp unpack_from

; the boss, three frames of 48 rows, in its four shifts of two pixels
f_shift: ld a,(b_w)                     ; bytes a frame: 48 rows of B_W columns and mask
        ld (.w1),a
        ld (.w2),a
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl                       ; * 32
        ld d,h
        ld e,l
        add hl,hl
        add hl,de                       ; * 96
        ld (.size),hl
        ld hl,type_boss                 ; bank, rows, widths, offsets
        ld (hl),6
        inc hl
        ld (hl),48
        inc hl
        ld (hl),low ftab_boss
        inc hl
        ld (hl),high ftab_boss
        inc hl
        ld a,(b_w)
        ld b,4
.tw:    ld (hl),a
        inc hl
        djnz .tw
        ld de,0
        ld b,4
.to:    ld (hl),e
        inc hl
        ld (hl),d
        inc hl
        push hl
        ld hl,(.size)
        add hl,de
        ex de,hl
        pop hl
        djnz .to                        ; DE = bytes from a frame to the next one
        ld ix,ftab_boss
        ld b,8
.d:     push bc
        ld hl,$C000
        ld b,3
.f:     ld (ix+0),l
        ld (ix+1),h
        inc ix
        inc ix
        add hl,de
        djnz .f
        pop bc
        djnz .d
        ld hl,ring
        ld de,ring+1
        ld bc,2815
        ld (hl),0
        ldir
        ld hl,ring+2816                 ; they come by columns: to rows, at BROWS
        ld de,BROWS
        ld b,3
.fr:    push bc
        push de
        ld a,(b_w)
        add a,a
        ld b,a
        ld c,a
.co:    push bc
        push de
        ld b,48
.ro:    ld a,(hl)
        inc hl
        ld (de),a
        ld a,e
        add a,c
        ld e,a
        jr nc,$+3
        inc d
        djnz .ro
        pop de
        inc de
        pop bc
        djnz .co
        pop de
        ex de,hl
        ld bc,(.size)
        add hl,bc
        ex de,hl
        pop bc
        djnz .fr
        ld a,(b_w)                      ; the masks: the drawing a pixel fatter, but for the bits that come in them
        add a,a
        inc a
        ld (.below),a
        ld b,a
        ld a,2
        sub b
        ld (.above),a
        ld ix,BROWS
        ld bc,144*9                     ; (all of the widest; with a narrower one the rest is empty)
        ld d,0                          ; D, E, H = the byte before, this one and the next, each with the rows above and below
        call .three
        ld e,a
.mask:  inc ix
        inc ix
        call .three
        ld h,a
        rlca
        ld a,e
        rla
        or e
        ld l,a
        ld a,d
        rra
        ld a,e
        rra
        or l
        cpl
        xor (ix-2)
        ld (ix-2),a
        ld d,e
        ld e,h
        dec bc
        ld a,b
        or c
        jr nz,.mask
        ld hl,BROWS
        ld de,$C000
        ld b,3
.frame: push bc
        ld b,4
.shift: push bc
        push hl
        ld bc,(.size)
        push bc
        call to_bank6
        pop bc
        pop hl
        push hl
        call .right
        pop hl
        push hl
        call .right
        pop hl
        pop bc
        djnz .shift
        ld bc,(.size)
        add hl,bc
        pop bc
        djnz .frame
        ret
.right: push de                         ; a pixel to the right: 1 into the mask, 0 into the drawing
        ld d,48
.row:   push hl
.w1 equ $+1
        ld b,0
        scf
.m:     rr (hl)
        inc hl
        inc hl
        djnz .m
        pop hl
        push hl
        inc hl
.w2 equ $+1
        ld b,0
        or a
.p:     rr (hl)
        inc hl
        inc hl
        djnz .p
        pop hl
        ld a,(b_w)
        add a,a
        ld c,a
        add hl,bc
        dec d
        jr nz,.row
        pop de
        ret
.size:  dw 0
.three: ld a,(ix+1)
.above equ $+2
        or (ix+0)
.below equ $+2
        or (ix+0)
        ret
BROWS   equ ring+18                     ; with an empty row before

f_clear: ld hl,$5800                    ; colours first
        ld de,$5801
        ld bc,22*32-1
        ld (hl),0
        ldir
        ld hl,$4000
        ld de,$4001
        ld bc,4095
        ld (hl),l
        ldir
        ld h,$50
        ld b,8
.l:     push bc
        ld l,0
        ld d,h
        ld e,1
        ld (hl),l
        ld bc,191
        ldir
        inc h
        pop bc
        djnz .l
        ret

; the end of a line of PAGE_TEXT in the rows B and B + 1: with the bit 6, half a cell to the right
line_end: bit 6,b
        ret z
        push hl
        ld e,2                          ; small letters move 2 pixels, big ones 4 in their two rows
        bit 7,b
        jr z,.one
        ld e,4
        call .row
        inc b
.one:   call .row
        pop hl
        ret
.row:   push bc
        ld a,b
        and 24
        or $40
        ld h,a
        ld a,b
        rrca
        rrca
        rrca
        and $E0
        ld l,a
        ld c,8
.ln:    ld d,e
.px:    ld b,32
        or a
.by:    rr (hl)
        inc l
        djnz .by
        ld a,l
        sub 32
        ld l,a
        dec d
        jr nz,.px
        inc h
        dec c
        jr nz,.ln
        pop bc
        ret
; lines of text at HL: row (+128, twice as big), column, colour, letters, 255; 255 after the last
page_eol: call line_end
page_text: ld a,(hl)
        cp 255
        ret z
        ld b,a
        inc hl
        ld c,(hl)
        inc hl
        ld a,(hl)
        inc hl
        ld (.col),a
        xor a
        ld (.half),a
.ch:    ld a,(hl)
        inc hl
        cp 255
        jr z,page_eol
        push hl
        push bc
        ld e,a
        add a,a
        add a,a
        add a,e
        ld e,a
        ld d,0
        ld hl,font
        jr nc,$+3
        inc h
        add hl,de
        ex de,hl                        ; DE = five rows, in the high half of a nibble
        ld a,b
        and 24
        or $40
        ld h,a
        ld a,b
        rrca
        rrca
        rrca
        and $E0
        or c
        ld l,a
        bit 7,b
        jr nz,.big
        call .paint
        inc h
        inc h
        ld b,5
.r:     ld a,(.half)
        or a
        ld a,(de)
        jr nz,.right
        rlca
        rlca
        rlca
        rlca
.right: or (hl)
        ld (hl),a
        inc h
        inc de
        djnz .r
        pop bc
        ld hl,.half
        ld a,(hl)
        xor 1
        ld (hl),a
        jr nz,.same
        inc c
.same:  pop hl
        jr .ch
.big:   call .paint                     ; each row twice, each pixel twice
        push hl
        ld bc,32
        add hl,bc
        call .paint
        pop hl
        ld b,5
.br:    push bc
        ld a,(de)
        inc de
        ld c,a
        ld b,4
.bb:    rr c                            ; bit, twice, from the left of A
        rra
        sra a
        djnz .bb
        call .down
        call .down
        pop bc
        djnz .br
        pop bc
        inc c
        pop hl
        jp .ch
.down:  ld (hl),a
        inc h
        push af
        ld a,h
        and 7
        jr nz,.in
        ld a,h
        sub 8
        ld h,a
        ld a,l
        add a,32
        ld l,a
        jr nc,.in
        ld a,h
        add a,8
        ld h,a
.in:    pop af
        ret
.paint: push hl
        ld a,h
        rrca
        rrca
        rrca
        and 3
        or $58
        ld h,a
.col equ $+1
        ld (hl),0
        pop hl
        ret
.half:  db 0
        include "blobs.inc"
        include "texts.inc"
        DISPLAY "free in the front bank: ",/D,FRONT_END-$
        ASSERT $ <= FRONT_END
