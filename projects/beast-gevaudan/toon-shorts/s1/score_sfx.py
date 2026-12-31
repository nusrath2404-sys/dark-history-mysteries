#!/usr/bin/env python3
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0,HERE)
from score_lib import *
from promo_timings import S1,S2,S3,S4,S5,EC
S=sfx

def build_sfx():
    whoosh(.01,.30,.22,lp=38)
    for k,tt in enumerate((S1['beast'],S1['map'],S1['region'])):
        pop(tt,260-k*20,70,.16,.32)
    stamp_thud(S1['region'],.44)
    whoosh(S2['shepherd'],.28,.14,lp=38)
    paper_flap(S2['shepherd'],.18)
    whoosh(S2['child'],.24,.10,lp=34)
    whoosh(S3['daylight'],.28,.16,lp=42)
    pop(S3['imp'],220,70,.16,.34)
    boing(S3['imp']+.05,.14,180,300,8.5,.32)
    paper_flap(S4['tally'],.18)
    for k in range(8): tick(S4['tally']+.25+k*.35,.07)
    thud(S4['count'],.50,170,48,.18)
    stamp_thud(S4['more'],.54)
    whoosh(S5['title'],.30,.14,lp=36)
    stamp_thud(S5['title'],.46)
    ding(S5['settle'],'D4',.18,1.6,3.0)
    whoosh(EC['brand'],.22,.14,lp=42)
    stamp_thud(EC['title1'],.42)
    pop(EC['imp_in'],220,72,.16,.32)
    sparkle(EC['bubble_in'],('D6','F6','A6'),.06,.12,.55)
