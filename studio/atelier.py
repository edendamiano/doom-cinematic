"""Inset eyes and the chased relief of the coronation armour."""
import sculpt as s
from sculpt import V, T, X, Y, Z, tube, ball, skin, cyl, torus, grid
from math import pi,tau,cos,sin,exp
def eyes(h):
 # A narrow aperture, light caught by the moist lower rim. The lids occlude both ends of the iris.
 lid=skin('Eyelid',(.015,.006,.004),.04,.62,60)
 sclera=skin('Reflected sky',(.037,.023,.017),.02,.44,0,.012)
 moss=skin('Dark iris',(.016,.078,.049),.1,.22,0,.138)
 for d in (-1,1):
  m=h@T(.229*d,-.648,.056)@Z(d*25.3)@Y(-d*12)
  arc=[]
  for k in range(39):
   u=k/38;x=(u-.5)*.19;t=sin(u*pi)**.74
   arc.append([(d*x,.027*(u-.5)**2-.0084*t,.008*t+t*(v/8-.5)*.044-.004*cos(u*pi)) for v in range(9)])
  grid(m,sclera,arc,False,False,True,rev=d<0)
  for top in [0,8]:
   line=[V(r[top]) for r in arc]
   o=1 if top else -1
   tube(m,lid,[p+V((0,-.004,o*.012)) for p in line],[.007+(.011 if top else .008)*sin(pi*k/38) for k in range(39)],7)
   tube(m,s.black,[p+V((0,-.011,o*.002)) for p in line],.0031 if top else .0016,5)
   tube(m,lid,[p+V((0,.002,o*.027)) for p in line],.0032,5)
  ball(m,moss,(.001,-.011,.007),(.031,.005,.018),24)
  ball(m,s.black,(.003,-.016,.009),(.017,.002,.013),16)
  ball(m,s.visor,(-.009,-.019,.011),(.0034,.002,.0027),10)
  tube(m,s.plate,[(d*-.009,-.015,-.011),(d*.002,-.014,-.011),(d*.049,-.014,-.004)],[.0004,.0012,.0003],4)
def edging(h,rings):
 # The hood has continuous rails cut on the bias, and a single, recessed line of stitches.
 def curve(f):
  j=int(f);q=f-j
  return [V(x).lerp(V(y),q)+V((.0046*sin(i*tau/80),-.003,.005*cos(i*tau/80))) for i,(x,y) in enumerate(zip(rings[j],rings[j+1]))]
 for k in [1.841,2.33]:tube(h,s.trim,curve(k),.0037,5,True)
 hem=curve(2.077)
 for k in range(-21,21):
  for m in range(3):
   a=hem[k].lerp(hem[k+1],m/3);b=hem[k].lerp(hem[k+1],(m+.62)/3)
   tube(h,s.trim,[a,b],.0023,4)
def jewel(g):
 # Four tapered braces converge on a faceted, enamelled central stud.
 from relic import gem
 for d in [-1,1]:
  p=[(d*.059,-.748,5.183),(d*.214,-.822,5.231),(d*.402,-.853,5.285),(d*.623,-.779,5.378),(d*.781,-.672,5.464)]
  tube(g,s.gold,p,[.028,.027,.027,.019,.008],8)
  tube(g,s.bright,[(x,y+.007,z-.063) for x,y,z in p],[.013,.018,.019,.016,.006],6)
  q=[(d*.046,-.727,5.031),(d*.129,-.745,4.958),(d*.253,-.718,4.841),(d*.316,-.686,4.739)]
  tube(g,s.gold,q,[.032,.024,.018,.003],8)
 g=g@T(0,-.772,5.102)
 cyl(g,s.plate,(0,0,0),(0,.099,0),.157,.13,8)
 torus(g,s.gold,(0,-.034,0),.166,.166,.022,8)
 gem(g@T(0,-.058,0),.131,s.eye,s.gold)
