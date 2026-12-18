"""The coronation bridge. The dais rises behind the cape as the feet come forward.
The white form and its throne share the same skeleton, ornaments and light."""
from math import pi, sin, cos, tau
import sculpt as s
import sorcery
from sculpt import T,Y,Z,X,M,V,pt
from relic import G,A,ramp,gem,diadem
from relicfx import wings,wave
from ascendant import omen

def lerp(a,b,x):return a+(b-a)*x
def settle(u):
 from gesture import qmix,setup
 setup(True,True,A)
 a=ramp(0,.9,u)
 b=ramp(.084,.913,u)
 bend=ramp(.15,.94,u)
 sweep=1-ramp(.014,.638,u)
 rise=ramp(.028,.787,u)
 crown=ramp(.558,.966,u)
 t=pi*(1+u)
 g=M.Scale(1+.053*b,4)
 if rise>.01:
  palace=g@T(0,2.375*(1-rise),0)@M.Diagonal((.28+.72*rise,.5+.5*rise,rise,1))
  s.marble_throne(palace,t,A)
  if rise<.98:
   for j in (-1,1):
    p=pt(palace,(2.117*j,-.73,1.762))
    s.flare(p,min(.519*sin(pi*rise),p.z+.064),A,.543)
 offset=lerp(.261,-1.217,bend)
 lower=g@T(0,0,offset)
 feet={}
 for j in (-1,1):
  xf=lerp(.442,.912+.073*j,a)
  y=lerp(.86,-1.598-.217*j,a)
  z=lerp(.927+.123*j,1.505,bend)+.191*sin(a*pi)
  feet[j]=(xf,y,z,20*(1-a))
  s.leg(lower,j,feet[j])
 if bend<.837:
  mantle=g@T(0,1.143*bend,.261*(1-bend))@M.Diagonal((1-.171*bend,1,1-.384*bend,1))
  s.cloakmesh(mantle,t,1.085*(1-bend),.066,.765-.398*bend,-2)
 if bend<.59:s.skirt(lower,t,0,feet)
 if bend>=.42:
  e=ramp(.41,.94,bend)
  s.seatcloth(g@T(0,.431*(1-e),.332*(1-e))@M.Diagonal((.751+.249*e,.631+.369*e,1+.097*(1-e),1)),t)
 f=lower@T(0,0,3.82)@X(lerp(-2,2,b)+6.17*sin(pi*b))@Z(-3*b)@T(0,0,-3.82)
 s.torso(f,t)
 neck=f@T(0,-.105,6.789)
 s.head(neck@Z(2*b)@X(lerp(-12,8,b)+6*sin(pi*b)),neck)
 if bend>.514:
  belt=f@T(0,-.061,3.996)
  s.loft(belt,s.onyx,[(-.205,.819,.613),(-.18,.861,.702),(.151,.853,.652),(.199,.817,.598)],32)
  s.box(belt,s.onyx,(0,-.699,0),(.724,.114,.41),.021)
  s.tube(belt,s.bright,[(-.353,-.774,.204),(.353,-.774,.204),(.353,-.774,-.204),(-.353,-.774,-.204)],.041,8,True)
  s.box(belt,s.bright,(.161,-.809,0),(.342,.044,.039),.01)
 hands={}
 for j in (-1,1):
  w=V((j*2.632,-.811,5.682)).lerp(V((j*1.543,-1.411,4.496)),b)
  w+=V((.079*j,-.359,.134))*sin(pi*b)
  h=qmix(Y(56*j)@X(21),Z(4*j)@X(102)@Z(-22*j),b)
  s.arm(f,j,w,h,'open' if b<.487 else 'relax')
  hands[j]=f@T(*w)@h
 if sweep>.02:
  sorcery.add('ascend',.5+.275*(1-sweep),t,sweep,sweep,hands,A)
  wings(T(0,1.507,5.032),2.581,t,sweep,True)
  for j in (-1,1):
   p=pt(hands[j],(0,-.217,.238));s.halo(p,.639*sweep,A,.426)
   s.motes(p,19,1.071*sweep,t,.534,True)
   for i in range(8):
    x=j*sweep*(2.131+.89*sin(pi*i/7))
    gem(T(x,.133,1.777+5.641*i/7)@Y(62*j),.129*sweep,s.gilt,s.gold)
  s.halo((0,1.14,5.016),2.46*sweep,A,.53*sweep)
  s.lamp('Sunlight',(0,-1.98,2.451),71*sweep,A,1.169)
  wave(T(0,-.014,.65),2.774*sweep,1.15*t,.036,.679,3,1.449+sweep*.593)
  s.motes((0,.13,4.835),51,sweep*3.237,t,.498,True)
 if crown>.992:omen(2,0)
 else:
  if crown>.02:
   p=V((0,-.066,6.498+.692*(1-crown)))
   q=diadem(T(*p)@X(5),.769*(.65+.35*crown),.011+.79*(1-crown),t-tau,.72,G,16*(1-crown))
   s.halo(q,.35,G,.344*crown)
  if rise>.16:
   for d in (-1,1):
    rail=ramp(.31,.932,u)
    if rail>.04:
     path=[]
     for j in range(54):
      f=j/53
      path.append((d*(1.56+1.061*sin(.11+2.12*f)),.407,(7.603-5.89*f)*rise))
     s.stream(path,.023*rail,s.gilt,.17*rail)
     for i in range(9):
      v=i/8;x=d*(2.063+1.092*sin(v*pi));z=rise*(1.195+5.464*v)
      gem(T(x,.606,z)@Y(d*(17+24*v)),rail*(.093+.071*sin(i+t)),s.gilt,s.gold)
    for i in range(9):
     f=i/8
     h=T(d*1.176,.371,4.782*rise)@Y((.338+1.417*f)*d*57.2958)
     length=(.389+.586*abs(sin(i*2.4+.391)))*rise
     z=1.387*rise
     s.tube(h,s.gold,[(0,0,z),(.046*d,0,z+length*.54),(0,0,z+length)],[.068,.098,.001],6)
    s.motes((d*2.473,.16,1.061),24,1.133*rise,d*t,1.317,True)
 # The mantle changes drape while the broken ring descends past the knees.
 w=sin(pi*u)**2
 if w>.03:
  for j in (-1,1):
   sorcery.crescents(T(0,-1.387,3.471-1.377*b)@X(j*65),2.827,2.128,t*j,w,.034,3)
  s.halo((0,-2.259,2.419),2.128*w,A,.47*w)
