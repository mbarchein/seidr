#!/usr/bin/env python3
"""record.py OUT stage:K|boss:K|POWER:K...: clips of the game for trailer.py, OUT/NAME.pk, every picture of the stage K (0 to 7), none missed.
The game stops at each change of screen. To run in the container of the prototype, with its folder in /work; a clip takes some 15 to 35 seconds."""
import sys, time, pickle; sys.path.insert(0, "/work/tools")
from zx import Spectrum,symbols
D="build/game/"; s=symbols(D+"engine.sym"); zx=Spectrum(D+"engine.sna",10700); p=lambda n,*v: zx.poke(s[n],list(v))
def begin(k,warp): p("stage",k); p("warp",warp&255,warp>>8); p("event",3); time.sleep(2.2); p("lives",3);
def record(name,secs,each):
    fr=[]; t0=None; i=0; w=time.time()
    zx.pause(); zx.cmd("enable-breakpoints"); zx.cmd(f"set-breakpoint 1 PC={s['flip']:X}H")
    while 1:
        each(i); i+=1; zx.cmd("run"); t=zx.peek_word(s["frames"]); t0=t if t0 is None else t0; t=(t-t0)&65535
        scr=zx.peek_bank(5 if zx.peek(s["port"])[0]&8 else 7,0,6912); fr.append((t,scr))
        if t>secs*50 or i>400: break
    zx.cmd("disable-breakpoints"); zx.resume(); zx.keys({}); pickle.dump(fr,open(f"{sys.argv[1]}/{name}.pk","wb")); print(name,len(fr),t,round(time.time()-w,1),flush=True)
def walk(i):
    if i%14==0: p("life",37); side=(0,1,0,2)[i//28%4]; zx.keys({0x7F:1,0xFB:1,0xDF:side} if side else {0x7F:1,0xFB:1})
def duel(i):
    if i%8==0:
        p("life",37); o=zx.peek(s["objs"],20); d=o[17]+18-o[1]; r={0x7F:1}
        if abs(d)>10: r[0xDF]=1 if d>0 else 2
        if o[3] or i%24==0: r[0xFB]=1
        if o[2]<110: r={0x7F:1,0xFD:1}
        zx.keys(r)
POW=("fire","frost","poison","dragon","double","death")
try:
    time.sleep(1.2)
    for w in sys.argv[2:]:
        kind,k=w.split(":"); k=int(k)
        if kind=="stage": begin(k,1700); record(f"stage{k+1}",5,walk)
        elif kind=="boss": begin(k,188); p("force",1); time.sleep(.5); p("force",0); time.sleep(.6); record(f"boss{k+1}",7,duel)
        else:
            begin(k,1500); p("pcount",*[5]*6); walk(0); t=time.time(); i=0
            while time.time()-t<2.2: walk(i*14); i+=1; time.sleep(.3)
            hit=[0]
            def each(i):
                if i==8: p("cast",POW.index(kind)+1)
                walk(i)
            record(kind,3.6,each)
finally: zx.close()
