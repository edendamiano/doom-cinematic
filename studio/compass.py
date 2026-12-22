"""Gesture-specific geometry in model space, shared by native and gallery renders."""
from math import cos, sin, tau, pi
import sculpt as s
from sculpt import V, T, Y, pt
from relic import gem, G, B, A

# In v3 a heading is one of eight independent, four-phase flight cycles.
HEADINGS = (11, 13, 1, 15, 12, 16, 2, 14)


def gaze(row, column, chest):
    """Sweep a small faceted tracer around the hood in the direction of interest."""
    s.section = 'Observer / emerald compass'
    a = ((row-9)*8 + column)*tau/16
    anchor = pt(chest,(0, -.25, 6.5))
    # Compress the lower arc so a downward glance points at the brooch.
    def orbit(b):
        return V((anchor.x + 1.63*sin(b), -1.69, 6.54 + 1.22*cos(b)))
    p = orbit(a)
    gem(T(*p)@Y(a*180/pi), .172, s.core, s.gold)
    s.halo(p,.41,G,.58)
    for sign in (-1,1):
        path = [orbit(a+sign*(.108+.45*i/23)) for i in range(24)]
        s.stream(path,.018, s.gilt, .086)
    s.lamp('Gaze / glint',p+V((0,-.12,0)),6,G,.27)


def slipstream(row,c,hands):
    """A travelling sigil suspended beneath the boots, with a counter-rotating rim."""
    s.section = 'Sovereign flight'
    az=tau*HEADINGS.index(row)/8
    dx,dz=sin(az),cos(az)
    phase=tau*c/4
    tint=B if dz>.5 else A if dz<-.5 else G
    light=s.skin('Arc / ion',tint,.1,.2,0,5)
    amber=s.skin('Runes / sun',(.94,.56,.19),.4,.25,0,2.8)
    bank=row in (1,2)
    def rim(a,r):
        if bank:
            return V((-.99*dx+.92*r*cos(a),.6*r*sin(a),.64+.21*r*sin(a)-.19*dx*r*cos(a)))
        return V((r*cos(a),.6*r*sin(a),.31+.19*r*sin(a)+.024*sin(4*a+phase)))
    for r,n,sign,mat in [(1.58,4,1,light),(1.84,8,-1,amber),(.97,4,-1,light)]:
        for k in range(n):
            a=(tau*k+sign*phase)/n
            path=[rim(a+tau*.85*j/(n*22),r) for j in range(23)]
            s.stream(path,.024 if n==4 else .016,mat,.105)
            if n==8:
                gem(T(*rim(a,1.87))@Y(-14),.075,light,s.gold)
    for side in (-1,1):
        palm=pt(hands[side],(0,-.08,.43))
        s.flare(palm,.335,tint,.82,.96)
        s.halo(palm,.64,tint,.45)
        s.lamp('Levitation',palm+V((0,-.30,.08)),14,tint,.35)
        for line in range(2):
            trail=[]
            for k in range(36):
                u=k/35
                theta=phase+u*5.4+line*3.14
                e=sin(pi*u)
                xx=palm.x*(1-u)+u*(side*.5-2.97*dx) + .24*e*cos(theta)
                zz=palm.z+(-1.56-1.45*dz)*u+.27*e*sin(theta)
                if bank:
                    xx=palm.x*(1-u)-3.57*dx*u+.13*e*cos(theta)
                    zz=palm.z-.38*u+.25*e*sin(theta)
                if abs(dx)<.2:
                    xx+=side*1.81*u
                    zz=palm.z*(1-u)+(4.25-3.37*dz)*u+.34*e*sin(theta)
                trail.append(V((xx,palm.y+2.45*u,zz)))
            s.stream(trail,.029 if not line else .015,light if not line else amber,.139)
            for j in (10,19,28):
                gem(T(*trail[j])@Y(-54*dx),.065,light,s.gold)
        for i in range(4):
            a=i*1.57+phase
            v=V((side*(.70+.20*i),-.52,.54))
            if bank:v+=V((-.99*dx,0,.31-.19*dx*v.x))
            s.stream([v+V((.085*sin(a+u*3),.11*u,.52*u)) for u in (0,.25,.5,.75,1)],.017,light,.075)
    s.lamp('Ascension',(.1,-.76,.65),29,tint,1.12)
