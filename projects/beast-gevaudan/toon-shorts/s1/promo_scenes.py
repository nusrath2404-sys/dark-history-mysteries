#!/usr/bin/env python3
import math, os, random
import skia
from promo_lib import *
from camera_rig import *
import promo_timings as TM
from beast_lib import *


def _book_map(cv,cx,cy,t,sc=1.0,marks=0):
    q=pop_scale(t,TM.S1['map'],.28)
    if q>0:
        draw_france_map(cv,cx,cy,sc*q,t,marks=marks,alpha=255,label=True)


def sc1(cv,t):
    bg_night_moor(cv,t)
    draw_france_map(cv,780,600,.48,t,marks=3,alpha=190,label=False)
    _book_map(cv,780,600,t,.48,3)
    beast(cv,390,1372,1.05,t,flip=1,pose='prowl',mouth='snarl',silhouette=True)
    glow_ellipse(cv,390,1372-290,240,260,BEAST_EYE,55)
    if t>=TM.S1['region']:
        impact_star(cv,390,790,t,TM.S1['region'],130,col=RUST,dur=.32,n=10)
    draw_status_tag(cv,"NOT A WOLF",540,330,pop_scale(t,0.0,0.30)*720 if False else 720,150,
                    sc=0.95+0.05*math.sin(t*2),rot=-4,col=RUST if False else RUST)


def sc2(cv,t):
    bg_meadow_day(cv,t)
    draw_house(cv,180,1270,330,280,t,wall=(194,182,152),roof=(102,62,50),lit=False,seed=12)
    draw_sheep(cv,250,1372,.62,t,flip=1,head_down=True)
    draw_sheep(cv,760,1372,.55,t+1,flip=-1,head_down=True)
    person(cv,470,1372,.82,t,kind='town_b',flip=1,hl=(-125,-210),hr=(135,-205),mouth='flat',brows=-0.4)
    draw_crook(cv,330,1372,.72,rot=-8)
    if t>=TM.S2['shepherd']:
        draw_status_tag(cv,"SHEPHERDS",540,430,520,120,sc=pop_scale(t,TM.S2['shepherd'],.24),rot=-2)


def sc3(cv,t):
    grad_rect(cv,0,0,W,H,(120,145,168),(218,210,188))
    bg_village_square(cv,t,warm=False,night=False)
    # sober child/people beat: no imp, no gag
    person(cv,250,1372,.70,t,kind='town_d',flip=1,hl=(-90,-170),hr=(100,-180),mouth='flat',brows=-0.4)
    person(cv,520,1372,.76,t,kind='town_c',flip=-1,hl=(-120,-210),hr=(120,-200),mouth='flat',brows=-0.5)
    draw_hoop(cv,790,1372,55,.72,rot=-8)
    draw_status_tag(cv,"CHILDREN",540,430,460,120,sc=pop_scale(t,TM.S2['child'],.24),rot=-2,fill=(128,82,76))


def sc4(cv,t):
    bg_village_square(cv,t,warm=True,night=False)
    draw_sun(cv,820,500,84,t)
    person(cv,250,1372,.78,t,kind='town_a',flip=1,hl=(-110,-150),hr=(120,-200),mouth='o',brows=.4)
    draw_house(cv,850,1260,320,300,t,wall=(196,180,148),roof=(104,62,48),lit=False,seed=18)
    draw_status_tag(cv,"BROAD DAYLIGHT",540,430,620,120,sc=pop_scale(t,TM.S3['daylight'],.26),rot=-2)


def sc5(cv,t):
    bg_night_moor(cv,t)
    beast(cv,540,1372,.78,t,flip=1,pose='crouch',mouth='snarl',eyes='gold',silhouette=False)
    draw_tally_board(cv,540,430,760,330,max(0.0,min(1.0,(t-TM.S4['tally'])/3.52)),t)
    imp_rise(cv,885,1372,.82,t,TM.S3['imp'],pose='point',look=(-.6,-.25),mouth='flat',brows=.2)


def sc6(cv,t):
    bg_forest_mist(cv,t)
    beast(cv,540,1372,.82,t,flip=1,pose='prowl',mouth='open',eyes='wide',silhouette=False)
    draw_france_map(cv,540,610,.62,t,marks=18,alpha=220,label=True)
    if t>=TM.S4['more']:
        draw_status_tag(cv,"100+",540,430,420,150,sc=pop_scale(t,TM.S4['more'],.28),rot=-5,fill=RUST)


def sc7(cv,t):
    bg_court_hall(cv,t)
    draw_status_tag(cv,"WRONG",540,430,520,150,sc=pop_scale(t,TM.S5['title'],.30),rot=-8,fill=(196,52,44))
    draw_ink_lines(cv,220,780,640,5,p=clamp01((t-17.88)/2.2),seed=7)
    draw_medallion(cv,540,1060,170,.78+0.04*math.sin(t*2),-3,line1="GÉVAUDAN",line2="UNIDENTIFIED")


def sc8(cv,t):
    bg_navy_rays(cv,t,24,820)
    broadsheet_frame(cv,t,GOLD_LT)
    sparkle_field(cv,t,18,180,1500,seed=11,a0=130)
    if t>=TM.EC['brand']:
        draw_tracked(cv,"DARK HISTORY MYSTERIES",ELITE,34,540,520,GOLD_LT,245,7,"center")
    if t>=TM.EC['title1']:
        out_text(cv,"BEAST OF",PLAY_XB,84,540,700,CREAM,INKC,10,"center")
        out_text(cv,"GÉVAUDAN",PLAY_XB,100,540,830,GOLD_LT,INKC,12,"center")
    imp_rise(cv,850,1372,.72,t,TM.EC['imp_in'],pose='wave',look=(-.5,-.25),mouth='grin',brows=.4)
    bubble(cv,570,1190,"HI!",t,TM.EC['bubble_in'],TM.EC['bubble_out'],tail=(220,160),size=82,rot=-5)


def draw_captions(cv,t,caps):
    from promo_lib import draw_captions as dc
    dc(cv,t,caps)


def scene_at(t):
    if t < TM.CUTS[2]: return sc1
    if t < TM.CUTS[3]: return sc2
    if t < TM.CUTS[4]: return sc3
    if t < TM.CUTS[5]: return sc4
    if t < TM.CUTS[6]: return sc5
    if t < TM.CUTS[7]: return sc6
    if t < TM.CUTS[8]: return sc7
    return sc8
