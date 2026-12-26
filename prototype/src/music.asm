; =============================================================================
; AY player: three channels, hardware envelope for throat singing and distortion.
; The tune of the stage waits unpacked at TUNE (tools/music.py): three songs.
;   music_play   HL = song. Interrupts off.
;   music_off    silence, so that another tune can be unpacked.
;   music_frame  once an interrupt; uses AF BC DE HL IX.
; Song: three order lists. Order list: patterns (dw) or value and command: 1 key, 2 pick (each
;   row strikes the note again), 3 frames a row, 4 instrument; 0, loop address.
; Pattern: $00-$5B note, $5F rest, $60+ instrument, $80+ rows - 1, $FF end.
; Instrument: dw volumes, dw arpeggio; slide, mixer (1 no tone, 8 no noise),
;   noise period, envelope shape (0 none), vibrato.
; =============================================================================
C_ORD   equ 0
C_PAT   equ 2
C_LEFT  equ 4
C_LEN   equ 5
C_INS   equ 6
C_VOL   equ 8
C_ARP   equ 10
C_NOTE  equ 12
C_SLIDE equ 13
C_ON    equ 15
C_PICK  equ 16
C_KEY   equ 17
C_SIZE  equ 18

music_play:
        ld a,1
        ld (m_tick),a
        ld (m_on),a
        ld ix,m_chan
        ld b,3
.c:     ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld (ix+C_ORD),e
        ld (ix+C_ORD+1),d
        ld de,m_end
        ld (ix+C_PAT),e
        ld (ix+C_PAT+1),d
        ld (ix+C_LEFT),1
        ld (ix+C_LEN),1
        xor a
        ld (ix+C_ON),a
        ld (ix+C_PICK),a
        ld (ix+C_KEY),a
        ld de,C_SIZE
        add ix,de
        djnz .c
        ret

music_off: di
        ld de,$0800                     ; the three volumes, 0
.v:     ld bc,$FFFD
        out (c),d
        ld b,$BF
        out (c),e
        inc d
        ld a,d
        cp 11
        jr nz,.v
        ld hl,m_ay
        ld b,14
.z:     ld (hl),e
        inc hl
        djnz .z
        ld a,e
        ld (m_on),a
        ei
        ret

music_frame:
        ld a,(m_on)
        or a
        ret z
        ld hl,m_beat
        inc (hl)
        xor a
        ld (m_ay+13),a
        ld hl,m_tick
        dec (hl)
        jr nz,.frames
        ld ix,m_chan
        call m_row
        ld ix,m_chan+C_SIZE
        call m_row
        ld ix,m_chan+2*C_SIZE
        call m_row
        ld a,(m_speed)
        ld (m_tick),a
.frames: ld a,$3F
        ld (m_ay+7),a
        ld ix,m_chan
        ld hl,m_ay
        ld bc,$0908                     ; B = bits of the mixer, C = volume register
        call m_channel
        ld ix,m_chan+C_SIZE
        ld hl,m_ay+2
        ld bc,$1209
        call m_channel
        ld ix,m_chan+2*C_SIZE
        ld hl,m_ay+4
        ld bc,$240A
        call m_channel
        ld hl,(m_sfx)                   ; a sound shares the channel of the drums, the louder of
        ld a,h                          ; the two is heard: volume, period / 8, noise
        or a
        jr z,.nosfx
        ld a,(hl)
        inc hl
        or a
        jr z,.endsfx
        ld b,a
        ld a,(m_ay+8)
        cp b
        jr c,.louder
        inc hl
        inc hl
        jr .keep
.louder: ld a,b
        ld (m_ay+8),a
        ld a,(hl)
        inc hl
        ld e,a
        ld d,0
        ex de,hl
        add hl,hl
        add hl,hl
        add hl,hl
        ld (m_ay),hl
        ex de,hl
        ld c,(hl)
        inc hl
        ld a,(m_ay+7)
        or 9
        and $FE
        ld b,a
        ld a,c
        or a
        jr z,.tone
        ld (m_ay+6),a
        res 3,b
.tone:  ld a,b
        ld (m_ay+7),a
        jr .keep
.endsfx: ld h,a
.keep:  ld (m_sfx),hl
.nosfx:
        ld hl,m_ay                      ; out: 0 to 10, and the envelope when a note starts it
        ld de,$FFBF
        ld c,$FD
        xor a
.o:     ld b,d
        out (c),a
        ld b,e
        inc b                           ; (OUTI counts B down first)
        outi
        inc a
        cp 11
        jr nz,.o
        ld a,(m_ay+13)
        or a
        ret z
        ld a,11
.e:     ld b,d
        out (c),a
        ld b,e
        inc b
        outi
        inc a
        cp 14
        jr nz,.e
        ret

m_row:  dec (ix+C_LEFT)
        jr z,.new
        ld a,(ix+C_PICK)
        and (ix+C_ON)
        ret z
        jr .strike
.new:
        ld l,(ix+C_PAT)
        ld h,(ix+C_PAT+1)
.next:  ld a,(hl)
        inc hl
        cp $FF
        jp z,.order
        bit 7,a
        jr nz,.len
        cp $60
        jr nc,.ins
        ld (ix+C_PAT),l
        ld (ix+C_PAT+1),h
        ld c,(ix+C_LEN)
        ld (ix+C_LEFT),c
        cp $5F
        jr z,.rest
        add a,(ix+C_KEY)
        ld (ix+C_NOTE),a
        ld (ix+C_ON),1
.strike: ld (ix+C_SLIDE),0
        ld (ix+C_SLIDE+1),0
        ld l,(ix+C_INS)
        ld h,(ix+C_INS+1)
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld (ix+C_VOL),e
        ld (ix+C_VOL+1),d
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld (ix+C_ARP),e
        ld (ix+C_ARP+1),d
        ld de,4
        add hl,de
        ld a,(hl)                       ; envelope at the pitch of the note
        or a
        ret z
        ld (m_ay+13),a
        ld l,(ix+C_NOTE)
        ld h,0
        add hl,hl
        ld de,m_per                     ; the period of the note / 16
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        ld de,8
        add hl,de
        ld b,4
.sh:    srl h
        rr l
        djnz .sh
        ld (m_ay+11),hl
        ret
.rest:  ld (ix+C_ON),0
        ret
.len:   and $7F
        inc a
        ld (ix+C_LEN),a
        jr .next
.ins:   sub $60
        call .set
        jp .next
.set:   push hl
        ld e,a                          ; * 9
        ld d,0
        ld l,a
        ld h,d
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,de
        ld de,m_ins
        add hl,de
        ld (ix+C_INS),l
        ld (ix+C_INS+1),h
        pop hl
        ret
.order: ld l,(ix+C_ORD)
        ld h,(ix+C_ORD+1)
.or:    ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld a,d
        cp $40
        jr nc,.go
        dec a
        jr z,.key
        dec a
        jr z,.pick
        dec a
        jr z,.speed
        dec a
        ld a,e
        push af
        call z,.set
        pop af
        jr z,.or
        ld e,(hl)                       ; back to the loop
        inc hl
        ld d,(hl)
        ex de,hl
        jr .or
.key:   ld (ix+C_KEY),e
        jr .or
.pick:  ld (ix+C_PICK),e
        jr .or
.speed: ld a,e
        ld (m_speed),a
        jr .or
.go:    ld (ix+C_ORD),l
        ld (ix+C_ORD+1),h
        ex de,hl
        jp .next

; one frame of the channel IX; HL = its period in M_AY, B mixer bits, C volume register
m_channel: ld a,(ix+C_ON)
        or a
        jr nz,.on
        ld b,0
        ld hl,m_ay
        ld a,c
        ld c,b
        ld b,0
        ld e,a
        ld d,0
        add hl,de
        ld (hl),b
        ret
.on:    push hl
        push bc
        ld l,(ix+C_ARP)                 ; arpeggio
        ld h,(ix+C_ARP+1)
.ar:    ld a,(hl)
        inc hl
        cp $80
        jr nz,.a
        ld l,(ix+C_INS)
        ld h,(ix+C_INS+1)
        inc hl
        inc hl
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        jr .ar
.a:     ld (ix+C_ARP),l
        ld (ix+C_ARP+1),h
        add a,(ix+C_NOTE)
        ld l,a
        ld h,0
        add hl,hl
        ld de,m_per
        add hl,de
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld l,(ix+C_SLIDE)
        ld h,(ix+C_SLIDE+1)
        add hl,de
        push hl                         ; period
        ld l,(ix+C_INS)
        ld h,(ix+C_INS+1)
        ld bc,4
        add hl,bc
        ld a,(hl)                       ; slide
        inc hl
        ld e,a
        add a,a
        sbc a,a
        ld d,a
        ld a,e
        add a,(ix+C_SLIDE)
        ld (ix+C_SLIDE),a
        ld a,d
        adc a,(ix+C_SLIDE+1)
        ld (ix+C_SLIDE+1),a
        ld b,(hl)                       ; mixer
        inc hl
        ld c,(hl)                       ; noise
        inc hl
        inc hl
        ld a,(hl)                       ; vibrato
        pop hl
        or a
        jr z,.nv
        ld a,(m_beat)
        rrca
        and 7
        push hl
        ld e,a
        ld d,0
        ld hl,.vib
        add hl,de
        ld e,(hl)
        pop hl
        bit 7,e
        jr z,$+3
        dec d
        add hl,de
.nv:    ex de,hl
        ld a,b
        bit 3,a
        jr nz,.nn
        ld a,c
        ld (m_ay+6),a
        ld a,b
.nn:    pop bc
        cpl                             ; what sounds, on the bits of this channel
        ld l,a
        and 1
        jr z,$+4
        ld a,7
        bit 3,l
        jr z,$+4
        or $38
        and b
        ld hl,m_ay+7
        cpl
        and (hl)
        ld (hl),a
        pop hl
        ld (hl),e
        inc hl
        ld a,d
        and 15
        ld (hl),a
        ld l,(ix+C_VOL)
        ld h,(ix+C_VOL+1)
        ld a,(hl)
        inc hl
        bit 7,a
        jr nz,.hold
        ld (ix+C_VOL),l
        ld (ix+C_VOL+1),h
.hold:  and $1F
        ld hl,m_ay
        ld b,0
        add hl,bc
        ld (hl),a
        ret
.vib:   db 0,1,2,1,0,-1,-2,-1

m_speed: db 0
m_tick: db 0
m_on:   db 0
; the sound A; a bolt does not cut another sound
sfx:    push hl
        or a
        jr nz,.any
        ld hl,(m_sfx)
        inc h
        dec h
        jr nz,.busy
.any:
        push de
        ld e,a
        ld d,0
        ld hl,sfxs
        add hl,de
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        di
        ld (m_sfx),hl
        ei
        pop de
.busy:  pop hl
        ret
SFX_BOLT equ 0
SFX_BLAST equ 1
SFX_HURT equ 2
SFX_PICK equ 3
SFX_SOUL equ 4
sfxs:   dw .bolt,.blast,.hurt,.pick,.soul
.bolt:  db 10,14,0, 8,22,0, 6,34,0, 0
.blast: db 14,90,8, 13,120,14, 11,160,20, 9,200,26, 7,230,31, 5,250,31, 0
.hurt:  db 14,130,4, 14,110,0, 13,150,4, 12,130,0, 10,180,8, 8,220,0, 0
.pick:  db 12,40,0, 12,40,0, 12,32,0, 12,32,0, 12,26,0, 11,20,0, 9,20,0, 0
.soul:  db 8,18,0, 9,15,0, 8,12,0, 6,10,0, 0
m_sfx:  dw 0
m_beat: db 0
m_ay:   ds 14
m_chan: ds 3*C_SIZE
m_end:  db $FF
