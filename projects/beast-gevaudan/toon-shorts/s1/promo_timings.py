#!/usr/bin/env python3
FPS = 24
DUR = 27.0
NFRAMES = 648
CUTS = {1: 0.0, 2: 4.45, 3: 8.45, 4: 10.10, 5: 11.40, 6: 13.70, 7: 17.80, 8: 24.10}
END_T = 24.10

S1 = dict(beast=0.25, map=1.18, region=2.15, sheeps=4.45)
S2 = dict(victims=8.45, shepherd=8.70, child=10.10)
S3 = dict(daylight=11.40, map=12.10, imp=13.70)
S4 = dict(tally=13.79, count=17.31, more=17.80)
S5 = dict(title=21.14, settle=24.10)
EC = dict(brand=24.10, title1=24.28, title2=24.55, cta=24.82, imp_in=24.92,
          bubble_in=25.18, bubble_out=26.72, tease=25.55)

CAM = [
 (0.00,4.45,"push",dict(cx=540,cy=980,s0=1.00,s1=1.09)),
 (4.45,8.45,"pan",dict(dx0=-35,dx1=35,s=1.09)),
 (8.45,10.10,"dolly",dict(cx=540,cy=980,s0=1.08,s1=1.12)),
 (10.10,13.70,"push",dict(cx=540,cy=980,s0=1.12,s1=1.02)),
 (13.70,17.80,"pull",dict(cx=540,cy=980,s0=1.03,s1=1.12)),
 (17.80,24.10,"dolly",dict(cx=540,cy=980,s0=1.12,s1=1.03)),
 (24.10,27.00,"pull",dict(cx=540,cy=960,s0=1.03,s1=1.00)),
]
FOREGROUND = True
SOBER = [(8.45,13.70),(17.80,24.10)]
PAGE_WIPE = True

CAPTIONS = [
 dict(t0=0.25,t1=4.42,size=54,lines=["In 1764, a *REMOTE REGION*","in southern France"]),
 dict(t0=4.46,t1=7.82,size=54,lines=["was stalked by something","nobody could *IDENTIFY*"]),
 dict(t0=8.48,t1=9.80,size=56,lines=["It killed *SHEPHERDS*"]),
 dict(t0=10.08,t1=11.22,size=56,lines=["It killed *CHILDREN*"]),
 dict(t0=11.42,t1=13.28,size=54,lines=["It attacked in","*BROAD DAYLIGHT*"]),
 dict(t0=13.79,t1=17.31,size=52,lines=["More than *ONE HUNDRED*","times, the attack was recorded"]),
 dict(t0=17.88,t1=20.93,size=52,lines=["This is the true story","of the Beast of *GÉVAUDAN*"]),
 dict(t0=21.14,t1=24.06,size=52,lines=["More than 250 years later","nobody can say for sure *WHAT IT WAS*"]),
 dict(t0=24.10,t1=27.00,size=50,lines=["THE BEAST OF GÉVAUDAN","*FOLLOW FOR THE NEXT CASE*"]),
]
SHAKES = [(4.45,10),(8.45,12),(11.40,8),(13.79,12),(17.80,10),(24.10,6)]
TEASE = dict(text1="WAS IT A WOLF?", text2="NEXT CASE · THE KING'S HUNTER")
EC["tease"] = 25.55
SPLIT = dict(show=17.80,hide=24.10,left_label="REPORTED",left_val="100+",right_label="UNIDENTIFIED",right_val="?",right_q="")
