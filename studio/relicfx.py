"""Arcane architecture and receding rings, built as lit meshes in camera space."""
from relic import *
from sculpt import I,torus,stream,bolt,halo,lamp
def wave(g,r,phase,width=.034,wrap=.69,n=3,tall=0):
 for j in range(n):
  trail=[]
  for k in range(68):
   f=k/67;x=j*tau/n+phase+tau*wrap*f;r1=r*(.456+.54*f**.716+.027*sin(x*3+phase))
   trail.append(pt(g,(r1*cos(x),r1*sin(x),.146*sin(3*x+phase)+tall*f)))
  stream(trail,width*(1+.23*cos(j)),s.plasma if j%2 else s.core,width*7)
  stream([p+V((.046*cos(.32*i),0,.075+.033*sin(.33*i))) for i,p in enumerate(trail)],width*.382,s.gilt if j%2 else s.fx,0)
def gate(g,r,turn,broken=False):
 # The points turn against the direction of the rotating carved band.
 for j,x,w,m in [(0,1,.018,s.fx),(1,.946,.009,s.core),(2,.813,.013,s.fx),(3,.776,.011,s.gilt)]:
  torus(g,m,(0,.018*j,0),r*x,r*x,w*r**.35,80)
 for j in range(24):
  h=g@Y(j*15+turn)
  sc=.11*r if j%3==0 else .063*r
  y=.009*sin(j+turn*.05)
  if j%2==0:
   tube(h,s.core,[(-sc*.47,y,.876*r),(0,y-.012,.876*r+sc*.528),(sc*.47,y,.876*r),(0,y+.012,.876*r-sc*.528)],.011*r**.28,5,True)
   if not j%6:
    for k in (-1,1):
     tube(h,s.fx,[(0,y,r),(k*.051*r,y,1.041*r),(0,y,1.212*r)],.014*r**.21,6)
  else:tube(h,s.fx,[(0,y,.876*r-sc*.641),(0,y,.876*r+sc*.655)],.012*r**.26)
 if not broken:
  for k in range(2):
   h=g@Y(-turn*1.369+45*k)
   u=.536*r;tube(h,s.fx if k==0 else s.core,[(-u,0,-u),(u,0,-u),(u,0,u),(-u,0,u)],.019,6,True)
def wings(g,r,phase,v=1,compact=False):
 # Staggered blades of light spread from a double eclipse, each preceded by a lit edge.
 for side in (-1,1):
  for j in range(17):
   f=j/16;angle=(25+99*f+.84*sin(phase+j*.7))*side
   h=g@Y(angle)
   a=.491+.043*sin(phase+2*f)
   length=1.073+.276*(1-f)+.066*sin(j*7.93+phase)
   if compact:length=min(length,(2.237 if f<.27 else 2.954)/r)
   base=r*a
   tip=base+(r*length-base)*v
   reach=tip-base
   if reach<.05:continue
   angle2=j*17+27*sin(.77*j+phase*.427)
   d=.043+.033*sin(pi*f)
   plane=[(0,base,.052),(.053*r,base+.44*reach,.015),(.009*r,tip,.094),(-d*r,base+.356*reach,.012)]
   iris=h@T(0,.077*sin(j*3+phase),0)@Z(angle2)
   plate2(iris,s.gilt if j%3==1 else s.gold,plane,1,.004)
   tipworld=pt(iris,(0,-.094,tip))
   stream([pt(iris,(0,-.059,base)),pt(iris,(-d*r,-.034,base+.356*reach)),tipworld],.026 if not j%3 else .019,s.core,.167)
   if j%3==1:ball(s.I,s.hot,tipworld,.023,7)
def rubble(t,spread,rise,center=(0,0,0),m=31):
 s.section='Levitating columns • falloff'
 rock=skin('Crumbling obsidian',(.047,.054,.056),.329,.472,19)
 for i in range(m):
  f=i*.618%1;h=.072+.223*f
  a=2.39996*i+t*(.276+.073*sin(2*i))
  r=spread*(1.29+.531*sin(1.715*i))
  x=r*cos(a);y=r*sin(a)+.111
  if y<.5 and abs(x)<1.346:continue
  z=rise*(.162+.838*(i*7%19)/18)+h*.77+.154*sin(5*i+t*3)
  g=T(*center)@T(x,y,z)@Y(73*t+717*i)@X(27*t-73*i)
  loft(g,rock,[(-h,.23*h,.41*h),(0,h,1.14*h),(.7*h,.768*h,.669*h,.139*h),(.989*h,.28*h,.342*h)],5,False,.013)
  tube(g,s.fx if i%3 else s.gilt,[(-.671*h,-.672*h,0),(.133*h,-1.087*h,.188*h),(.684*h,-.593*h,.419*h)],.012,5)
def guards(j,t,level,on,hue=G):
 alloy=skin('Guard • steel',(.059,.054,.068),.816,.411,41)
 suit=skin('Guard • armour',(.061,.039,.055),.766,.346,28)
 liner=skin('Guard • trim',(.139,.109,.124),.76,.351,37)
 led=skin('Guard • eyes',hue,.017,.198,0,.01+on*5.31)
 top=9.368-10.617*(1-level)+.128*sin(t*1.274+j)
 g=T(j*(5.183+.23*level),4.93,top)@Z(-12*j+2*sin(t+j))@X(12-12*level+1.7*cos(t+j))@M.Scale(2.21,4)
 s.sentinel(g,t,3,j,alloy,suit,liner,led)
 for k in (-1,1):
  l=g@T(.527*k,-.059,-4.031)
  loft(l,alloy,[(-1.681,.243,.259),(-1.506,.29,.305),(-.77,.329,.314),(-.414,.386,.412),(0,.319,.3)],10,False,.02)
  ball(l,s.dark,(0,-.164,-.036),(.384,.355,.341),12)
  box(l,suit,(0,-.1,-1.638),(.53,.92,.319),.066)
 p=pt(g,(0,-.74,-1.81))
 if on>.02:lamp('Seismic return',p+V((0,-.73,.171)),183*on,hue,1.031)
 return p,pt(g,(0,-.723,-.067))
def temple(phase,solar):
 # A ruined portico surrounding the hero. Width remains open to the storm.
 s.section='The portico'
 stone=skin('Verde antico',(.031,.049,.051) if not solar else (.304,.279,.213),.35,.499,25)
 darkstone=skin('Labradorite',(.018,.027,.028) if not solar else (.131,.104,.078),.32,.391,17)
 for j in (-1,1):
  for i in range(5):
   x=j*(8.91+1.6*cos(i*1.116));y=7+i*4.35
   h=11.81+4.981*sin(i*3.646+j*.902)+(3 if solar else -1.4)
   g=T(x,y,-.06)
   for z,r,r2,depth,mat in [(0,1.716,1.693,.583,stone),(.526,1.583,1.37,.483,darkstone),(1.002,1.331,.969,h-1.0,stone),(h-.34,1.078,1.017,.325,s.gold),(h,1.281,1.617,.613,darkstone)]:
    cyl(g,mat,(0,0,z),(0,0,z+depth),r,r2,8,.036,False)
   for k in range(8):
    l=g@Z(k*45)
    tube(l,s.gold if solar else s.dark,[(0,-1.331,1.17),(0,-.994,h-.219)],.058)
   if solar:
    tube(g,s.gilt,[(0,-1.358,.788),(0,-1.013,h-.183)],.023,6)
   for k in range(3):
    box(g@Y(4.1*sin(k*1.346)),stone,(j*(2.382+1.521*k),0,2.533+1.482*k),(1.482,1.361,5.613+3.458*k),.062)
 if solar:
  for j in (-1,1):
   for i in range(18):
    h=11.461-i*.487;x=(.549*i+.876)*j
    f=T(x,12,h/2)
    box(f,stone,(0,0,0),(.297,.866,h),.041)
    box(f,s.gilt,(0,-.474,0),(.034,.041,h),.012)
  for i in range(3):
   f=T(0,9.723,5.91);r=6.111+.498*i
   torus(f,s.gold if i%2 else s.core,(0,0,0),r,r,.092 if i%2 else .039,100)
 # Dais with alternating real vertical risers. A narrow, polished metal meridian leads to the throne.
 for i in range(5):
  rad=5.818+i*.723;h=-.039-.225*i
  cyl(I,stone if i%2==0 else darkstone,(0,0,h-.217),(0,0,h),rad,rad,56,.044,False)
  cyl(I,s.gold if solar else s.inlay,(0,0,h-.252),(0,0,h-.209),rad,rad,56,.008,False)
 for r in (2.921,3.081,4.544,4.64,5.476):
  torus(X(90),s.gold if solar else s.inlay,(0,0,0),r,r,.027,82)

