"""The drifting shrouds around the impact and the shell of revolving basalt."""
from relicfx import *
from sculpt import bone,panel
def spirit(g,t,scale,amount=1):
 s.section='The unquiet'
 smoke=skin('Mourning silk',(.0034,.0063,.0091),.04,.714,45)
 ash=skin('Ash',(.041,.064,.067),.579,.466,42)
 h=g@M.Scale(scale,4)
 # Skull and shadowed visor below an ash-coloured hood.
 ball(h,smoke,(0,0,.12),(.264,.258,.336),20)
 loft(h,ash,[(-.175,.097,.082,0,-.155),(-.048,.154,.105,0,-.18),(.114,.194,.117,0,-.133),(.247,.121,.12,0,-.111)],10,False)
 for j in [-1,1]:
  plate2(h,s.black,[(.014,.056,.289),(.157,.126,.236),(.122,.012,.253),(.056,.009,.286)],j)
  ball(h,s.fx,(j*.071,-.289,.052),(.035,.025,.014),9)
  joint=V((j*.278,0,-.254));elbow=V((j*.523,-.12+.136*sin(t),-.622+.255*cos(t+j)))
  hand=V((j*(.568+.217*sin(t+j*.16)),-.722,.174+.213*cos(t*2+j)))
  cyl(h,smoke,joint,elbow,.192,.087,10)
  cyl(h,ash,elbow,hand,.093,.036,10)
  for num in range(4):
   x=(num-1.5)*.045;v=hand+V((x,-.051,.041))
   tube(h,ash,[hand,v,v+V((x,-.073,.126)),v+V((x,-.16,.121))],[.033,.032,.024,.004],5)
 # Cloth strips sweep with the air, shortening into separate black filaments.
 for j in range(15):
  path=[];edge=[];spread=[]
  for a in range(25):
   k=a/24;ang=j*tau/15+.611*sin(4*k+t*.71)+2.416*k
   r=(.253+.185*sin(1.96*pi*k)**2)*(1-k)**.55
   u=.051+.397*k**.72*sin(6.27*k+t)-.446*k**2
   p=V((r*cos(ang)+u,.328*k+.169*sin(ang),-.063-k*(1.775+.447*sin(11*j+t*.51))))
   path.append(p);spread.append((.129 if j%2 else .164)*(1-k)**.9+.002)
   edge.append(pt(h,p+V((.087,-.077,0))))
  tube(h,smoke,path,spread,6)
  if j%5==1:stream(edge,.013,s.fx,.103)
def shield(g,r,t,advance=0):
 # Splintered semicircles cast shadows, then fire forwards along the line of sight.
 mat=skin('Riven basalt',(.047,.068,.066),.571,.332,29)
 for j in range(26):
  a=t*(1 if j%2 else -.49)+tau*(j//2)/13
  radius=r*((.971 if j%2 else .72)+.063*sin(8*j+t)+.421*advance)
  k=(j*11%19)/19
  p=V((radius*cos(a),.193*sin(a*4)+.2*k-advance*(1.8+k*3.72),radius*sin(a)))
  h=g@T(*p)@Y(90-a*57.2958)@X(37*sin(t+j*7)+94*advance)
  w=r*(.127+.062*k)
  row=[(-1.04,-.13),(-.65,-.36),(.71,-.41),(1.01,-.12),(.692,.38),(-.779,.429)]
  plate2(h,mat,[(x*w,z*w*1.46,.065+w*.151*sin(x+2*z)) for x,z in row],1,.021)
  tube(h,s.inlay,[(-w,-.087,0),(-.672*w,-.13,-.371*w),(w*.584,-.147,-.307*w),(w,-.091,0)],.021)
  tube(h,s.fx,[(-w*.87,-.163,0),(0,-.146,w*.116),(w*.641,-.174,-w*.071)],[.005,.018,.004])

