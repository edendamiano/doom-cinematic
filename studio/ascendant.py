"""Doom • the twelve shards. Miniature action beats for the desktop atlas."""
from shades import *
def nebula(pos,r,t,colour=G,scale=.7):
 # Layered ion cloud: the small flares move along a slanted, fractured ellipse.
 p=V(pos)
 for k in range(7):
  a=t+k*.874;v=p+V((cos(a)*.598*r,.111,sin(a)*.424*r))
  halo(v,r*(.32+.131*sin(k+2*t)),colour,.427*scale)
 halo(p,r,colour,.417*scale)
def arch(g,r,t,n,wide=.76):
 for j in range(n):
  a=t+tau*j/n
  h=g@Y(a*57.2958)
  d=(.084+.023*sin(5*j+t))*r
  z=r+.061*sin(5*a)
  plate2(h,s.gold,[(-d,z,.014),(0,z+.346*d,.021),(d,z,.016),(.374*d,z-.575*d,.021),(-.351*d,z-.57*d,.021)],1,.006)
  tube(h,s.gilt,[(-.742*d,-.032,z-.017),(0,-.037,z-.001),(.742*d,-.032,z-.012)],.012,5)
  if j%3==0:gem(h@T(0,-.062,z),.089*r,s.core,s.gold)
def relic_hover(g,t,c,col):
 h=g[1];pt1=pt(h,(0,-.307,.297))
 if c==6:c=0
 r=(.191,.416,.577,.289)[c]
 p=pt1+V((.171,.072,(.29,.532,.643,.441)[c]))
 # The crown rises, mends briefly and breaks into sparks again.
 if c==0:
  s.plasma_flame(pt1,.684,t,G)
  gem(T(*p)@Y(-19),.195,s.plasma,s.gold)
  return
 s.plasma_flame(pt1,.686,t,G)
 jwl=diadem(T(*p)@X(9)@Y((0,-10,4,7)[c]),r,(.112,.918,.112,1.045)[c],t,.85,G,21-10*c)
 lamp('Waxing relic',p+V((-.254,-.227,.21)),9,G,.292)
 nebula(p,r*1.48,t,G,.57)
 if c==2:
  arc(T(*p)@X(11),.761,t,G,3,1,.3);splinters(T(*p),t,.872,12)
 for j in (-1,1):
  s.bolt(pt(h,(j*.161,-.176,.472)),jwl,.021,.176,1)
def omen(c,t):
 if c==0:return
 s.section='Sovereign • coronation'
 p=V((0,-.066,6.498))
 q=diadem(T(*p)@X(5)@Y([0,9,0,-4][c]),.769,[0,.621,.011,.173][c],t,.72,G,[-11,-9,0,5][c])
 halo(q,.35,G,.344)
 lamp('Corona',q+V((0,-.21,.191)),9,A,.188)
 for side in (-1,1):
  # Aisle-side lights follow the marble steps and continue into the arch.
  path=[]
  for k in range(54):
   v=k/53;a=(.11+2.12*v)
   path.append((side*(1.56+1.061*sin(a)),.407,7.603-5.89*v))
  stream(path,.023,s.gilt,.17)
  for j in range(9):
   v=j/8;x=side*(2.063+1.092*sin(v*pi));z=1.195+5.464*v
   hh=T(x,.606,z)@Y(side*(17+24*v))
   gem(hh,.093+.071*sin(j+t),s.gilt,s.gold)
  if c==2:
   for j in range(9):
    f=j/8;a=.338+f*1.417
    h=T(1.176*side,.371,4.782)@Y(a*side*57.2958)
    l=.389+.586*abs(sin(j*2.4+.391))
    tube(h,s.gold,[(0,0,1.387),(.046*side,0,1.745),(0,0,1.414+l)],[.068,.098,.001],6)
    tube(h,s.core,[(0,-.073,1.408),(.08*side,-.086,1.724),(0,0,1.416+l)],[.012,.022,.001],5)
  for k in range(2):
   v=V((side*(2.261+.549*k),.19,1.111))
   s.motes(v,16,.672,t*side+k,1.195,True)
def story(row,c,t,hands,chest,rgb):
 s.section='Oath • effects'
 if row==0:relic_hover(hands,t,c,rgb)
 if row in (9,10):relic_hover(hands,0,0,G)
 if row==3:
  p=pt(hands[1],(-.149,-.033,.957));pal=pt(hands[1],(0,.223,.206))
  if c in (1,2):
   q=V((p.x+.113,p.y+.317,p.z-.083))
   gate(T(*q)@Z(27),.776+.07*c,t*26,True)
   for j in (0,1):
    path=[]
    for i in range(52):
     v=i/51;a=-2.037+4.466*v
     path.append((q.x+(.974+.158*j)*cos(a),q.y+.173,q.z+(.983+.116*j)*sin(a)))
    stream(path,.019,s.core,.255)
   s.bolt(p+V((0,.437,.133)),(3.429,-1.465,3.832),.039,.076,2)
   s.bolt(pal,(2.443,-1.615,4.647),.026,.076,1)
   nebula(q,.864,t,B,.517)
   if c==2:
    for j in range(3):
     gem(T(2.49-.447*j,-1.47,5.15-.54*j)@Y(31*j),.151,s.gilt,s.gold)
  if c==3:
   s.emission(G);s.scintilla(G)
   s.bolt(p,pal,.037,.24,2)
   gate(T(*pal)@Z(12),.457,32,True)
   q=pt(chest,(.316,-.788,4.718))
   s.bolt(pal,q,.043,.101,2)
   diadem(T(*q),.51,.431,t,.798,G,5);nebula(q,.826,t)
   lamp('Return flash',q,24,G,.411)
 if row==4:
  if c in (1,2):
   h=T(0,1.507,5.148)
   wings(h,2.611,t,.841 if c==1 else 1,True)
   for j in (-1,1):
    for k in range(10):
     x=j*(1.343+.171*k);z=1.87+3.97*((k*5)%11)/11
     v=V((x,.115,z))
     stream([v,v+V((j*.072,.062,.301)),v+V((j*.125,.04,.796+.409*sin(t+k)))],.022 if k%2 else .014,s.gilt,.173)
   # The separated crown rises behind the cowl and clears both eye sockets.
   for side in (-1,1):
    for i in range(3):
     x=(1.201+.341*i+.204*(2-c))*side
     z=7.49-.4*i-.254*(2-c)
     h=T(x,.173,z)@Y(21*side+i*14*side)
     gem(h,.229+.03*i,s.gilt,s.gold)
     halo((x,0,z),.311,A,.31)
   wave(T(0,-.053,1.81),2.818,t,.033,.531,3,1.34)
  else:
   for j in (-1,1):
    nebula((j*1.283,-.584,.815),.648,t,G,.567)
    if c==0:
     pos=V((j*1.904,.123,2.143))
     spirit(T(*pos)@Y(39*j)@Z(-37*j),t+j,.927)
     s.bolt(pos,pt(hands[j],(0,-.22,.23)),.024,.153,2)
 if row==5 and c<3:
  # An apparition peels out of the failed red seal and contracts to embers.
  p=pt(hands[-1],(0,-.211,.134))
  g=V((-2.334-.191*sin(t),.269,[5.727,6.419,3.421][c]))
  spirit(T(*g)@Y([-12,-32,-61][c])@Z(28),t,[.771,1.197,.716][c])
  s.bolt(p,g,.026,.183,1)
  for j in range(5):
   path=[]
   for k in range(24):
    v=k/23;w=sin(v*pi)
    path.append(p.lerp(g,v)+V((w*.513*sin(6*v+t+j*.617),.151*w,w*.394*cos(j+t+3*v))))
   stream(path,.016 if j==2 else .009,s.fx if j%2 else s.onyx,.109)
  halo(g,.61,(.224,.013,.005),.33)
 if row==6:
  p=pt(chest,(0,-.899,4.686))
  q=diadem(T(*p)@X(7),.526,.671-.178*c,t,.816,G,11-5*c)
  lamp('Command',q+V((0,-.31,0)),13,G,.358)
  for j in (-1,1):
   v=pt(hands[j],(0,-.191,.201))
   s.bolt(q,v,.021,.108,1)
   if c>=2:
    p0=V((j*2.417,2.82,6.08+.153*(c-2)))
    g=T(*p0)@Z(-12*j)
    gate(g,1.134,t*38*j,True)
    arc(g,1.337,2*t*j,G,3,1,.1)
    lamp('Arc rim',p0+V((0,.417,.17)),61,G,.533)
   if c==3:
    for a in range(3):
     base=V((j*(1.948+.441*a),.015,1.265+.281*a))
     s.bolt(v,base,.028,.087,1)
     s.motes(base,12,.397,t+j,.43,True)
 if row==7:
  if c==0:
   s.levitate(0,t)
   p=V((0,-2.154,4.43))
   q=diadem(T(*p)@X(3),.761,.292,t,1,G,3)
   for j in (-1,1):
    s.bolt(q,pt(hands[j],(0,-.173,.159)),.051,.16,2)
   h=T(*p)
   shield(h,1.258,t)
   gate(h,1.451,t*14,True)
   arc(h,1.625,t,G,4,1,.1)
   nebula(p,.913,t,G,.618)
   lamp('Telic',q+V((0,.445,0)),34,G,.427)
  else:
   s.storm(hands,chest,c,t,G)
  if c==1 or c==2:
   if c==1:
    for side in (-1,1):
     p=pt(hands[side],(0,-.236,.214))
     shield(T(*p)@Z(24*side),.981,t)
    wave(T(0,0,1.288),2.556,t,.034,.513,2,1.786)
   else:
    p=pt(hands[-1],(0,-.208,.183))
    q=V((-2.229,.123,6.471))
    spirit(T(*q)@Y(-21)@Z(32),t,1.189)
    s.bolt(q,p,.044,.126,1)
    halo(q,.829,G,.446)
  if c==3:
   p=pt(hands[1],(-.13,-.036,.803))
   for j in [-1,1]:
    a=V((-1.831+.733*j,-.58,5.919-.51*j))
    s.bolt(pt(hands[-1],(0,-.159,.096)),a,.027,.15,1)
   wave(T(0,.286,1.033),2.406,t,.021,.512,2,1.741)

