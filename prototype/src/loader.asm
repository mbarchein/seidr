; =============================================================================
; Tape loader: each block comes packed (ZX0) to $8000 with the ROM routine and is
; unpacked to its bank under the loading screen. The main block goes last, onto
; itself, with interrupts off: from then on the ROM's variables are gone.
; =============================================================================
        DEVICE ZXSPECTRUM48
        include "tape.inc"              ; L_n lengths, MAIN_AT, START
        org $BE80
loader: ld sp,$BFFE
        ld hl,blocks
.next:  ld a,(hl)
        inc hl
        cp 255
        jr z,.main
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        push af
        ld ix,$8000
        call load
        pop af
        ld bc,$7FFD
        or $10
        di
        ld ($5B5C),a                    ; BANKM, for the ROM
        out (c),a
        ei
        ld hl,$8000
        ld de,$C000
        call unpack
        pop hl
        jr .next
.main:  ld ix,MAIN_AT
        ld de,L_MAIN
        call load
        di
        ld hl,$C000                     ; the panel waits in bank 7, paged last
        ld de,$4000
        ld bc,6912
        ldir
        ld hl,MAIN_AT
        ld de,$5B00
        call unpack
        jp START
load:   ld a,255
        scf
        call $0556
        ret c
        ld a,2                          ; tape error: red border, reset
        out ($FE),a
        ld b,0
.w:     halt
        djnz .w
        jp 0
blocks: BLOCKS
        db 255
        include "dzx0.asm"
loader_end:
        ASSERT $ <= $BFC0
        SAVEBIN BINFILE,loader,loader_end-loader
