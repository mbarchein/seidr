; =============================================================================
; What is not played: title, stages, ends. It runs in bank 4 and draws on the
; screen of bank 5, the only one it can see; rows 22 and 23 are the panel.
; =============================================================================
f_title: call f_clear
        ld a,16
        call blob
        ld hl,ring
        ld de,$4000
        ld bc,4096
        ldir
        ld de,$5800
        ld bc,512
        ldir
        ld hl,x_title
        call page_text
f_key:  ld hl,seed                      ; until space is pressed anew
        inc (hl)
        halt
        call f_space
        jr c,f_key
.r:     ld hl,seed
        inc (hl)
        halt
        call f_space
        jr nc,.r
        ret
f_space: ld a,$7F                       ; carry: pressed
        in a,($FE)
        cpl
        rra
        ret
f_over: call f_clear
        ld hl,x_over
        jr f_end.show
f_end:  call f_clear
        ld hl,x_end
.show:  call page_text
        ld b,60
        call f_wait
        jr f_key
f_wait: halt
        djnz f_wait
        ret

; the stage STAGE: its page, while it is unpacked
f_stage: call f_clear
        ld hl,x_stages
        call by_stage
        call page_text
        ld a,(stage)                    ; map, guards, colours, tiles
        ld de,map
        call blob_at
        ld hl,p_tcol
        ld de,tilecol
        call .thirteen
        ld de,tilecol+32
        call .thirteen
        ld de,tilecol+64
        call .thirteen
        ld a,(stage)
        add a,8
        call blob
        call f_shift
        ld hl,$50C0+14                  ; its name in the panel
        call f_wipe
        ld hl,x_names
        call by_stage
        call page_text
        ld a,(quick)
        or a
        ret nz
        ld b,150
.w:     halt
        call f_space
        jr nc,.up
        djnz .w
        ret
.up:    djnz .w2
        ret
.w2:    halt
        call f_space
        ret c
        djnz .w2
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
        ld hl,x_bosses
        call by_stage
        jp page_text
by_stage: ld a,(stage)
        add a,a
        ld e,a
        ld d,0
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ret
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
f_init: ld hl,vars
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
        ld (al5),a
        ld (al7),a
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

; lines of text at HL: row (+128, twice as big), column, colour, letters, 255; 255 after the last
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
        jr z,page_text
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
