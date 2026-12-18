"""The twelve pieces of the broken crown. Geometry shared between the pet and film."""
from math import sin,cos,pi,tau,sqrt
import sculpt as s
from sculpt import V,M,pt,T,X,Y,Z,grid,box,ball,loft,tube,cyl,skin,plate2
G=(.002,.912,.184);B=(.021,.36,1.);A=(1,.548,.085)
def smooth(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def ramp(a,b,i):return smooth((i-a)/(b-a))
def lerp(a,b,u):return a+(b-a)*u
def arcp(g,ma,p,r,ax,ay,lo,hi,w):
 tube(g,ma,[(p[0]+ax*r*cos(t),p[1]+ay*r*cos(t),p[2]+r*sin(t)) for t in [lo+(hi-lo)*i/44 for i in range(45)]],w,6)
def gem(g,r,glow,trim):
 g=g@M.Scale(r,4)
 loft(g,glow,[(-1,.003,.003),(-.218,.49,.32),(0,.545,.37),(.365,.385,.29),(1,.013,.013)],5,False,.007)
 h=g@T(0,-.018,0)
 for j in (-1,1):
  tube(h,trim,[(0,0,-1.056),(j*.55,-.106,-.081),(j*.528,-.141,.117),(0,-.01,1.057)],.042,6)
  tube(h,s.bright,[(0,-.297,-.733),(j*.254,-.368,.054),(0,-.26,.75)],[.004,.016,.001],5)
def diadem(g,scale,breakup,t,charge=1,hue=G,spin=0):
 # Curved faceted band in twelve segments. Jump cuts keep the same centre jewel.
 s.section='Crown • fracture'
 g=g@Z(spin)@M.Scale(scale,4)
 bronze=skin('Diadem • electrum',(.838,.424,.085),.84,.216,54)
 enamel=skin('Diadem • verdigris',(.009,.026,.024),.67,.304,41)
 lum=skin('Diadem • current',hue,.36,.216,0,charge*3.481+.049)
 glint=skin('Diadem • line',(.98,.576,.209),.506,.17,0,.213+charge*.989)
 for i in range(-6,6):
  a=i*30;d=breakup
  h=g@Z(a)@T(.058*d*sin(1.7*i+t),-1-d*(.235+.11*cos(i*2.19)),d*(.278*sin(i*1.81+t)+.105*sin(i*4-.81*t)))@X((19*sin(i*1.452+t*.943))*d)@Y(d*21*cos(i*3.48+.952*t))@Z(d*11*sin(i*4.16+t))
  def point(u,z,y):
   return (sin(.254*u)*(1+y),1-cos(.254*u)*(1+y),z)
  for z1,z2,dep,mat in [(-.228,.146,.012,bronze),(-.167,.061,.046,enamel),(-.211,-.182,.068,glint),(.066,.119,.069,bronze),(-.26,-.224,.035,bronze)]:
   rows=[]
   for z,depth in [(z1,dep),(z2,dep),(z2,-.076),(z1,-.076),(z1,dep)]:
    rows.append([point(j/5,z,depth) for j in range(-5,6)])
   grid(h,mat,rows,False,False,False,.006)
  ht=.313 if i%2 else .67 if abs(i)!=2 else .849
  if not i:ht=1.046
  for j in (-1,1):
   plate2(h,bronze if j==1 else s.gold,[(0,.005,.13),(.256,.116,-.022),(.129,ht*.478,.002),(0,ht,-.119)],j,.007)
   plate2(h,enamel,[(.023,.095,.133),(.142,.157,.061),(.023,.723*ht,-.028)],j,.003)
   tube(h,glint,[(j*.242,0,.076),(j*.128,-.015,.425*ht),(0,.111,ht)],[.015,.012,.001],5)
   ball(h,bronze,(j*.195,-.049,-.043),.028,8)
  tube(h,glint,[(0,-.136,.062),(0,-.079,.34*ht),(0,.109,ht)],[.014,.014,.001])
  gem(h@T(0,-.143,.07 if i==0 else -.007),.356 if i==0 else .161 if i%2==0 else .083,lum,bronze)
  if d>.03 and charge>.06:
   a=pt(h,(.228,-.013,-.12));b=pt(h,(.341+.184*d,-.027,-.101+d*.093))
   tube(s.I,lum,[a,a.lerp(b,.36)+V((0,0,.037)),b],[.009,.016,.001])
 return pt(g,(0,-1.148,.063))
def arc(g,r,t,color,n=2,ax=1,ay=.38,layer=0):
 for j in range(n):
  path=[]
  for i in range(57):
   k=i/56;q=t+j*tau/n+tau/n*.926*k
   d=r*(.931+.105*k+.012*sin(3*q+t))
   path.append(pt(g,(cos(q)*d*ax,sin(q)*d*ay,sin(q)*d+.043*sin(q*6+layer))))
  s.stream(path,.018+.014*(j%2),s.fx if j%2 else s.core,.17)
def splinters(g,t,r,n=24,up=0):
 for j in range(n):
  a=j*2.39996+t*(.71+.111*(j%5));h=.052+.121*((j*11)%17)/16
  p=(r*(.711+.38*sin(j*9))*cos(a),.26*sin(4*a),r*(.733+.36*sin(j*3))*sin(a)+up)
  q=g@T(*p)@Y(-a*57.296+108)@Z(j*4.7+t*88)
  loft(q,s.gilt if j%4 else s.core,[(-h*.76,.002,.002),(0,h*.282,h*.132),(h,.001,.001)],4,False)

