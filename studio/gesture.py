"""Crownfall • connected, time-parametric 3D performances for the small stage.
Run next to sculpt.py in the studio folder. Render poses, not resampled video."""
from pathlib import Path
import sys, random, time, os
from math import sin, cos, pi, tau, exp
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import bpy
import sculpt as s
import sorcery
from sculpt import V,M,T,X,Y,Z,pt,skin,tube,lamp,halo
from relic import G,B,A,gem,diadem,ramp,smooth
from relicfx import gate,wave,wings
from shades import spirit,shield
from ascendant import omen
RITUALS={'grimoire':G,'tempest':(.09,.53,1),'eclipse':(1,.41,.074)}
steps={'grimoire':48,'tempest':48,'eclipse':48,'breath':16,'greet':12,'edict':46,'relic':36,'bolt':44,'aegis':46,'legion':56,'shade':44,'ascend':58,'throne':24,'land':24}
steps.update({'gift'+k:3 for k in ('book','crown','storm','sun')})
def blend(a,b,v):return a+(b-a)*v
def ease(x,a,b,c,d):return ramp(a,b,x)*(1-ramp(c,d,x))
def qmix(a,b,t):return a.to_quaternion().slerp(b.to_quaternion(),t).to_matrix().to_4x4()
def palm(j):
 if j<0:return V((-1.474,-.672,3.521)),X(153)@Z(80),'fist'
 return V((1.817,-.911,3.903)),Z(41)@X(79)@Z(177),'ask'
def color(a,b,u):return tuple(blend(r,v,u) for r,v in zip(a,b))
def setup(white,lit,rgb):
 s.materials(white,lit)
 s.emission(rgb);s.scintilla(rgb)
def thermal(p,q,amp,phase,r=.031,bend=.19):
 if amp<.035:return
 path=[]
 for k in range(24):
  v=k/23;h=sin(v*pi)
  path.append(V(p).lerp(V(q),v)+h*bend*V((sin(phase*2+v*4.41)+.376*sin(k*3+phase*5),.47*sin(5*v+phase),cos(phase+v*6.41)+.451*cos(k*7-phase*2.31))))
 s.stream(path,r*amp,s.core,.183*amp)
def summon(hands,u,v,t):
 alloy=skin('Colossus • hematite',(.064,.063,.084),.81,.387,41)
 suit=skin('Brushed burgundy',(.051,.029,.041),.637,.415,42)
 liner=skin('Titanium crest',(.099,.083,.081),.78,.389,39)
 led=skin('Optics',(.007,.882,.363),.11,.24,0,4.7)
 for j in (-1,1):
  e=ease(u,.189+.029*j,.444+.023*j,.647+.021*j,.834+.019*j)
  r=ease(u,.096+.016*j,.327+.019*j,.709,.902)
  if r<.015:continue
  x=j*(2.278+.028*sin(t));z=4.441+2.302*e+.072*j
  pos=V((x,1.51,4.018+.204*e))
  if e>.025:
   g=T(x,2.57,z)@Z(-9*j+3*cos(t+j))@X(14-15*e)@M.Scale(.861*e,4)
   s.sentinel(g,t,4,j,alloy,suit,liner,led)
   gate(T(x,2.91,z-.43*e)@Y(8*j),1.004*e,t*19*j,True)
   for side in (-1,1):
    ring=T(x,1.391,4.145+.101*e)@X(72)@Y(side*8)
    sorcery.crescents(ring,1.166,.977,side*t,e,.031,3)
   lamp('Armor rim',pt(g,(.72*j,-.349,.715)),8*e,(.46,.696,1),.532)
   p=pt(g,(0,-.813,-1.736))
   halo(p,.431*e,G,.61)
   thermal(p,pt(hands[j],(0,-.252,.193)),e,t+j,.056,.218)
  q=pt(hands[j],(0,-.187,.312))
  s.flare(q,.403*r,G,.792*r,.917)
  for m in range(2):
   loop=[]
   for k in range(52):
    f=k/51;a=f*4.67+t*1.14+m*pi
    loop.append(pos+V((r*1.14*cos(a),r*.693*sin(a),r*(.389*sin(a)+.589*f-.164))))
   s.stream(loop,.042*r,s.plasma if m else s.core,.235*r)
  halo(pos,.85*r,G,.462);s.motes(pos,15,r*1.25,t+.4*j,.613,True)
  lamp('Rift',pos+V((0,-.871,.313)),25*r,G,.559)
  thermal(q,pos,r,t+j*4.22)
 c=V((0,-1.21,4.764+.129*sin(t)))
 if v>.05:
  diadem(T(*c)@X(7),.498*v,.591-.353*v,t,.87,G,11*cos(t*.52))
  for j in (-1,1):thermal(c+V((.443*j,0,.053)),pt(hands[j],(0,-.232,.177)),v,t+j,.046,.139)
  lamp('Arc glow',c,14*v,G,.621)
def seated(u):
 # A single reign instead of repeated costume changes. Fingers slowly unfurl.
 t=pi*u
 setup(True,True,A)
 g=M.Scale(1.053,4);s.marble_throne(g,t,A);s.seatcloth(g,t)
 body=g@T(0,0,-1.217)
 for j in [-1,1]:s.leg(body,j,(.912+.073*j,-1.598-.217*j,1.505,0))
 weight=ramp(.02,.89,u)
 f=body@T(0,0,3.812)@X(2-5*weight)@Z(-3+3*weight)@T(0,0,-3.812)
 s.torso(f,t)
 neck=f@T(0,-.1,6.789)
 s.head(neck@Z(2+8*weight)@X(8-8*weight),neck)
 belt=f@T(0,-.061,3.996)
 s.loft(belt,s.onyx,[(-.205,.819,.613),(-.18,.861,.702),(.151,.853,.652),(.199,.817,.598)],32)
 s.box(belt,s.onyx,(0,-.699,0),(.724,.114,.41),.021)
 tube(belt,s.bright,[(-.353,-.774,.204),(.353,-.774,.204),(.353,-.774,-.204),(-.353,-.774,-.204)],.041,8,True)
 s.box(belt,s.bright,(.161,-.809,0),(.342,.044,.039),.01)
 s.arm(f,-1,(-1.543,-1.411,4.496),Z(-4)@X(102)@Z(22),'relax')
 wrist=V((1.543,-1.411,4.496)).lerp(V((1.651,-.958,5.289)),weight)
 rot=qmix(Z(4)@X(102)@Z(-22),Z(24)@X(18)@Z(165),weight)
 s.arm(f,1,wrist,rot,'two' if weight>.335 else 'relax')
 p=pt(f@T(*wrist)@rot,(0,-.219,.88+.254*weight))
 if weight>.21:
  glow=ramp(.21,.81,weight)
  s.flare(p,.458*glow,A,.92*glow,1.07)
  s.motes(p,17,.61*glow,t,.334,True);s.surge(p,.489*glow,t,27,4)
  lamp('Control',p,14*glow,A,.52)
 sorcery.audience(t,ramp(.2,.86,weight),p)
 omen(2,t)
def create(name,u,*,sleeves=None):
 if sleeves:
  from pacing import CASTS
  if name not in CASTS:raise ValueError("Only the seven casts have detachable sleeves")
 gift=name[4:] if name.startswith('gift') else None
 strength=u
 if gift:name,u='greet',1.
 if name=='land':
  from landing import settle
  settle(u);return
 if name=='throne':seated(u);return
 t=u*tau
 ritual=None
 if name in RITUALS:
  from importlib import import_module
  ritual=import_module(name)
 rest=name in ('breath','greet')
 v=0 if rest else ease(u,0,.39,.63,1)
 power=0 if rest else ease(u,.176,.419,.599,.86)
 if name=='legion':v=ease(u,0,.429,.635,1);power=ease(u,.095,.367,.706,.91)
 if name=='eclipse':v=ease(u,0,.35,.74,1);power=ease(u,.11,.36,.69,.93)
 if name=='greet':v=smooth(u)
 shift=ease(u,.246,.388,.636,.808) if name=='ascend' else 0
 ivory=shift>.58
 rgb=color(G,RITUALS[name],power) if ritual else G
 if name=='bolt':rgb=color(G,B,ease(u,.076,.276,.473,.649))
 if name=='shade':rgb=color(G,(1,.024,.006),power)
 if name=='ascend':rgb=color(G,A,shift)
 setup(ivory,power>.48 and name not in ('relic','shade'),rgb)
 if name=='ascend':sorcery.transmute(shift)
 beat=sin(t) if name=='breath' else .507*sin(t)*v
 # Keep both soles registered at the same contact line, even during anticipation.
 lean=twist=roll=rise=duck=0
 flare=.091;drift=.066+.079*beat;wind=.174+.036*beat
 yaw=-13;face=5+3*beat;chin=4+1.51*beat
 if name=='grimoire':
  yaw+=7*v;face+=3*v+6*beat;chin+=10*v;lean=4*v
  wind+=.48*power;flare+=.21*v;drift+=.19*beat
 elif name=='eclipse':
  yaw+=13*v;face+=9*v;chin-=14*v;lean=-4*power;rise=.16*power
  wind+=.91*power;flare+=.46*power;drift-=.15*beat
 elif name=='tempest':
  cut=ease(u,.44,.61,.71,.91)
  yaw+=13*v;face+=13*v-24*cut;chin-=8*v-10*cut;lean=-3*v+9*cut
  twist=4*v-9*cut;wind+=.81*power;flare+=.36*power;drift-=.38*cut
 elif name=='greet':
  face+=8*v;chin-=6*v;roll=-2*v;twist=1*v
 elif name=='relic':
  face+=26*v;chin+=7*v+1.7*beat;twist=3*v
 elif name=='edict':
  yaw+=24*v;face+=18*v;chin+=5*v;lean+=3.1*v
  wind+=.764*power;drift-=.424*power;flare+=.313*power
 elif name=='bolt':
  yaw+=15*v;face+=27*v;chin-=11*v;wind+=.637*power;drift-=.414*power;lean=-3*power
 elif name=='aegis':
  yaw+=13*v;face-=6*v;chin+=6*v-5*power;twist=-6*beat;lean=3*v;wind+=.823*power;flare+=.31*power
 elif name=='legion':
  yaw+=13*v;face-=6*v+5*beat;chin+=9*ease(u,0,.167,.192,.36)-13*power;wind+=.952*power;flare+=.329*v;lean=-4*power;twist=3.5*beat
 elif name=='shade':
  chin+=17*v;face-=22*v;duck=-.12*v;lean=8*v;wind+=.432*v
 elif name=='ascend':
  yaw+=13*v;face-=5*v
  fold=ease(u,0,.183,.204,.381)+ease(u,.642,.812,.831,1)
  chin+=8*fold-16*shift;duck=-.237*fold;lean=8*fold-2*shift
  wind+=.911*shift;flare+=.674*shift;rise=.261*shift;drift+=.15*beat
 g=T(0,0,rise)@Z(yaw);lower=g@T(0,0,duck)
 chest=lower@T(0,0,3.82)@Z(twist)@X(lean)@T(0,0,-3.82+.031*beat)
 if sleeves:
  # Register the working skeleton to the native belt. Keep the head, feet,
  # skirt and hem exclusively in the host's breathing animation.
  chest=T(0,0,3.82)@Z(yaw+.68*twist)@X(lean*.82)@T(0,0,-3.82+.019*beat)
  sleeves(s,t,power,beat)
  s.torso(chest,t)
 else:
  feet={}
  for j in [-1,1]:feet[j]=(.69-.248*shift,-.032*j+.86*shift,.01+(.917+.123*j)*shift,20*shift)
  s.cloakmesh(lower,t,wind,drift,flare,lean);s.skirt(lower,t,0,feet,duck)
  for j in [-1,1]:
   x,y,z,w=feet[j];s.leg(lower,j,(x,y,z-duck,w))
  s.torso(chest,t)
  neck=chest@T(0,-.113,6.784);s.head(neck@Z(face)@X(chin)@Y(roll),neck)
 hands={}
 for j in [-1,1]:
  base,h0,grip=palm(j);target=base.copy();h=h0;style=grip;k=v
  if name=='greet' and j==1:target+=V((.055,-.08,.174));h=Z(44)@X(73)@Z(177)
  if name=='relic' and j==1:target=V((2.118,-1.214,4.512+.061*beat));h=Z(41)@X(63)@Z(177)
  if name=='edict' and j==1:
   strike=ease(u,.27,.459,.622,.755)
   target=V((1.381+.393*strike,-1.684-.261*strike,5.833-.482*strike+.056*beat))
   h=Z(29+12*strike)@X(26+37*strike)@Z(-77);style='point'
  if name=='bolt' and j==1:target=V((1.514,-1.492,5.763+.046*beat));h=Z(157)@Y(-4)@X(-5);style='two'
  if name=='aegis':
   target=V((j*(1.317+.941*power),-1.391-.166*power,4.721+.31*power+j*.114*beat));h=Z(j*4)@Y(j*45)@X(2);style='cast'
  if name=='legion':
   gather=ease(u,.01,.141,.154,.363)+ease(u,.69,.872,.882,.995)
   base=base.lerp(V((j*.854,-1.414,4.426)),gather)
   h0=qmix(h0,Z(17*j)@X(52)@Z(174),gather)
   target=V((j*2.608,-.956,4.886+j*.119*beat));h=Z(81*j)@X(65)@Z(174);style='cast'
  if name=='shade' and j==-1:target=V((-1.061,-1.301,4.787));h=Y(-16)@X(57);style='cast'
  if name=='ascend':
   base=base.lerp(V((j*.774,-1.318,4.143)),fold)
   h0=qmix(h0,X(102)@Z(-87*j),fold)
   target=V((j*2.632,-.811,5.682+.102*beat));h=Y(56*j)@X(21);style='open';k=ease(u,.179,.457,.556,.843)
  if sleeves and j<0 and name in ('edict','bolt','relic'):
   # Free hand counterbalances the raised wand hand; each spell has its
   # own anticipation and follow-through instead of a dangling idle fist.
   sweep=ease(u,.10,.44,.60,.94)
   if name=='edict':
    strike=ease(u,.27,.459,.622,.755)
    target=V((-1.83-.39*strike,-1.33,4.36-.43*strike))
    h=Z(-36)@X(82)@Z(118);style='cast'
   elif name=='bolt':
    target=V((-1.61+.76*sweep,-1.62,4.15+.61*sweep))
    h=Z(-14)@X(64)@Z(173);style='fist'
   else:
    target=V((-1.63+.98*sweep,-1.74,4.12+.17*beat))
    h=Z(-54)@X(71)@Z(184);style='ask'
  if ritual:target,h,style=ritual.pose(j,u,v,power,t)
  w=base.lerp(target,k);w.z+=.055*beat
  H=qmix(h0,h,k)
  s.arm(chest,j,w,H,style if k>.36 else grip)
  hands[j]=chest@T(*w)@H
 s.section='Jewelled gauntlet'
 a=pt(hands[1],(0,-.307,.297))
 flame=.661+.063*beat
 if name not in ('breath','greet','relic'):flame*=max(.0,1-v*1.391)
 if gift:
  import offerings
  offerings.draw(gift,hands[1],strength)
  return
 if flame>.052:
  s.plasma_flame(a,flame,t,rgb)
  if name!='relic' or power<.1:gem(T(*(a+V((0,.072,.288))))@Y(-19+4*beat),.192*flame/.66,s.plasma,s.gold)
 if rest:
  # Flicker local to the gem. Ease to a level gaze when the pointer dwells.
  if name=='greet' and v>.06:
   s.halo(a+V((0,-.21,.245)),.509+.06*v,G,.182*v)
  return
 if ritual:
  ritual.draw(u,v,power,t,hands);return
 sorcery.add(name,u,t,v,power,hands,rgb)
 if name=='relic' and power>.038:
  p=a+V((.073,.066,.296+.343*power))
  q=diadem(T(*p)@X(9)@Y(7*beat),.168+.409*power,.983-.883*power,t,.952,G,23*cos(t))
  s.motes(p,24,.824*power,t,.594,True);s.surge(p,.773*power,t,21,3)
  thermal(a,q,power,t,.023);lamp('Refracted light',p,14*power,G,.374)
 if name=='edict' and v>.057:
  strike=ease(u,.27,.459,.622,.755)
  tip=pt(hands[1],(-.193,-.203,.927));wrist=pt(hands[1],(0,0,.071))
  s.halo(wrist,.645*v,G,.371*v)
  if power>.06:
   g=T(*wrist)@Z(-14)@Y(-24*t)
   gate(g,.896*power,t*37,True)
   sorcery.crescents(g@X(39),1.04,1.111,-t,power,.023,3)
   s.flare(tip,.451*power,G,.814*power)
   s.lamp('Order',tip,26*power,G,.398)
   if strike>.024:
    for i,end in enumerate(((3.49,-2.111,7.49),(3.507,-2.13,4.185),(3.321,-1.77,2.471))):
     sorcery.arc(tip,tip.lerp(V(end),strike),t,strike,.039 if i==1 else .026,i-1)
    s.motes((2.611,-1.633,4.766),37,1.143*strike,t,.443,True)
   for j in range(3):
    path=[]
    for i in range(43):
     a=i/42;phi=1.256*t+j*tau/3+4.84*a
     p=V((1.221*cos(phi)-.138,.691*sin(phi),.701+.648*a))
     path.append(p.lerp(wrist,a)+V((.51*cos(phi),.682*sin(phi),.167*sin(2*phi)))*power)
    s.stream(path,.023*power,s.gilt if j==1 else s.fx,.128*power)
 if name=='bolt' and v>.061:
  tip=pt(hands[1],(-.149,-.033,.936));pal=pt(hands[1],(0,.223,.206))
  if power>.06:
   p=tip+V((.063,.33,-.11))
   gate(T(*p)@Z(19),.852*power,32*t,True)
   s.flare(tip,.638*power,rgb,.89*power,.943);s.motes(p,17,1.12*power,t,.311)
   for j,end in enumerate([(3.556,-1.92,7.58),(2.084,-1.6,7.904),(3.514,-1.7,5.619),(3.429,-1.465,3.832)]):
    thermal(tip,tip.lerp(V(end),power),power,1.27*t+j,.064 if j==0 else .04,.267)
   lamp('Absorption',p+V((0,-.47,0)),52*power,rgb,.371)
   thermal(tip,pal,power,t,.039)
  s.halo(pal,.512*v,rgb,.623)
 if name=='legion':summon(hands,u,v,t)
 if name=='aegis' and power>.025:
  for j in [-1,1]:
   p=pt(hands[j],(0,-.25,.233));h=T(*p)@Z(11*j)
   r=.929*power
   shield(h,r,j*t*.732);gate(h,r,t*32*j)
   s.halo(p,r*1.15,rgb,.419)
   lamp('Seal',p+V((0,-.26,0)),16*power,rgb,.479)
   thermal(p,(0,-1.347,4.776),power,t+j,.042,.164)
  wave(T(0,0,1.43),2.578*power,t,.036,.658,2,1.372)
 if name=='shade' and power>.032:
  p=pt(hands[-1],(0,-.232,.192))
  gate(T(*p),.617*power,41*t,True);s.flare(p,.464*power,rgb,.79,.82)
  g=V((-1.227-power*1.064,.361,4.91+1.494*power+.14*beat))
  spirit(T(*g)@Y(-12+8*beat)@Z(28),t,1.14*power)
  thermal(p,g,power,t,.052,.197)
  lamp('Veil',p,16*power,rgb,.371)
 if name=='ascend':
  if shift>.056:
   wings(T(0,1.507,5.032),2.581,t,shift,True)
   for j in (-1,1):
    p=pt(hands[j],(0,-.217,.238));s.halo(p,.639*shift,rgb,.426)
    s.motes(p,19,1.071*shift,t,.534,True)
    for a in range(8):
     f=a/7;z=1.777+5.641*f
     x=j*shift*(2.131+.89*sin(f*pi))
     gem(T(x,.133,z)@Y(62*j),.129*shift,s.gilt,s.gold)
   s.halo((0,1.14,5.016),2.46*shift,rgb,.53)
   lamp('Sunlight',(0,-1.98,2.451),71*shift,rgb,1.169)
  if v>.022:
   wave(T(0,-.014,.65),2.774*v,1.15*t,.036,.679,3,1.449+shift*.593)
   s.motes((0,.13,4.835),51,v*3.237,t,.498,True)
  # A narrow sweep of light crosses the change of cloth.
  for h0 in [.329,.718]:
   e=exp(-((u-h0)/.048)**2)
   if e>.04:
    for k in [-1,1]:s.flare(V((k*.816,-1.47,4.307)),1.226*e,A,e,.73)
    s.halo((0,-1.33,4.835),2.801*e,A,.63*e)
KEYS={'grimoire-24','tempest-23','eclipse-24','breath-00','greet-12','relic-18','bolt-18','bolt-25','legion-28','aegis-23','shade-22','ascend-29','throne-24','move01-01','move10-02'}
directions=[1,2,9,10,11,12,13,14,15,16]
def render(kind,i,scale,samples,out):
 dest=out/f'{kind}-{i:02}.png'
 if dest.exists():return
 t=time.monotonic()
 random.seed(781)
 s.reset(scale,samples)
 if kind.startswith("move"):s.pose(int(kind[4:]),i)
 else:create(kind,i/steps[kind])
 s.bake()
 sc=s.scene
 sc.render.image_settings.compression=18
 sc.cycles.max_bounces=3
 if dest.stem in KEYS:
  sc.render.filepath='//'+dest.name
  bpy.ops.wm.save_as_mainfile(filepath=str(dest.with_suffix('.blend')),compress=True)
 sc.render.filepath=str(dest)
 bpy.ops.render.render(write_still=True)
 print(dest.name,round(time.monotonic()-t,2),flush=True)
if __name__=='__main__':
 _,folder,scale,samples,*items=sys.argv
 out=ROOT/folder;out.mkdir(parents=True,exist_ok=True)
 for word in items or [*steps,'motion']:
  if word=='motion':
   for r in directions:
    for c in range(8 if r in (9,10) else 4):render(f'move{r:02}',c,int(scale),int(samples),out)
   continue
  key,_,tail=word.partition(':')
  ids=range(steps[key]+(key in ['greet','throne'] or key.startswith('gift'))) if not tail else map(int,tail.split(','))
  for i in ids:render(key,i,int(scale),int(samples),out)
