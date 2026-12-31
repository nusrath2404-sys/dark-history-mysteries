#!/usr/bin/env python3
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0,HERE)
from score_lib import *
from promo_timings import DUR,CUTS,S1,S2,S3,S4,S5,EC
M=music

def build_music():
    stride(M,.20,8.36,"D2","A2",[("D4","F4","A4"),("G3","Bb3","D4"),("Eb3","G3","Bb3"),("A3","C#4","E4")],gain=.18,chord_gain=.045)
    melody(M,.28,["D5","F5","A5","D6","C6","A5","F5",None,"G5","Bb5","D6","Bb5","A5","G5"],gain=.11,step=.15)
    pad(M,[NOTE['D3'],NOTE['A3']],8.48,13.70,.050,fade=.30)
    bass_line(M,8.48,13.70,"D2","A2",gain=.12,pattern=(1,0,0,0,1,0,0,0),step=B8*1.5)
    stride(M,13.79,17.72,"D2","A2",[("D4","F4","A4"),("Eb4","G4","Bb4"),("D4","F4","A4"),("A3","C#4","E4")],gain=.17,chord_gain=.044)
    melody(M,13.82,["D5","F5","A5","D6","C6","A5","F5","D5"],gain=.10,step=.28)
    pad(M,[NOTE['D2'],NOTE['A2'],NOTE['F3']],17.88,24.06,.060,fade=.45)
    for tt in (17.88,20.20,21.14,23.40): place(M,bell(NOTE['D4'],1.4,.08,3.2),tt)
    place(M,upright(NOTE['D2'],.48,.22,6.5),EC['brand'])
    stab(M,EC['title1'],('D4','F4','A4','D5'),.08,.28,.48)
    melody(M,EC['title1'],['D5','F5','A5','D6'],gain=.12,step=.14)
