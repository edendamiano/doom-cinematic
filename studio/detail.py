"""Embossed under-mask, cowl brocade and forged mantle clasps."""
from math import pi,tau,sin,cos,floor
import sculpt as s
from sculpt import V,T,Y,Z,tube,ball,plate2,skin
def forge(g):
 # Follow the two planes of the jaw. The flanks fall away into the plated hinge.
 for d in (-1,1):
  def line(m,P,w):
   tube(g,m,[(d*x,-depth,z) for x,depth,z in P],w,6)
  line(s.dark,[(.088,.718,.005),(.161,.689,-.142),(.253,.647,-.232),(.316,.592,-.322),(.297,.594,-.483),(.212,.607,-.602)],[.004,.011,.013,.015,.01,.003])
  line(s.bright,[(.119,.698,-.047),(.18,.684,-.132),(.271,.631,-.231),(.329,.591,-.317)],[.003,.007,.007,.002])
  line(s.dark,[(.002,.724,.173),(.069,.7,.248),(.128,.64,.329),(.174,.597,.399)],[.009,.011,.008,.001])
  line(s.steel,[(.004,.72,-.48),(.146,.699,-.485),(.185,.676,-.512),(.237,.618,-.592)],[.012,.019,.018,.007])
  line(s.plate,[(.002,.689,-.557),(.098,.679,-.565),(.17,.641,-.618),(.175,.626,-.64)],[.017,.02,.02,.006])
  line(s.bright,[(.002,.694,-.575),(.1,.677,-.582),(.157,.646,-.623)],[.006,.008,.002])
  line(s.black,[(.012,.726,-.384),(.158,.701,-.39),(.214,.683,-.412),(.264,.626,-.461)],[.021,.023,.018,.005])
  line(s.mail,[(.092,.714,.118),(.238,.646,.155),(.355,.55,.184),(.412,.501,.161)],[.011,.009,.011,.005])
  plate2(g,s.steel,[(.335,-.163,.591),(.434,-.118,.504),(.453,-.145,.489),(.371,-.236,.553),(.348,-.443,.544),(.318,-.483,.571)],d,.007)
  for x,y,z in ((.388,.539,-.186),(.34,.561,-.396)):
   ball(g,s.bronze,(d*x,-y,z),(.014,.012,.014),9)
def brocade(g,rings):
 # Interpolate on the actual hood, including its deformation as the neck turns.
 ink=skin('Damask • moss on silk',(.78,.645,.397) if s.ivory else (.023,.052,.028),.125,.56,79)
 def point(i,j):
  k=floor(i);v=i-k;l=floor(j);u=j-l
  def cross(a):return V(rings[a][k%80]).lerp(V(rings[a][(k+1)%80]),v)
  return cross(l).lerp(cross(l+1),u)+V((.006*sin(i*tau/80),-.005,.006*cos(i*tau/80)))
 for off,n in ((2.11,0),(3.15,1),(4.21,2),(5.29,3),(6.37,4)):
  for j in range(-10,11):
   h=j*2.6+1.3*(n%2)
   for d in (-1,1):
    coords=[(0,-.47),(.96,-.01),(.655,.268),(.281,.19),(.332,.025),(.61,-.019)]
    tube(g,ink,[point(h+d*a,off+b) for a,b in coords],[.004,.0065,.0065,.004,.004,.002],4)
 for j in (1.53,2.71):tube(g,s.trim,[point(i/2,j) for i in range(-48,49)],.007,5)
def clasp(h):
 # Left disc: the eight fractured rays. The right disc keeps its cross-shaped relief.
 for i in range(8):
  m=h@Y(i*45)
  plate2(m,s.steel,[(-.052,.042,.184),(0,.211 if i%2 else .179,.185),(.052,.042,.184),(0,.001,.194)],1,.004)
  tube(m,s.bright,[(0,-.203,.02),(0,-.19,.193)],[.008,.002],6)
 ball(h,s.inlay,(0,-.197,0),(.059,.017,.059),12)
