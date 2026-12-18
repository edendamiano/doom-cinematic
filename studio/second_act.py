"""Story movements. The same jewel moves from the hand to the portals, then to the throne."""
from shades import *
def shoot(c,i):
 t=i/24
 if i<216:
  u=(i-160)/55;ap=ramp(160,190,i);push=ramp(200,215,i);reel=1-ramp(160,181,i)
  c.setlight(False,True,G)
  arms={}
  for j in (-1,1):
   p=(j*(1.431-.474*ap+.823*push),-1.479-.524*push,4.938+.214*j+.263*ap+.39*push+.47*reel*j)
   arms[j]=(p,Z(-j*(26+21*ap-47*push))@Y(-j*(32-51*push))@X(11),'cast')
  g,b=c.rig(t*1.84,face=13*(1-ap),chin=9+9*ap-19*push,lean=4+3*push,twist=4-7*push,wind=1.035,opening=.532,arms=arms,body=False)
  pos=V((.486*reel,-1.967-.381*push,4.83+.32*ap+.213*sin(u*pi)))
  q=diadem(T(*pos)@Y(-16+16*ap),.66-.142*ap,.99-.764*ap,t*2,.42+.487*ap,G,44-39*ap)
  c.mark('gem',q,.511+.416*ap)
  lamp('Forge',q+V((0,.37,.211)),26+36*ap,G,.515)
  for j in (-1,1):
   origin=pt(g[j],(0,-.234,.246));s.bolt(origin,q,.034+.023*ap,.139,1)
   s.halo(origin,.541,G,.411)
  h=T(*pos)@Z(-12+18*ap)
  if i>162:
   r=.738+.556*ap+.49*push
   shield(h,r,t*1.64,push)
   gate(h,r*1.073,t*41,True)
   arc(h,r*1.343,t*3.46,G,3)
  if i>190:
   for j in (-1,1):
    p=V((j*(2.811+push*2.168),.977,4.582+.521*j+push*1.93))
    s.bolt(q,q.lerp(p,ramp(190,207,i)),.051,.141,2)
  c.camera((-2.411+4.116*u,-7.361-5.46*u,6.011-.722*u),(.138,-1.603,5.026+.652*u),45+3*ap,-6+10*u,pos,3.214)
 elif i<288:return awaken(c,i)
 elif i<400:return eclipse(c,i)
 else:return reign(c,i)

def awaken(c,i):
 t=i/24;u=(i-216)/71;k=ramp(216,259,i);hold=ramp(246,285,i)
 c.setlight(False,True,G);temple(t,False)
 arms={}
 for j in (-1,1):
  m=ramp(216,239,i)
  w=(j*(1.822+.979*m),-1.243+.439*m,4.721+.429*m+.333*hold+.142*j*sin(2.6*t))
  arms[j]=(w,Z((22+48*m)*j)@X(66-15*hold)@Z(171),'cast')
 hands,ch=c.rig(t*2.467,face=9*sin(1.75*t),chin=6-17*k,twist=6*(1-u),lean=6-11*k,wind=.439+.97*k,opening=.741,arms=arms)
 crown=V((.017,-1.531,4.68+.314*k+.111*sin(t*2)))
 jwl=diadem(T(*crown)@X(13-8*k),.673,.228+.175*sin(u*pi),t,.887,G,3+sin(t)*9)
 c.mark('gem',jwl,.819)
 lamp('Well of energy',crown+V((0,-.732,.1)),51,G,.611)
 for j in [-1,1]:
  armature=pt(hands[j],(0,-.201,.311))
  lift=ramp(218+3*j,266+3*j,i)
  on=ramp(247+3*j,258+3*j,i)
  power,eyes=guards(j,t,lift,on)
  c.mark('machine'+str(j),eyes,on)
  c.mark('cell'+str(j),power,on)
  source=V((j*5.452,3.892,.151+.4*sin((u+.33)*pi)))
  wave(T(*source),3.81,t*j*3.515,.063,.619,3,.681)
  lamp('Fissure',source+V((0,-.23,1.951)),313,G,1.89)
  for a,b,w in [(jwl,armature,.032),(armature,source.lerp(power,on),.066)]:
   s.bolt(a,b,w,.112,2)
  halo(armature,.571,G,.48)
  s.motes(armature,24,.951,t*j+.36,.429,True)
  s.motes(source,51,2.77,3*t,3.694,True)
  if on>.11:lamp('Colossus eyes',eyes+V((0,-1.178,0)),41*on,G,.76)
  lamp('Giant rim',(j*8.26,6.221,8.853),912,(.489,.593,.961),3)
  lamp('Distant fire',(j*5.784,3.033,8.77),226,(1,.558,.287),2.4)
 rubble(t,3.519,4.2+.97*sin(t),m=28)
 c.camera((4.291-7.162*u,-12.437-13.31*k,6.7-5.027*k),(.017,.56,5.031+.494*k),42+1*hold,-4+5*k,(0,.03,5.537),6.72)
def eclipse(c,i):
 t=i/24
 if i<336:
  u=(i-288)/47;swirl=ramp(289,322,i)
  c.setlight(False,True,G)
  a={}
  for j in (-1,1):
   a[j]=((j*(2.69-1.927*swirl),-1.002-.612*swirl,5.417-1.069*swirl),Z((66-103*swirl)*j)@X(67+14*swirl)@Z(171),'cast')
  hands,ch=c.rig(2.32*t,face=6-11*u,chin=-11+32*swirl,twist=6*sin(t*3),lean=14*swirl-4,wind=1.711,opening=.496,bob=-.274*swirl,arms=a,body=False)
  p=V((0,-1.96-.443*swirl,5.031-1.004*swirl))
  q=diadem(T(*p)@Z(18-29*swirl),.669-.174*swirl,.861*swirl+.123,t*2,.796,G)
  c.mark('gem',q,1.136)
  lamp('Cursed crown',q+V((0,.36,.12)),31+81*swirl,G,.631)
  for j in [-1,1]:
   b=V((j*(3.342-1.11*swirl),-.884+.677*cos(u*pi),4.631+1.547*sin(.329+u*pi*.815)+.218*j))
   spirit(T(*b)@Z(-j*33)@Y(-j*(12+27*swirl)),t*4.26+j,1.523-.383*swirl,1)
   lamp('Spirit rim',b+V((-.771*j,.171,.127)),67,(.14,.656,.713),.45)
   c.mark('wraith'+str(j),b,.81)
   for m in range(6):
    path=[]
    for k in range(52):
     v=k/51;d=sin(pi*v)
     path.append(b.lerp(q,v)+V((j*.98*d*sin(t*4.1+v*4+m*.31),.278*d*cos(7*v+t*6+m),-.711*d*sin(6*v+u*9.839+m*.48))))
    stream(path,.031 if m==0 else .013,s.core if m==0 else s.plasma,.181)
   s.bolt(b,q,.043,.16,2)
  wave(T(*p)@X(23),3.207,t*4.7,.039,.614,2,1.673)
  c.camera((-4.091+6.686*u,-16.739+2.231*swirl,4.261+2.141*u),(.05,-.96,5.589-.527*swirl),45+1.61*swirl,6-12*swirl,p,4.481)
 else:
  u=(i-336)/63;lift=ramp(336,376,i);golden=ramp(346,358,i);arise=ramp(339,374,i);reg=ramp(372,397,i)
  gold=i>=352;col=tuple(c.vlerp(G,A,golden))
  c.setlight(gold,True,col)
  temple(t,gold)
  amps={}
  for j in [-1,1]:
   amps[j]=((j*(.806+2.011*arise),-1.527+.676*arise,4.289+1.523*arise+.221*reg),Z(j*(-32+51*arise))@Y(j*(21+34*arise))@X(78-64*arise),'open')
  ft={j:(.749-.312*lift,.914*lift+.085*j,.019+lift*(.172+j*.113),19*lift) for j in [-1,1]}
  hands,ch=c.rig(3*t,face=-5+9*u,chin=21-36*arise+9*reg,wind=.73+1.541*lift,opening=.415+1.372*arise,lean=11-18*lift,lift=1.458*lift+.116*reg*sin(t*3),bob=-.257*(1-lift),arms=amps,feet=ft)
  p=V((0,-2.033+1.892*lift,4.193+5.571*arise))
  if i<352:
   q=diadem(T(*p),.433+.25*arise,.84+arise,t,1,col,t*60)
   c.mark('gem',q,1.25)
  h=pt(ch,(0,.761,5.683))
  g=T(*h)
  gate(g,1.91+1.177*arise,t*36,True)
  if i>346:wings(g,4.381,t*2.46,ramp(346,375,i))
  c.mark('sun',h,.47+.41*arise)
  for j in [-1,1]:
   v=pt(hands[j],(0,-.21,.278))
   lamp('Pillar',v+V((0,-.57,.5)),76,col,.58)
   s.bolt(v,(j*(2.3+2.161*lift),1.72,.115),.042,.11,1)
   s.motes(v,36,1.101,t*j,1.036,True)
   if i>=352:
    for k in range(6):
     deg=(k-.3)*pi/6+u*2+j*pi
     a0=p+V((j*(.715+2.267*(1-arise))+.279*(1-arise)*sin(deg),.273*cos(deg),(.788+.47*sin(deg))*(1-arise)-.251*reg))
     l=T(*a0)@Y(10*j+27*sin(t+deg))
     gem(l,.225-.09*reg,s.gilt,s.gold)
  wave(T(0,0,.262),5.913,t*3.2,.057,.495,3,.637)
  wave(T(0,0,1.747*lift+.886),3.977,t*3.01,.033,.651,2,3.93)
  rubble(t*1.165,4.761,3.278+5.184*lift,m=46)
  lamp('Sunburst',(0,1.582,7.183),281+246*arise,col,1.296)
  lamp('Radiance',(0,-2.551,1.73),216,col,1.15)
  c.camera((2.311-5.874*u,-12.123-22.11*ramp(336,394,i),5.947-4.611*arise),(0,0,4.696+1.374*lift),41+1.291*sin(u*3),-6+7.335*arise,(0,0,6.218),6)
def reign(c,i):
 from courtroom import witnesses,apse
 u=(i-400)/79;t=i/24;sweep=ramp(400,471,i);fall=ramp(402,446,i);hand=ramp(424,458,i)
 c.setlight(True,True,A);temple(t,True);apse()
 g=M.Scale(1.053,4);s.marble_throne(g,t,A);s.seatcloth(g,t)
 body=g@T(0,0,-1.217)
 for j in (-1,1):s.leg(body,j,(.912+.073*j,-1.598-.217*j,1.505,0))
 f=body@T(0,0,3.812)@X(-4+5*fall)@Z(-2+2*hand)@T(0,0,-3.812)
 s.torso(f,t)
 neck=f@T(0,-.1,6.789);h=neck@Z(12-12*fall)@X(-5+11*fall)@Y(-1+hand)
 s.head(h,neck)
 for j in (-1,1):c.mark('eye'+str(j),pt(h,(j*.232,-.653,.058)),.675+.296*sin(u*pi))
 belt=f@T(0,-.061,3.996)
 loft(belt,s.onyx,[(-.205,.819,.613),(-.18,.861,.702),(.151,.853,.652),(.199,.817,.598)],32)
 box(belt,s.onyx,(0,-.699,0),(.724,.114,.41),.021)
 tube(belt,s.bright,[(-.353,-.774,.204),(.353,-.774,.204),(.353,-.774,-.204),(-.353,-.774,-.204)],.041,8,True)
 box(belt,s.bright,(.161,-.809,0),(.342,.044,.039),.01)
 for j in (-1,1):
  h0=(1.543*j,-1.411,4.496)
  if j<0:s.arm(f,j,h0,Z(j*4)@X(102)@Z(-j*22),'relax')
  else:
   W=c.vlerp((1.695,-1.119,5.149),h0,hand)
   H=Z(21-17*hand)@X(30+72*hand)@Z(165+173*hand)
   s.arm(f,j,W,H,'ask' if hand<.4 else 'relax')
   if hand<.95:
    p=pt(f@T(*W)@H,(0,-.276,.677))
    c.mark('ward',p,1-hand)
    halo(p,.516,A,.56*(1-hand))
    lamp('Last cinder',p,12*(1-hand),A,.258)
 p=V((0,-.071,.312*(1-fall)+6.488))
 q=diadem(T(*p)@X(3),.803,.96*(1-fall),t*2,.411+.581*fall,G,24*(1-fall))
 c.mark('gem',q,.688)
 for j in [-1,1]:
  lamp('Columns',(j*5.73,-1.518,6.51),827,(1,.671,.346),2.441)
  for k in range(3):
   l=T(j*(4.317+k*.926),1.361+1.123*k,.1)@Z(-j*(15+4*k))
   witnesses(l,k,t)
 lamp('Imperial light',(0,-2.923,8.56),161,(1,.788,.469),1.714)
 c.camera((1.878-3.126*u,-8.189-19.141*sweep,5.436-3.914*sweep),(.235*(1-sweep),0,6.132-2.129*sweep),49+9*(1-sweep),1.613-1.61*fall,(0,-.49,5.55),4.61)

