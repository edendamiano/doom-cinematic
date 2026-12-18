"""Curved light paths, falling masonry and tributaries of the returning charge.
All paths are constructed in world space. Each mote follows one continuous orbit."""
import sculpt as s
from sculpt import V,M,T,Y,Z,X,tube,pt,skin,loft
from math import sin,cos,tau,pi,exp
from relic import ramp,gem,A,G
from shades import spirit

def arc(p,q,ph,k,width,side):
 p=V(p);q=V(q);line=[]
 for i in range(41):
  u=i/40
  d=sin(pi*u)
  a=2.1*ph+u*(1.53+.274*side)+side*pi
  bend=V((.24*sin(a+3*u)+.065*sin(37*u+3*a)+.057*sin(77*u+a),.26*cos(a),.21*cos(a+3*u)+.048*cos(49*u-ph)+.065*sin(89*u+a)))
  line.append(p.lerp(q,u)+bend*d*k)
 s.stream(line,width*k,s.core,4.2*width*k)
 for j in (11,19,28):
  path=[]
  for h in range(9):
   f=h/8
   a=1.8*ph+.31*j+.9*f
   path.append(line[j+h]+f*k*V((.331*sin(a)+.07*cos(h+ph),.15,.22*cos(a)+.06*sin(h*3-ph))))
  s.stream(path,width*.452*k,s.plasma,width*1.7*k)
def crescents(g,w,h,t,energy,thick=.018,n=3):
 for i in range(n):
  trail=[];alpha=[]
  for j in range(39):
   v=j/38;a=i*tau/n+.64*t+v*(tau/n)*.746
   r=.98+.057*sin(3*a+t)+.04*i
   point=V((cos(a)*w*r,.19*cos(3*a+t),sin(a)*h*r))*energy
   trail.append(pt(g,point))
   alpha.append(.121*energy*(.01+sin(v*pi)))
  s.stream(trail,thick*energy,s.lum if not i else s.plasma,0)
  s.beam(trail,alpha,.374)
  s.ball(s.I,s.gilt if i else s.lum,trail[33],.033*energy,8)
def shard_surge(t,k,u):
 # Fragments rise at staggered times before a single, outward pressure pulse.
 stone=skin('Marble • basalt fragments',(.043,.049,.052),.32,.431,39)
 brass=skin('Sunlit cut face',(.206,.19,.099),.486,.392,56)
 thrust=ramp(.496,.678,u)
 for d in (-1,1):
  for i in range(15):
   f=(i*.618+d*.21)%1
   lift=ramp(.113+.153*f,.382+.088*f,u)*(1-ramp(.688+.033*f,.888+.044*f,u))
   if lift<.08:continue
   k1=.113+.151*f if i%4==0 else .066+.094*f
   a=2.399*i+t*.487+d
   z=.183+(1.071+4.702*f)*lift+.143*sin(a)+thrust*(.358-.42*f)
   x=d*(2.207+.354*sin(a)+.386*f+.518*thrust)*(.709+.291*lift)
   y=.52+1.739*cos(a)-2.59*thrust
   p=V((x,y,z));h=T(*p)@X(51*t+53*i)@Y(71*t-37*i)@Z(63*i-84*t)
   r=k1*lift*(1+.521*thrust)
   loft(h,stone if i%3 else brass,[(-1.31*r,.281*r,.473*r),(-.028*r,.862*r,1.19*r),(.583*r,.917*r,.812*r,.183*r),(.938*r,.411*r,.231*r)],5,False,.009)
   tube(h,s.fx if i%3 else s.gilt,[(-.61*r,-.702*r,0),(.186*r,-1.184*r,.193*r),(.791*r,-.687*r,.445*r)],.016*lift,5)
   if i%2==0:
    s.beam([p-V((d*.19*thrust,-.671*thrust,.452)),p-V((0,0,.271)),p],[.001,r*.61,r*.18],.362)
def add(name,u,t,v,k,hands,rgb):
 s.section='Sorcery / '+name
 l,r=[pt(hands[j],(0,-.227,.272)) for j in (-1,1)]
 if name=='aegis' and v>.036:shard_surge(t,v,u)
 if k<.052:return
 if name=='bolt':
  # Split at the gauntlet, channel the stolen charge down the bracer, release in green.
  tip=pt(hands[1],(-.149,-.033,.936))
  shift=ramp(.368,.618,u)
  x=tip.x
  p=V((1.892,-1.237,3.137+.417*shift))
  arc(tip,tip.lerp(p,k),t,k,.033,-1)
  arc(p,p.lerp((2.94,.172,1.348),k),t,k,.024,1)
  crescents(T(*tip)@Z(-19),1.061,.883,-t,k,.021,4)
  for j in range(14):
   f=(j*.618+.302*t)%1
   a=1.731*t+7.326*j
   mid=tip.lerp(p,f)+V((.71*sin(a),.422*cos(a),.18*cos(2*a)))
   k1=max(0,sin(pi*f))*k
   s.stream([mid+V((0,0,.234)),mid,mid+V((0,0,-.073))],.023*k1+.001,s.frost if j%3 else s.gilt,0)
  if shift>.01:
   s.halo(p,.602*k,G,k*.31*shift)
   s.lamp('Return stroke',p,21*k*shift,G,.672)
 if name=='legion':
  for d,p in zip((-1,1),(l,r)):
   c=V((d*2.411,.482,4.647))
   # Narrow optics at the wrists. Hold the silhouette open between the mask and the colossi.
   crescents(T(*c)@X(64)@Z(d*13),1.134,1.271,d*t,k,.027,4)
   for i in range(11):
    f=(i*.618+t*.213)%1
    a=t*d+.89*i
    point=V((d*(2.402+.895*cos(a)),1.028+.371*sin(a),3.61+2.34*f))
    h=.06*k*max(.01,sin(pi*f))
    gem(T(*point)@Y(d*34),h,s.plasma if i%2 else s.gilt,s.gold)
   arc(p,p.lerp(V((d*2.493,.743,5.921)),k),t,k,.022,d)
 if name=='aegis':
  for d,p in zip((-1,1),(l,r)):
   crescents(T(*p)@Z(d*21),1.227,1.19,d*t,k,.022,3)
   s.flare(p+V((0,-.326,.03)),.381*k,G,.74*k)
  for j in range(2):
   pts=[]
   for i in range(53):
    a=i/52*pi
    pts.append(V((3.198*cos(a)*k,.83+.53*sin(a),2.056+4.801*sin(a)*k+.087*sin(7*a+t+j*pi))))
   s.stream(pts,k*(.023 if j else .012),s.gilt if j else s.fx,.124*k)
 if name=='relic':
  a=r+V((.061,-.011,.353+.321*k))
  crescents(T(*a)@X(59)@Y(23),1.099,.92,-1.17*t,k,.019,2)
  for j in range(2):
   path=[]
   for i in range(57):
    f=i/56;ang=1.903*t+j*pi+f*tau
    path.append(a+V((cos(ang)*(.263+.379*f),.591*sin(ang),1.875*(f-1)+.119*cos(2*ang)))*k)
   s.stream(path,.019*k,s.gilt if j==1 else s.plasma,.133*k)
 if name=='shade':
  # A second, more distant silhouette rises in counterpoint.
  k2=ramp(.243,.456,u)*(1-ramp(.551,.796,u))
  if k2>.075:
   x=2.296+.232*sin(t)
   p=V((x,1.204,3.123+2.838*k2))
   spirit(T(*p)@Z(-29)@Y(17),-t,.898*k2)
   s.halo(p+V((0,.431,.023)),.892*k2,(.814,.067,.006),.348*k2)
   s.lamp('Cinders',p+V((.463,-.661,-.531)),13*k2,rgb,.739)
  for d in (-1,1):
   for i in range(3):
    trail=[]
    for j in range(39):
     f=j/38;a=f*5.416+i*1.989+d*t
     trail.append(V((d*(1.311+1.482*f+.451*cos(a)),.93*sin(a),.491+5.12*f*k+.344*sin(a))))
    s.stream(trail,.021*k,s.fx if i else s.gilt,.237*k)
    s.tube(s.I,s.onyx,[(p.x+.048,p.y+.056,p.z+.021) for p in trail],[.107*k*sin(pi*j/38)+.003 for j in range(39)],6)
  s.motes((0,.82,3.391),39,3.04*k,t,.829,True)
 if name=='ascend':
  e=ramp(.254,.402,u)*(1-ramp(.607,.773,u))
  if e>.037:
   g=T(0,1.361,4.321)
   crescents(g,2.891,2.93,t,e,.018,6)
   crescents(g,3.031,3.055,-t,e,.029,4)
   for j in range(26):
    a=tau*j/26+t*.291
    h=g@Y(a*180/pi)
    gem(h@T(0,-.279,2.917*e),(.07+.058*sin(14*a)**2)*e,s.gilt,s.gold)
   for p in (l,r):s.flare(p,.463*e,A,.629*e)
   s.halo((0,1.581,5.238),2.633*e,A,.336*e)
def audience(t,k,p):
 if k<.02:return
 crescents(T(*p)@Y(-14),.595,.621,-1.27*t,k,.014,4)
 for j in range(4):
  a=j*pi/2+t
  q=p+V((cos(a)*.453,0,.518*sin(a)))*k
  gem(T(*q)@Y(a*180/pi),.067*k,s.gilt,s.gold)
 for d in (-1,1):
  path=[]
  for j in range(47):
   f=j/46;a=t*1.46+f*6.22+d
   path.append(V((d*(2.381+.51*cos(a)+.238*f),.392+.772*sin(a),.471+4.891*f)))
  s.stream(path,.016*k,s.gilt,.138*k)

def transmute(amount):
 # Move a softly lit seam along the actual world-space height of the drapery.
 # The edge is warped by the same woven grain as the material beneath it.
 if not .01<amount<.995:return
 for mat,emerald,alabaster in (
  (s.cloak,(.012,.044,.022),(.81,.786,.704)),
  (s.fold,(.0035,.024,.01),(.441,.387,.307)),
  (s.shroud,(.0017,.008,.004),(.293,.26,.196)),
  (s.trim,(.031,.072,.041),(.95,.83,.54)),
  (s.lat,(.055,.098,.057),(.38,.307,.17)),
  (s.velvet,(.008,.031,.021),(.626,.611,.571))):
  nt=mat.node_tree;new=nt.nodes.new;link=nt.links.new
  shader=nt.nodes.get('Principled BSDF')
  pos=new('ShaderNodeNewGeometry')
  xyz=new('ShaderNodeSeparateXYZ');link(pos.outputs['Position'],xyz.inputs[0])
  height=new('ShaderNodeMapRange');height.clamp=True
  height.interpolation_type='SMOOTHERSTEP'
  z=9.6-11.3*amount
  height.inputs[1].default_value=z-2.27;height.inputs[2].default_value=z+2.27
  link(xyz.outputs['Z'],height.inputs[0])
  c=new('ShaderNodeValToRGB');link(height.outputs[0],c.inputs[0])
  cr=c.color_ramp;cr.elements[0].color=(*emerald,1);cr.elements[1].color=(*alabaster,1)
  cr.elements.new(.17).color=(.088,.145,.086,1)
  cr.elements.new(.51).color=(.864,.524,.169,1)
  mix=new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.173
  noise=next(n for n in nt.nodes if n.type=='TEX_NOISE')
  link(c.outputs[0],mix.inputs[1]);link(noise.outputs['Fac'],mix.inputs[2])
  link(mix.outputs[0],shader.inputs['Base Color'])
