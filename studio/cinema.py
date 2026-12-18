"""Crownfall • continuous 24 fps camera and articulated motion, measured in world space."""
import time, random,sys,os,json,math
from pathlib import Path
import bpy
from bpy_extras.object_utils import world_to_camera_view
import sculpt as s
from relic import *
from sculpt import I,lamp,head,leg,torso,arm,cloakmesh,skirt,pt,skin,loft,torus
def vlerp(a,b,u):
 return V(a).lerp(V(b),u)
def camera(src,dst,lens,roll=0,focus=None,fstop=2.8):
 cam=s.scene.camera
 cam.data.type='PERSP';cam.data.lens=lens;cam.location=src
 cam.rotation_euler=((V(dst)-V(src)).to_track_quat('-Z','Y').to_matrix().to_4x4()@Z(roll)).to_euler()
 if focus!=None:
  dof=cam.data.dof;dof.use_dof=True;dof.focus_distance=(V(focus)-V(src)).length;dof.aperture_fstop=fstop*.15;dof.aperture_blades=7
def setlight(white=False,charged=False,col=G):
 s.materials(white,charged)
 s.emission(col);s.scintilla(col)
 factors=dict(Softbox=.46,Platinum=.324,**{'Edge L':1.185,'Edge R':1.57,'Mask catch':.36,'Floor bounce':.267,'Stripbox':.713})
 for l in list(bpy.data.lights):
  if l.name in factors:l.energy*=factors[l.name]
  if l.name=='Edge R':l.color=(1,.543,.276)
  if l.name=='Edge L':l.color=(.285,.64,1)
 s.scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.105
 s.scene.view_settings.exposure=-.261
def mark(name,p,level=1):
 locations[name]=(list(p),float(level))
def rig(t,face=0,chin=0,tilt=0,yaw=0,twist=0,lean=0,lift=0,bob=0,wind=.3,opening=.07,arms=None,body=True,feet=None,lapse=0):
 g=T(0,0,lift)@Z(yaw)
 lower=g@T(0,0,bob);chest=lower@T(0,0,3.82)@Z(twist)@X(lean)@T(0,0,-3.82+.031*sin(t*1.581))
 cloakmesh(lower,t,wind,.394*sin(t*.78),opening,lean)
 if body:
  if feet==None: feet={j:(.719,-.121*j,.01,0) for j in (-1,1)}
  skirt(lower,t,0,feet,bob)
  for j in (-1,1):
   x,y,z,a=feet[j];leg(lower,j,(x,y,z-bob,a))
 torso(chest,t);neck=chest@T(0,-.113,6.784)
 h=neck@Z(face)@X(chin)@Y(tilt);head(h,neck)
 for j in (-1,1):
  mark('eye'+str(j),pt(h,(j*.232,-.649,.059)),getattr(s,'sight',float(s.awakened)))
 result={}
 for j in (-1,1):
  W,H,st=(arms or {}).get(j,((j*(1.57+.059*sin(t)),-.61+.051*j*sin(t),3.48+.086*sin(t+j)),X(156)@Z(-89*j),'relax'))
  arm(chest,j,W,H,st)
  result[j]=chest@T(*W)@H
  mark('hand'+str(j),pt(result[j],(0,-.161,.198)))
 return result,chest
def stormlight(p,w,c=B):
 if w>0:lamp('Sky flash',p,w,c,1.36)
def prologue(i):
 t=i/24
 if i<56:
  u=i/55;k=ramp(1,55,i)
  setlight(col=G)
  h,chest=rig(t,face=29-5*k,chin=17-5*k,yaw=-9,lean=3.1,wind=.441,body=False,arms={1:((1.892,-1.316,4.193+.156*k),Z(30)@X(78-14*k)@Z(178),'ask')})
  p=pt(h[1],(0,-1.017,.199));p.z+=.088*sin(t*3.4)
  current=.164+.091*sin(t*4)+.31*ramp(30,55,i)
  r=diadem(T(*p)@X(1-6*k)@Y(-9+7*k),.661,1.14-.36*k,t*.665,current,G,spin=6-18*k)
  lamp('Phylactery',r+V((0,.217,.008)),9*current,G,.51)
  mark('gem',r,current);mark('heart',p,current)
  camera(p+V((1.52-2.323*k,-4.786-1.119*k,1.031-.892*k)),p+V((-.26*k,-.982+.953*k,.182+.054*k)),58+7*k,4-6*k,r,1.18)
 elif i<96:
  u=(i-56)/39;k=ramp(56,92,i);sight=ramp(73,88,i)
  setlight(False,i>=85,B)
  s.sight=.014+.954*ramp(77,86,i)
  h,chest=rig(t,face=19+13*k,chin=16-22*k,yaw=-12,lean=4-4*k,body=False)
  face=pt(chest,(0,-.371,6.784))
  camera(face+V((-1.521+2.611*u,-5.964+.946*u,-.436-.38*u)),face+V((.303+.153*u,-.224,-.115+.168*u)),61+9*u,-3+3*k,face+V((.17,-.403,0)),1.99)
  w=138*math.exp(-((i-80)/2.681)**2)+72*sight
  stormlight((2.34,-2.352,7.55),w)
  lamp('Crown reflection',(.788,-1.571,5.266),4.311*(1-u),G,.662)
 else:
  u=(i-96)/63;k=ramp(96,112,i);ret=ramp(139,159,i)
  impact=ramp(109,113,i)*(1-ramp(133,158,i))
  absorb=ramp(126,148,i)
  col=tuple(vlerp(B,G,absorb))
  setlight(False,True,col)
  wrist=vlerp((1.811,-1.182,4.127),(1.506,-1.512,5.854),k)+V((.261*ret,.059*ret,-.76*ret))
  hands,chest=rig(t*1.77,face=32+9*k-20*ret,chin=-7+5*ret,tilt=-4*math.sin(u*pi),yaw=9,twist=4*k,lean=-3*k+6*ret,wind=.549+.721*impact,opening=.19+.297*impact,body=False,arms={1:(wrist,Z(134+23*k-12*ret)@Y(-41+38*k-9*ret)@X(-6+4*ret),'two')})
  glove=hands[1]
  p=pt(glove,(-.149,-.033,.959));r=pt(glove,(0,.221,.204))
  mark('strike',p,impact);mark('ward',r,absorb)
  p.y+=.244
  if impact>.003:
   shock=.571+impact*.534+.21*sin(7.89*i)
   for j in range(3):
    a=V((7.1+j*.69,-.3+j*.788,8.79+j*.867+1.071*sin(i*.261+.743*j)))
    s.bolt(p,a,(.101 if j==0 else .043)*impact,.113,j+1)
   s.bolt(p,r,.023*impact,.126,1)
   s.flare(p,.483*shock,col,.85,1.13)
   stormlight(p+V((.173,-.366,.26)),178*shock*impact,col)
   lamp('Return',(-2.72,-1.2,6.42),54*impact,col,.84)
  if absorb>.001:
   for j in (-1,1):
    end=pt(glove,(j*.326,.15,-.287));s.bolt(r,end,.023*absorb,.219,1)
   lamp('Runic return',r+V((0,-.51,.065)),47*absorb,G,.59)
  kick=math.exp(-((i-113)/4.21)**2)
  camera((4.66-4.596*u,-11.021+3.366*u,.973+u*4.434),(1.116+.218*k,-.883,5.963+.568*k-.613*ret+.073*kick*sin(i*1.62)),47.3+9*u+2.038*kick,5.5-6*u-1.147*kick,pt(chest,(.7,-.953,6.261)),4.31)
def render(i,width,samples,folder):
 global locations
 locations={};start=time.monotonic()
 if hasattr(s,'sight'):del s.sight
 random.seed(34+i);s.reset(2,samples)
 if i<160:prologue(i)
 else:
  import second_act
  second_act.shoot(sys.modules[__name__],i)
 s.bake()
 sc=s.scene;sc.render.resolution_x=width;sc.render.resolution_y=round(width*.425)
 sc.render.image_settings.compression=12
 sc.cycles.max_bounces=3;sc.cycles.transparent_max_bounces=6
 sc.render.filepath=str((folder/f'{i:04}.png').resolve())
 bpy.context.view_layer.update()
 cam=sc.camera
 marks={}
 for k,(v,l) in locations.items():
  x,y,z=world_to_camera_view(sc,cam,V(v));marks[k]=[x,1-y,l]
 marks['camera']=[*cam.location,*cam.rotation_euler,cam.data.lens]
 (folder/f'{i:04}.json').write_text(json.dumps(marks))
 bpy.ops.render.render(write_still=True)
 print(i,round(time.monotonic()-start,2),flush=True)
if __name__=='__main__':
 _,dest,width,samples,*ids=sys.argv
 folder=Path(dest);folder.mkdir(exist_ok=True)
 for item in ids:
  v=item.split('-')
  for i in range(int(v[0]),int(v[-1])+1):
   if (folder/f'{i:04}.png').exists():continue
   if width=='edit':
    # More samples for the portrait and throne. The film is delivered at 2.35:1.
    w,n=(1200,10) if 56<=i<96 or i>=400 else (960,7)
   else:w,n=int(width),int(samples)
   render(i,w,n,folder)

