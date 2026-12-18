"""Processional figures, gold-veined marble piers, floor steps."""
from relicfx import *
from sculpt import panel
def witnesses(g,k,t):
 s.section='Procession'
 f=g@M.Scale(.976+.046*k,4)
 rows=[]
 for j in range(32):
  u=j/31;row=[]
  for i in range(50):
   a=i*tau/50
   r=.34+.406*u**2+.052*cos(a*11+2*u)*(.517+u)+.027*cos(a*7-.42*u)
   x=r*cos(a)
   row.append((x,.854*r*sin(a),3.036*(1-u)+.034+.075*cos(a*4)*u))
  rows.append(row)
 grid(f,s.cloak,rows,True,False,True,rev=True)
 tube(f,s.gold,rows[-2],.014,6,True)
 loft(f,s.fold,[(2.106,.322,.27),(2.333,.33,.293),(2.831,.45,.338),(3.017,.395,.294),(3.213,.201,.19)],24)
 for z in [2.219,2.371,2.421]:
  tube(f,s.gold,[(.382*cos(x*.10472),.365*sin(x*.10472),z-.036*cos(x*.314)) for x in range(60)],.019,6,True)
 # Covered faces and hands folded over the breastplate.
 h=f@T(0,-.108,3.476)@X(12+3*sin(.618*t+k))@Z(7*k)
 ball(h,s.cloak,(0,.067,.043),(.313,.342,.426),28)
 ball(h,s.fold,(0,-.114,0),(.289,.277,.374),22)
 ball(h,s.onyx,(0,-.234,-.034),(.243,.233,.303),20)
 for j in [-1,1]:
  plate2(h,s.inlay,[(0,.205,.425),(.193,.114,.373),(.153,-.185,.399),(0,-.301,.458)],j,.012)
  plate2(h,s.gold,[(0,.207,.439),(.129,.136,.426),(.053,-.098,.476),(0,-.168,.497)],j,.016)
  plate2(h,s.onyx,[(0,.061,.472),(.176,.096,.445),(.152,.051,.439),(0,.028,.484)],j,.006)
  tube(h,s.cloak,[(.02*j,-.338,.416),(.248*j,-.293,.167),(.293*j,-.296,-.223),(.452*j,-.145,-.548)],[.081,.072,.071,.123],10)
  a=V((.397*j,0,2.901));b=V((.556*j,-.115,2.341));q=V((.035*j,-.502,2.632+.073*j))
  ball(f,s.cloak,a,(.239,.256,.272),16)
  cyl(f,s.cloak,a,b,.214,.148,16,.048)
  ball(f,s.fold,b,.149)
  cyl(f,s.cloak,b,q,.201,.11,16,.018)
  cyl(f,s.gold,b.lerp(q,.736),b.lerp(q,.841),.145,.138,14,.012)
  ball(f,s.inlay,q,(.083,.061,.104),12)
  for z in range(3):
   tube(f,s.cloak,[(.566*j,0,2.98+.058*z),(.34*j,-.312,2.911+.047*z),(0,-.376,2.816+.045*z)],.055,8)
  tube(f,s.gold,[(.34*j,-.306,3.079),(.234*j,-.373,2.891),(0,-.401,2.742)],.021,6)
 gem(f@T(0,-.431,2.767),.098,s.gilt,s.gold)
def apse():
 s.section='The last hall'
 for j in [-1,1]:
  for k in range(4):
   h=T(j*(6.818+.385*k),2.311+2.36*k,0)
   for z,r,ma in [(.113,.84,s.gold),(.303,.72,s.fold),(1.427,.63,s.gold),(7.868,.65,s.gold),(8.027,.71,s.fold),(8.255,.882,s.gold)]:
    cyl(h,ma,(0,0,z),(0,0,z+.146),r,r-.043,12,.025,False)
   cyl(h,s.cloak,(0,0,.393),(0,0,8.33),.596,.51,16,.034,False)
   for i in range(8):
    tube(h@Z(i*45),s.gold,[(0,-.61,.413),(0,-.527,7.924)],.024)
   cyl(h,s.fold,(0,0,8.336),(0,0,12.56),.751,.753,12,.02,False)
 for i in range(4):
  box(I,s.cloak,(0,-3.136-i*.411,-.162-i*.174),(10+i*.674,.449,.214),.034)
  box(I,s.gold,(0,-3.356-i*.411,-.088-i*.174),(10+i*.674,.046,.031),.008)

