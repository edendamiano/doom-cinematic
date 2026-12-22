"""Regent • native desktop animated sculpture. Blender 5.2, metric art coordinates in head lengths.
Run with CPython 3.13 + bpy. All geometry is built in 3D from articulated local coordinates."""
import sys, os, time, bpy, random
from mathutils import Vector as V, Matrix as M
from pathlib import Path
from math import sin,cos,pi,tau,sqrt,radians,atan2
from collections import defaultdict
I=M.Identity(4)
def T(x,y,z):return M.Translation((x,y,z))
def R(a,k):return M.Rotation(radians(a),4,k)
def X(a):return R(a,'X')
def Y(a):return R(a,'Y')
def Z(a):return R(a,'Z')
def mix(a,b,t):return a*(1-t)+b*t
def pt(g,v):return g@V(v)
def bone(g,a,b):
 a,b=V(a),V(b)
 return g@M.Translation(a)@(b-a).to_track_quat('Z','Y').to_matrix().to_4x4(),(b-a).length
def skin(name,col,met=0,rough=.37,grain=0,emit=0):
 mat=bpy.data.materials.new(name);mat.use_nodes=True
 nt=mat.node_tree; node=nt.nodes.get('Principled BSDF');q=node.inputs
 q['Base Color'].default_value=(*col,1)
 mat.diffuse_color=(*col,1)
 q['Metallic'].default_value=met;q['Roughness'].default_value=rough
 if emit:
  q['Emission Color'].default_value=(*col,1)
  q['Emission Strength'].default_value=emit
 if grain:
  new=nt.nodes.new;link=nt.links.new
  co=new('ShaderNodeTexCoord')
  def noise(scale,detail,aspect):
   v=new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=aspect;link(co.outputs['Object'],v.inputs[0])
   tex=new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=scale;tex.inputs['Detail'].default_value=detail
   link(v.outputs['Vector'],tex.inputs['Vector'])
   return tex.outputs['Fac']
  metal=met>.6
  p=noise(17.6 if metal else 13,4,(1,1,1.7))
  c=new('ShaderNodeValToRGB')
  c.color_ramp.elements[0].position=.25;c.color_ramp.elements[1].position=.77
  c.color_ramp.elements[0].color=(*[k*(.77 if metal else .81) for k in col],1)
  c.color_ramp.elements[1].color=(*[min(k*1.14,1) for k in col],1)
  link(p,c.inputs['Fac']);link(c.outputs['Color'],q['Base Color'])
  fluct=new('ShaderNodeMapRange');fluct.inputs[1].default_value=.28;fluct.inputs[2].default_value=.72
  fluct.inputs[3].default_value=rough-.058;fluct.inputs[4].default_value=rough+.065
  link(p,fluct.inputs[0]);link(fluct.outputs[0],q['Roughness'])
  grainfield=noise(grain,2.1,(.39,1,2.16) if metal else (1.4,.9,.94))
  bump=new('ShaderNodeBump');bump.inputs['Strength'].default_value=.29 if metal else .45;bump.inputs['Distance'].default_value=.009 if metal else .016
  link(grainfield,bump.inputs['Height']);link(bump.outputs['Normal'],q['Normal'])
 if met==0 and not emit:
  q['Sheen Weight'].default_value=.044
  q['Specular IOR Level'].default_value=.128
 return mat
def materials(white=False,charged=False):
 global cloak,fold,trim,plate,dark,mail,onyx,gold,bright,black,buckram,boot,eye,velvet,lat,fx,core,hot,seam,ivory,awakened,steel,inlay,bronze,shroud,visor,ringmail
 ivory=white;awakened=charged
 cloak=skin('Alabaster • mantle' if white else 'Forest • mantle',(.81,.786,.704) if white else (.012,.044,.022),0,.715,87)
 fold=skin('Lining',(.441,.387,.307) if white else (.0035,.024,.01),0,.76,66)
 shroud=skin('Cowl • shadow',(.293,.26,.196) if white else (.0017,.008,.004),0,.84,73)
 velvet=skin('Tabard',(.626,.611,.571) if white else (.008,.031,.021),0,.68,64)
 trim=skin('Braided piping',(.95,.83,.54) if white else (.031,.072,.041),.27,.51,70)
 lat=skin('Engraved leather',(.38,.307,.17) if white else (.055,.098,.057),.58,.395,48)
 plate=skin('Hammered silver',(.199,.213,.223),.877,.319,48)
 bright=skin('Bared edge',(.49,.478,.434),.89,.263,68)
 steel=skin('Cast steel • mask',(.269,.258,.227),.894,.294,54)
 inlay=skin('Etched pewter',(.27,.238,.181),.88,.35,48)
 dark=skin('Gunmetal',(.051,.065,.079),.82,.323,48)
 mail=skin('Blued steel',(.129,.148,.17),.82,.32,65)
 ringmail=skin('Riveted mail',(.098,.103,.105),.78,.38,48)
 boot=skin('Greaves',(.106,.123,.133),.81,.35,52)
 black=skin('Recesses',(.00046,.00063,.00067),.1,.82)
 onyx=skin('Black hide',(.007,.008,.009),.22,.5,62)
 buckram=skin('Straps',(.026,.014,.01),.1,.521,64)
 gold=skin('Old gold',(.40,.293,.164),.893,.294,39)
 bronze=skin('Oxide',(.098,.074,.042),.86,.426,44)
 eye=skin('Sight',(.044,.326,.103) if not white else (1,.755,.261),.05,.25,0,5.5 if charged else .026)
 visor=skin('Iris glint',(.77,.914,.717),.19,.24,0,3 if charged else .44)
def emission(rgb):
 global fx,core,hot,seam
 fx=skin('Outer corona',tuple(k**1.19 for k in rgb),.06,.33,0,1.73)
 core=skin('Incandescent core',tuple(min(1,c*1.25+.034) for c in rgb),0,.3,0,4.4)
 hot=skin('Energy white',(.79,1,.89),0,.3,0,14)
 seam=skin('Plasma',rgb,0,.34,0,.85)
def geo(g,ma,verts,faces,smooth=False,bev=0):
 # Construct entire joint or garment as indexed surfaces, keeping normals and hard edges.
 k=(section,ma,smooth,bev)
 vs,fs=batches[k];i=len(vs)
 vs.extend(tuple(g@V(p)) for p in verts)
 fs.extend(tuple(j+i for j in f) for f in faces)
def bake():
 for (label,ma,smo,bev),(v,f) in batches.items():
  m=bpy.data.meshes.new(label);m.from_pydata(v,[],f);m.materials.append(ma);m.update()
  ob=bpy.data.objects.new(label+' / '+ma.name,m);scene.collection.objects.link(ob)
  if smo: m.polygons.foreach_set('use_smooth',[True]*len(f))
  if bev:
   mod=ob.modifiers.new('Chamfer','BEVEL');mod.width=bev;mod.segments=2;mod.limit_method='ANGLE';mod.angle_limit=.4;mod.harden_normals=True
   mod=ob.modifiers.new('Polished normals','WEIGHTED_NORMAL')
def grid(g,ma,rows,wrap=True,caps=True,smo=True,bev=0,rev=False):
 k=len(rows[0]);n=len(rows)
 vs=sum(rows,[]);f=[]
 for t in range(n-1):
  for j in range(k if wrap else k-1):
   a=t*k+j;b=t*k+(j+1)%k
   f.append((a,b,b+k,a+k))
 if caps:f+=[tuple(reversed(range(k))),tuple(range(k*(n-1),k*n))]
 if rev:f=[tuple(reversed(i)) for i in f]
 geo(g,ma,vs,f,smo,bev)
def loft(g,ma,levels,N=24,smo=True,bev=0):
 rows=[]
 for h,x,y,*o in levels:
  sx,sy=(o+[0,0])[:2]
  rows.append([(sx+x*cos(tau*i/N),sy+y*sin(tau*i/N),h) for i in range(N)])
 grid(g,ma,rows,True,True,smo,bev)
def ball(g,ma,p,rad,N=14):
 a,b,c=rad if type(rad) in (tuple,list) else [rad]*3
 steps=max(6,N//2)
 loft(g@T(*p),ma,[(c*sin(t),max(.0001,a*cos(t)),max(.0001,b*cos(t))) for t in [-pi/2+pi*j/steps for j in range(steps+1)]],N)
def box(g,ma,p,size,bev=.015):
 x,y,z=(t*.5 for t in size)
 a=[(-x,-y),(x,-y),(x,y),(-x,y)]
 grid(g@T(*p),ma,[[(u,v,w) for u,v in a] for w in (-z,z)],True,True,False,bev)
def cyl(g,ma,a,b,r,r2=None,n=14,bev=0,smo=True):
 h,d=bone(g,a,b);loft(h,ma,[(0,r,r),(d,r2 if r2!=None else r,r2 if r2!=None else r)],n,smo,bev)
def tube(g,ma,ps,r,n=7,loop=False):
 ps=list(map(V,ps));rings=[];b=None
 for j,p in enumerate(ps):
  d=(ps[(j+1)%len(ps) if loop else min(j+1,len(ps)-1)]-ps[j-1 if loop else max(j-1,0)]).normalized()
  if b is None:b=d.orthogonal().normalized()
  u=b.cross(d).normalized();b=d.cross(u).normalized()
  R=r[j] if isinstance(r,(list,tuple)) else r
  rings.append([p+R*(u*cos(tau*i/n)+b*sin(tau*i/n)) for i in range(n)])
 if loop:rings.append(rings[0])
 grid(g,ma,rings,True,not loop)
def torus(g,ma,p,a,b,r,n=28):
 tube(g,ma,[(p[0]+a*cos(tau*i/n),p[1],p[2]+b*sin(tau*i/n)) for i in range(n)],r,7,True)
def panel(g,mat,P,thick=.04,bev=.008):
 geo(g,mat,P+[(x,y+thick,z) for x,y,z in P],[tuple(range(len(P))),tuple(reversed(range(len(P),2*len(P))))]+[((i+1)%len(P),i,i+len(P),(i+1)%len(P)+len(P)) for i in range(len(P))],False,bev)
def plate2(g,mat,arr,s=1,bev=.009):
 P=[(x*s,-d,z) for x,z,d in arr]
 if sum(x*p[2]-z*p[0] for (x,y,z),p in zip(P,P[1:]+P[:1]))<0:P.reverse()
 panel(g,mat,P,.047,bev)
def lamp(name,pos,power,col,size,aim=None):
 l=bpy.data.lights.new(name,'AREA' if aim else 'POINT')
 l.energy=power;l.color=col
 if aim:l.shape='DISK';l.size=size
 else:l.shadow_soft_size=size
 ob=bpy.data.objects.new(name,l);scene.collection.objects.link(ob);ob.location=pos
 if aim:ob.rotation_euler=(V(aim)-V(pos)).to_track_quat('-Z','Y').to_euler()
 return ob
def head(g,neck=None,*,cowl=None):
 global section
 section='Mask • understructure'
 # A dark under-mask lets the eye sockets and separate jaw float clear of the face plates.
 ball(g,black,(0,-.013,-.005),(.536,.548,.655),28)
 loft(g,mail,[(-.641,.247,.207,0,-.264),(-.557,.326,.312,0,-.213),(-.171,.505,.39,0,-.084),(.373,.496,.412,0,-.025),(.571,.294,.253)],16,False,.014)
 section='Mask • steel'
 for s in (-1,1):
  P=lambda mat,arr,b=.008:plate2(g,mat,arr,s,b)
  # Flat temple and two chamfered brow facets. Countersunk rivets sit along the rim.
  P(steel,[(0,.655,.431),(.279,.559,.403),(.347,.34,.501),(.201,.231,.61),(0,.168,.677)])
  P(plate,[(.279,.559,.403),(.438,.394,.352),(.5,.227,.332),(.352,.259,.498),(.199,.231,.61),(.347,.34,.501)])
  P(steel,[(.003,.169,.682),(.211,.241,.625),(.363,.267,.509),(.459,.263,.427),(.452,.19,.437),(.344,.183,.546),(.203,.133,.647),(.088,.11,.699),(0,.118,.704)])
  P(bright,[(.069,.126,.708),(.195,.149,.661),(.346,.193,.558),(.445,.202,.447),(.439,.181,.453),(.348,.168,.553),(.204,.123,.661),(.08,.099,.698)],.004)
  # Ocular frame, deep inset iris and bright point rather than a painted eye.
  P(onyx,[(.05,.108,.668),(.44,.209,.442),(.488,.052,.425),(.368,-.036,.537),(.113,-.064,.661)])
  P(black,[(.086,.093,.682),(.361,.168,.531),(.424,.164,.486),(.406,.057,.507),(.295,.006,.598),(.119,-.019,.674)])
  if awakened:ball(g,eye,(s*.231,-.627,.061),(.029 if not awakened else .049,.023,.026 if not awakened else .023),16)

  if awakened:ball(g,visor,(s*.224,-.656,.073),(.008,.004,.007),10)
  if awakened:P(eye,[(.139,.047,.685),(.335,.101,.579),(.304,.07,.592),(.14,.032,.686)],.002)
  P(mail,[(.084,.063,.689),(.115,-.006,.681),(.239,.001,.636),(.332,.025,.576),(.437,.083,.481),(.432,.036,.482),(.302,-.018,.587),(.136,-.044,.676)],.006)
  P(bright,[(.101,-.028,.687),(.245,-.008,.634),(.398,.048,.516),(.373,.022,.531),(.258,-.024,.629),(.119,-.046,.686)],.004)
  # The cheekbone is interrupted at the temple, over an inset cheek plate.
  P(steel,[(.112,-.054,.677),(.304,-.034,.594),(.469,.041,.448),(.496,-.099,.404),(.367,-.151,.559),(.245,-.216,.639)])
  P(plate,[(.243,-.216,.633),(.367,-.151,.554),(.496,-.099,.402),(.432,-.212,.425),(.343,-.318,.492)],.006)
  P(dark,[(.359,-.301,.503),(.492,-.135,.411),(.454,-.368,.387),(.318,-.567,.462),(.262,-.49,.533)])
  P(mail,[(.341,-.325,.515),(.411,-.231,.447),(.387,-.433,.458),(.28,-.578,.502),(.267,-.485,.563)])
  # Central planes extend to a proud, rolled, tapered metal nose, over a narrow hollow mouth.
  P(steel,[(0,.096,.679),(.083,-.037,.677),(.228,-.221,.649),(.3,-.302,.591),(.279,-.45,.611),(.218,-.356,.683),(0,-.343,.707)])
  P(bright,[(0,-.34,.709),(.214,-.351,.68),(.23,-.371,.674),(0,-.363,.714)],.003)
  P(black,[(0,-.364,.706),(.212,-.368,.675),(.263,-.458,.608),(.197,-.431,.659),(0,-.424,.699)],.003)
  P(steel,[(0,-.432,.696),(.21,-.439,.652),(.276,-.502,.592),(.221,-.629,.558),(0,-.671,.583)])
  P(bright,[(0,-.432,.698),(.21,-.439,.657),(.224,-.473,.641),(0,-.461,.704)],.005)
  P(steel,[(0,-.506,.674),(.169,-.508,.649),(.212,-.612,.58),(.134,-.661,.589),(0,-.674,.612)])
  P(steel,[(0,.239,.705),(.051,.189,.686),(.068,.01,.695),(.162,-.171,.72),(.024,-.21,.842),(0,-.206,.851)],.009)
  P(mail,[(0,-.207,.845),(.16,-.175,.729),(.117,-.222,.702),(0,-.239,.756)])
  P(bright,[(0,-.207,.855),(.045,-.202,.837),(.147,-.173,.735),(.116,-.204,.752),(0,-.222,.846)],.003)
  for x,z,d in ((.044,.296,.643),(.159,.198,.664),(.31,.225,.568),(.437,-.049,.505),(.253,-.069,.646),(.166,-.084,.682),(.368,-.356,.504),(.313,-.452,.54),(.179,-.546,.627)):
   ball(g,dark,(s*x,-d,z),(.023,.014,.023),10);ball(g,bright,(s*x,-d-.012,z),(.014,.006,.014),10)
 tube(g,bright,[(0,-.707,.121),(0,-.736,.043),(0,-.814,-.132),(0,-.85,-.206)],[.006,.009,.011,.013],7)
 import detail
 detail.forge(g)
 # A cloth hood with a low arched brow, hanging wing pleats and a broad shoulder return.
 import atelier
 if not awakened:atelier.eyes(g)
 section='Cowl'
 if cowl is not None:g=cowl
 rings=[]
 anchor=g.inverted()@neck if neck is not None else I
 for j,(a,b,y,c) in enumerate([(.705,.799,-.437,-.292),(.731,.822,-.478,-.279),(.751,.856,-.413,-.269),(.787,.987,-.285,-.221),(.803,1.012,-.153,-.193),(.805,1.045,.055,-.185),(.785,1.019,.238,-.177),(.732,.951,.419,-.202),(.621,.829,.571,-.178),(.451,.617,.7,-.174),(.194,.266,.789,-.151),(.004,.01,.82,0)]):
  row=[]
  for i in range(80):
   t=tau*i/80;h=cos(t);x=sin(t);rise=max(0,h);k=max(0,1-j/8)
   puck=sin(7*t-.5*j+1.9)+.6*cos(11*t+.38*j)+.23*cos(22*t-.62*j)
   pleat=puck*(1-h)*.04*k
   wide=a*(1+.694*max(0,.29-h)*k-.106*rise*k)
   lip=.032*cos(5*t+.25)+.012*sin(9*t+.29*j)+.017*x
   xx=(wide+pleat)*x+.026*sin(j*.51+1)*rise
   yy=y-(.345*rise**1.8+.123*h+.087*abs(x)+.172*max(0,-h))*(k**.787)+pleat
   zz=c+(b+pleat)*h+k*lip*rise-.041*k*abs(x)*rise-.135*k*max(0,-h)*abs(x)
   if cowl is not None:
    # The brow stays fitted to the mask. Crown and temple folds broaden
    # into the same piece of cloth, with a single moving outer contour.
    fullness=min(1.,max(0.,(j-1)*.3334))
    xx*=1+fullness*(.297+.128*max(0.,-h))
    zz+=fullness*.154*rise
   weight=max(0,min(1,(-zz-.316)/.865));weight=weight*weight*(3-2*weight)
   p=V((xx,yy,zz));p=p.lerp(anchor@p,weight)
   row.append(tuple(p))
  rings.append(row)
 grid(g,cloak,rings,True,False,True,rev=True)
 tube(g,fold,rings[0],.018,7,True)
 tube(g,cloak,rings[1],.019,7,True)
 atelier.edging(g,rings)
 detail.brocade(g,rings)
 grid(g,shroud,[rings[0],[(x*.981,y+.263,z*.972) for x,y,z in rings[0]],[(x*.828,y+.588,z*.848) for x,y,z in rings[0]]],True,False)
def cloakmesh(g,t,wind,drift,flare,lean=0):
 global section
 section='Mantle'
 # Wind travels from the collar along the hem with phase lag; the seams follow identical displacement.
 rows=[]
 for j in range(29):
  v=j/28
  row=[]
  for i in range(73):
   u=(i-36)/36
   q=v**1.5
   x=(1.24+v*.77+flare*v**1.2)*sin(u*1.45)+drift*q+.13*sin(5*v+t)*q
   y=.73+.38*v-(.894-.307*v)*u**4 +wind*v**1.9 - min(.62,2.31*sin(radians(lean)))*(1-v)**3
   y+=(.066+.142*v)*cos(6*pi*u+1.27*sin(3*v+t)*v)+.049*v*sin(11*pi*u+t)
   z=5.813-5.344*v-.21*u*u*(1-v)+q*(.108*sin(4*pi*u+t)+.08*cos(7*u-t)+.33*abs(u)**6+abs(wind)*.31)
   row.append((x,y,z))
  rows.append(row)
 grid(g,cloak,rows,False,False,True)
 for edge in ([r[0] for r in rows],[r[-1] for r in rows],rows[-1]):tube(g,fold,edge,.026)
 tube(g,trim,[(x,y-.03,z+.055) for x,y,z in rows[-1]],.012)
def regalia(g,t):
 global section
 # Articulated silver plates, lifted away from the black chain backing.
 section='Imperial cuirass'
 enamel=skin('Pearl white • enamel',(.719,.695,.638),.417,.303,91)
 titan=skin('White titanium',(.684,.641,.576),.532,.321,85)
 from atelier import jewel
 jewel(g)
 for s in (-1,1):
  for j,(level,w,h,d,bulge) in enumerate([(5.02,1.022,.637,.568,.195),(4.714,.915,.36,.53,.153),(4.398,.851,.375,.496,.141),(4.07,.772,.37,.48,.118)]):
   rows=[]
   for k in range(14):
    v=k/13
    row=[]
    for i in range(22):
     u=i/21;x=.014+u*w*(1+.015*v)
     z=level+v*h-.098*sin(pi*u)**.89+.042*u-(.185 if j else .075)*u*u+.11*v*u
     y=-d*sqrt(1-.9*u*u)-bulge*(.16+.84*sin(pi*v)**.52)*sin(pi*(u+.085)*.91)**.69
     if j==0:y-=.032*(1-u*u)
     row.append((s*x,y,z))
    rows.append(row)
   grid(g,enamel if j==0 else titan,rows,False,False,True,rev=s<0)
   tube(g,gold,rows[1],.012,7)
   tube(g,bright,rows[2],.005,5)
   tube(g,dark,rows[0],.022,7)
   tube(g,mail,[r[-1] for r in rows],.023)
   tube(g,mail,[r[0] for r in rows],.016)
 for side in [-1,1]:
  tube(g,mail,[(.493*side,-.464,5.76),(.662*side,-.515,5.457),(.715*side,-.531,5.175),(.722*side,-.494,5.073)],[.107,.083,.062,.014],10)
def gorget(g,t):
 global section
 section='Mantle • gathered neck'
 cyl(g,dark,(0,0,5.76),(0,0,6.52),.402)
 # Bias cut, three oblique tension ridges. A continuous cloth edge rolls back over each shoulder.
 rows=[]
 for j in range(39):
  v=j/38;row=[]
  for i in range(100):
   a=tau*i/100;x=sin(a);y=cos(a)
   front=max(y,0)
   zlo=5.358+.451*(1-front**1.72)+.117*x-.21*abs(x)**10
   zhi=6.007+.276*(1-front**1.64)+.036*x
   v1=v+.062*sin(pi*v)*sin(a*4+v*4)+.041*cos(a*5-1.91*v)
   pleat=.076*sin(v1*5.03*pi-.731*x+.883*sin(a*2+v*2.1))+.034*sin(v*8.35*pi+2.28*x+v*1.5)
   u=1.479-.793*v**1.72+pleat*1.06+.037*sin(7*a+3*v)
   d=.64+.067*sin(pi*v)+.84*pleat+.021*sin(9*a+3*v)
   z=mix(zlo,zhi,v)+.058*sin(4*a-v*3)+.043*cos(5*a+v*1.3)+.047*pleat
   row.append((x*u,-d*y,z))
  rows.append(row)
 grid(g,cloak,rows,True,False,True)
 tube(g,fold,rows[0],.022,7,True)
 tube(g,cloak,rows[-1],.051,9,True)
 grid(g,fold,[rows[-1],[(x*.805,y*.799,z-.078) for x,y,z in rows[-1]],[(x*.57,y*.66,z-.273) for x,y,z in rows[-1]]],True,False)
 if ivory:return
 # Aged paired medallions: roll-formed rim, recessed field and paired axis / broken rings in relief.
 for side in (-1,1):
  h=g@T(.916*side,-.543,5.585)@Z(side*23)@X(-8)@Y(side*14)
  cyl(h,dark,(0,0,0),(0,-.089,0),.305,.317,42,.01)
  cyl(h,inlay,(0,-.084,0),(0,-.134,0),.307,.298,42,.009)
  cyl(h,bronze,(0,-.13,0),(0,-.155,0),.241,.229,42,.007)
  cyl(h,inlay,(0,-.151,0),(0,-.162,0),.219,.214,42,.004)
  for r,mat,d,w in ((.29,steel,.132,.017),(.252,gold,.142,.012),(.21,steel,.164,.008),(.154,gold,.166,.009)):
   torus(h,mat,(0,-d,0),r,r,w,40)
  for k in range(16):
   L=h@Y(22.5*k)
   box(L,bright if k%4==0 else gold,(0,-.145,.27),(.019,.012,.023),.005)
  if side<0:
   import detail
   detail.clasp(h)
   continue
  for x in (-.042,.042):
   box(h,steel,(x,-.168,0),(.029,.026,.373),.005)
   for z in (-.112,.112):box(h,steel,(x*2,-.168,z),(.09,.024,.021),.005)
   ball(h,bright,(x,-.183,0),.017,8)
  box(h,steel,(0,-.172,0),(.367,.018,.021),.005)
 # Short flat links follow the sag from medallion to medallion.
 for i in range(19):
  u=(i-9)/9
  torus(g@T(.706*u,-.704+.061*u*u,5.272+.229*u*u+.042*u)@Y(-31*u)@X((i%2)*61),gold if i%2 else steel,(0,0,0),.078,.039,.018,14)


def torso(g,t):
 global section
 section='Breastplate'
 heights=[(3.56,.73,.45),(3.88,.738,.445),(4.5,.834,.505),(4.92,1.025,.573),(5.39,1.163,.613),(5.64,1.123,.575),(5.89,.85,.455),(6.05,.557,.393)]
 loft(g,onyx if ivory else velvet,heights,36)
 if ivory:
  regalia(g,t);gorget(g,t);return
 def front(z,u):
  for (z0,a,b),(z1,c,d) in zip(heights,heights[1:]):
   if z>=z0-.0001 and z<=z1+.0001:
    w=(z-z0)/(z1-z0)
    return (u*mix(a,c,w),-mix(b,d,w)*sqrt(1-u*u)-.022,z)
 for k in range(5):
  z=4.023+.246*k
  tube(g,lat,[front(z,u/20) for u in range(-13,14)],.016)
  tube(g,lat,[front(z+.044,u/20) for u in range(-13,14)],.011)
  for j in range(5):
   u=(j-2)*.243
   p=front(z+.141,u)
   h=g@T(*p)@Z(33*u)@X(5)
   box(h,lat,(0,0,0),(.166,.042,.17),.014)
   box(h,fold,(0,-.023,0),(.135,.029,.13),.009)
   box(h@Y(45),lat,(0,-.044,0),(.062,.019,.062),.005)
   ball(h,inlay,(0,-.055,0),.013,8)
 for s in (-1,1):
  tube(g,lat,[front(h/20,s*.66) for h in range(81,112)],.033)
  tube(g,trim,[front(h/20,s*.713) for h in range(81,112)],.014)
  ball(g,cloak,(s*.909,0,5.706),(.49,.515,.273),24)
  # The mantle comes forward over the outer shoulder plate, gathered behind its clasp.
  sash=[]
  for k in range(17):
   v=k/16
   row=[]
   for j in range(30):
    u=j/29
    x=.766+.614*u+.205*v*u+.047*sin(8*u)*v
    y=-.463+.803*v+.173*u+.036*cos(9*u+3*v)
    z=5.66+.324*sin(pi*(v+.066))**2+.114*cos(3*u)-.273*u**2+.059*sin(10*v+4*u)
    row.append((s*x,y,z))
   sash.append(row)
  grid(g,cloak,sash,False,False,True,rev=s<0)
  tube(g,fold,sash[0],.031)
  tube(g,cloak,[r[-1] for r in sash],.033)
 gorget(g,t)
def skirt(g,t,run,feet=None,bob=0):
 global section
 section='Tassets'
 rows=[]
 hips=[]
 for ss,(xf,y,z,a) in (feet or {}).items():
  A=V((ss*.43,0,3.58));B=V((ss*xf,y,z-bob))+X(a).to_3x3()@V((0,0,.372))
  hips.append((A,elbow(A,B,1.585,1.672,(ss*.18,-1,0))))
 for j in range(17):
  v=j/16
  row=[]
  for i in range(48):
   u=tau*i/48
   r=.855+.237*v+run*.178*v+.052*sin(11*u+.717*t*v)*v*v
   x=(r+.033*cos(12*u)*v)*sin(u)
   y=-(.555+v*(.209+run*.158)+.099*cos(10*u+.63*v)*v)*cos(u)+run*v*.18*sin(u+t)
   z=3.736-v*1.226+(.212*abs(sin(u))+.04*sin(7*u+t)+run*.27)*v*v
   if z<=3.685:
    for a,b in hips:
     center=a.lerp(b,max(0,min(1,(3.58-z)/max(.001,3.58-b.z))))
     drop=abs(center.y)/(3.585-z) if z<3.575 else 0
     w=.477
     if abs(x-center.x)<w:
      reach=sqrt(w*w-(x-center.x)**2)*min(1.56,sqrt(1+drop*drop))
      dz=abs(center.y)+reach
      if cos(u)>0:y=min(y,center.y-reach)
      elif cos(u)<0:y=max(y,center.y+reach)
   row.append((x,y,z))
  rows.append(row)
 grid(g,cloak if ivory else velvet,rows,True,False,True,rev=True)
 tube(g,cloak if ivory else fold,rows[-1],.026,7,True)
 if not ivory:
  # Two free, folded overskirt panels move independently of the legs.
  for side in (-1,1):
   panelrows=[]
   for j,row in enumerate(rows):
    v=j/16;front=[]
    for k in range(9):
     u=k/8
     x,y,z=row[side*(k+2)]
     x+=side*(.069+.137*v*abs(sin(t+side*.73)))*u*v
     y-=.039+.07*sin(pi*u)*sin(pi*v*.6)+v*v*.056*sin(4*pi*u+t+side*.86)
     z-=v**2*(.24+.162*cos(1.2*pi*u+.21)+.032*sin(t+side)+.031*sin(2*pi*u))
     front.append((x,y,z))
    panelrows.append(front)
   grid(g,cloak,panelrows,False,False,True,rev=side>0)
   tube(g,trim,[r[0] for r in panelrows],.019)
   tube(g,fold,[r[2] for r in panelrows],.024)
   tube(g,trim,[r[3] for r in panelrows],.014)
   tube(g,fold,panelrows[-1],.024)
   tube(g,trim,[(x,y-.011,z+.055) for x,y,z in panelrows[-1]],.01)
   for j in (3,6,9,12,15):
    a,b,c=panelrows[j][1]
    L=g@T(a,b-.021,c)@Z(side*17)
    tube(L,lat,[(-.071,0,0),(0,-.006,.088),(.071,0,0),(0,-.006,-.088)],.014,6,True)
    ball(L,inlay,(0,0,0),.023,8)
 else:
  # Diagonal flyaway edge of the ivory tabard.
  folds=[]
  for rowidx,row in enumerate(rows):
   v=rowidx/16;front=[]
   for i in range(19):
    u=i/18
    x,y,z=row[i-9]
    front.append((x+v*v*.215,-.051+y-.077*sin(14*u+2.1*v+t*.21)*v,z+v*v*(-.284+.18*sin(5*u+2*t*.24)+.43*u)))
   folds.append(front)
  grid(g,cloak,folds,False,False,True,rev=True)
  tube(g,cloak,folds[-1],.031)
 section='Belt'
 loft(g,onyx,[(3.56,.772,.51),(3.607,.863,.579),(3.944,.847,.581),(4.049,.776,.522)],36)
 for z in (3.62,3.806,3.998):
  tube(g,dark if ivory else buckram,[(.851*cos(tau*i/48),.567*sin(tau*i/48),z) for i in range(48)],.024,7,True)
 for s in (-1,1):
  L=g@T(.555*s,-.45,3.82)@Z(s*32)
  box(L,onyx,(0,-.017,0),(.122,.11,.44),.02)
  for z in (-.169,.165):ball(L,inlay,(0,-.081,z),.025,8)
 h=g@T(0,-.589,3.807)
 box(h,onyx,(0,-.002,0),(.683,.119,.404),.053)
 rim=[(-.357,.129),(-.26,.206),(.26,.206),(.357,.129),(.357,-.129),(.26,-.206),(-.26,-.206),(-.357,-.129)]
 if ivory:rim=[(-.347,.219),(.347,.219),(.347,-.219),(-.347,-.219)]
 for f,d,w,m in [(1,-.075,.045,steel if ivory else gold),(.853,-.089,.013,mail if ivory else inlay)]:
  tube(h,m,[(x*f,d,z*f) for x,z in rim],w,8,True)
 for x,z in rim:ball(h,plate,(x,-.117,z),.022,9)
 box(h,boot if ivory else inlay,(.131,-.087,0),(.397,.047,.037),.01)
 box(h,bright,(.029,-.112,0),(.125,.014,.015),.005)
def elbow(A,B,l,m,guide):
 a=V(A);v=V(B)-a;d=v.length;v.normalize();u=V(guide);u=(u-u.dot(v)*v).normalized()
 h=min((l*l-m*m+d*d)/(2*d),l)
 return a+v*h+u*sqrt(max(0,l*l-h*h))
def leg(g,s,pose,*,sole_width=1.):
 global section
 hip=(s*.43,0,3.58)
 xf,y,z,a=pose
 base=V((s*xf,y,z))
 shoe=g@M.Translation(base)@Z(s*9)@X(a)
 if sole_width!=1.:shoe=shoe@M.Scale(sole_width,4,V((1,0,0)))
 ankle=base+X(a).to_3x3()@V((0,0,.372))
 knee=elbow(hip,ankle,1.585,1.672,(s*.18,-1,0))
 section='Leg '+str(s)
 h,d=bone(g,hip,knee)
 loft(h,onyx,[(0,.388,.415),(.25*d,.412,.397),(.84*d,.293,.319),(d,.274,.28)],20)
 for j in range(4):cyl(h,dark,(0,0,d*(.46+.089*j)),(0,0,d*(.517+.089*j)),.358-.014*j,.343-.014*j,16,.009)
 ball(g,onyx,knee,.327,16)
 h,d=bone(g,ankle,knee)
 # Z along shin, build front plates around projected forward direction.
 zax=V(knee)-ankle;zax.normalize()
 xax=V((0,-1,0));xax=zax.cross(xax).normalized();yax=zax.cross(xax)
 h=g@M.Translation(ankle)@M((xax,yax,zax)).transposed().to_4x4()
 loft(h,boot,[(0,.26,.27),(.17,.239,.246),(.64,.315,.32),(.67*d,.349,.346),(.926*d,.347,.344),(d,.292,.328)],16,False,.019)
 for v,w in [(.13,.271),(.47,.344),(.78,.367),(.88,.373)]:cyl(h,mail,(0,0,d*v),(0,0,d*v+.088),w,w-.021,18,.01)
 for k in (-1,1):
  plate2(h,mail if k==1 else plate,[(0,.12,.283),(.205,.19,.172),(.254,d*.8,.262),(0,d*.89,.417)],k)
  tube(h,dark,[(k*.194,-.17,.24),(k*.226,-.293,d*.788)],.026)
 plate2(h,mail,[(0,d-.338,.416),(.316,d-.055,.29),(.277,d+.194,.271),(0,d+.27,.394),(-.277,d+.194,.271),(-.316,d-.055,.29)],1,.022)
 for k in (-1,1):
  plate2(h,plate if k<0 else mail,[(0,d-.256,.447),(.238,d-.018,.347),(0,d+.201,.432)],k)
  ball(h,inlay,(.289*k,-.318,d-.04),.04,10)
  for z,y,width in [(d*.294,-.242,.166),(d*.551,-.303,.194),(d*.733,-.329,.221)]:
   a=h@T(k*width,y,z)@Z(k*35)
   box(a,mail,(0,0,0),(.173,.069,.089),.012)
   ball(a,steel,(0,-.031,0),.026,8)
 loft(shoe,onyx,[(.012,.299,.536,0,-.185),(.096,.329,.574,0,-.187),(.174,.323,.563,0,-.17),(.315,.289,.458,0,-.12),(.522,.263,.255)],18,False,.019)
 loft(shoe,boot,[(.126,.324,.36,0,-.425),(.196,.326,.374,0,-.425),(.292,.295,.312,0,-.425),(.357,.221,.209,0,-.396)],18,False,.017)
 for j in range(3):
  box(shoe@T(0,-.356+j*.112,.343+j*.062)@X(28),mail,(0,0,0),(.526,.126,.081),.029)
def palm(g,s,style,flex=None):
 # Local +Z follows fingers. Palmar surface faces -Y.
 palmcloth=cloak if ivory else dark
 fingerplate=cloak if ivory else plate
 fingermail=fold if ivory else mail
 ball(g,palmcloth,(0,0,.137),(.222,.139,.248),18)
 box(g,fingermail,(0,.073,.168),(.41,.154,.332),.06)
 box(g,fold if ivory else onyx,(0,-.077,.175),(.346,.109,.29),.04)
 # Ease from a common casting hand into the sign, closing the outer
 # fingers first. The studio's other performances keep their original grips.
 sign,curl=flex if flex is not None else (1.,0.)
 for j in range(4):
  x=(j-1.5)*(.111+(.012*sign if style=='two' else 0))*s
  straight=style in ('open','cast','ask') or (style=='two' and j<2) or (style in ('chin','point') and j==0)
  bend=([7,10,8] if straight else [59,66,46])
  if style=="two" and j<2:bend=[2,2,3]
  if style=='ask':bend=[12,22,20]
  if style=='cast':bend=[(j-1.6)**2*9+8,16,5]
  if style=='relax':bend=[29+j*4,41,19]
  spread=(j-.5)*9.51 if style=='two' and j<2 else (j-1.35)*(9 if style=='cast' else 6 if style=='open' else 2.3)
  extended=(style=='two' and j<2) or (style=='point' and j==0)
  lengths=[.164,.133,.11]
  if extended:lengths=[a+(b-a)*sign for a,b in zip(lengths,[.195,.161,.134])]
  if flex is not None:
   grip=min(1.,curl*(.78+j*.13))
   bend=[(a+(b-a)*sign)*(1-grip)+c*grip for a,b,c in zip((20,26,12),bend,(59,66,46))]
   spread=((1-sign)*(j-1.35)*6+sign*spread)*(1-grip*.86)
  H=g@T(x,0,.296)@Y(s*spread)
  for k,length in enumerate(lengths):
   H=H@X(bend[k]);l=length*[.96,1,.94,.771][j]
   ball(H,fold if ivory else onyx,(0,0,.019),.064 if ivory else .069,10)
   cyl(H,fingerplate if j%2==0 else fingermail,(0,0,.021),(0,0,l),.06,.052,9,.009,False)
   H=H@T(0,0,l)
  ball(H,fingerplate,(0,0,0),.052,8)
 thumb=56 if style in ('cast','open','ask') else 31
 if flex is not None:thumb=(43+(thumb-43)*sign)*(1-.45*curl)
 th=g@T(-s*.171,-.017,.104)@Y(-s*thumb)@X(24)
 for a in (0,18,23):
  th=th@X(a)
  ball(th,palmcloth,(0,0,.02),.08,9)
  cyl(th,fingerplate,(0,0,.016),(0,0,.132),.077,.062,9,.009)
  th=th@T(0,0,.117)
def ward(h,ma,w=1):
 # The engraved double triangle from the back of the hand.
 for d in (0,1):
  tri=[(w*.14*sin((2*j+d)*pi/3),-.016,w*.14*cos((2*j+d)*pi/3)) for j in range(3)]
  tube(h,ma,tri,.009*w,6,True)
 for side in (-1,1):
  tube(h,ma,[(.06*w*side,-.018,0),(.146*w*side,-.011,.062*w),(.206*w*side,-.003,0),(.145*w*side,-.016,-.062*w)],.008*w,5,True)
 ball(h,ma,(0,-.012,0),.018*w,9)
def arm(g,s,W,H,style='relax',raiseby=0,flex=None):
 global section
 section='Sleeve '+str(s)
 A=V((s*1.135,0,5.551+raiseby))
 B=V(W);E=elbow(A,B,1.206,1.099,(s*.49,.7,-1.2))
 ball(g,onyx,A,(.393,.411,.391),16)
 h,d=bone(g,A,E)
 loft(h,onyx,[(0,.335,.329),(.33*d,.369,.369),(.67*d,.329,.329),(d,.26,.26)])
 if not ivory:
  # Staggered inclinations in the weft model the interlocking armpit links.
  for j in range(9):
   radius=.376-.0105*j
   for k in range(19):
    l=h@Z((k+.5*(j%2))*360/19)@T(0,-radius,(.39+.066*j)*d)@X(28*(-1)**j)@Y(17*(-1)**j)
    tube(l,ringmail if (2*k+3*j)%7 else mail,[(.061*cos(i*tau/10),0,.045*sin(i*tau/10)) for i in range(10)],.014,5,True)
  cyl(h,dark,(0,0,.622*d),(0,0,.746*d),.383,.362,24,.01)
  cyl(h,inlay,(0,0,.64*d),(0,0,.659*d),.384,.382,24,.004)
  cyl(h,onyx,(0,0,.825*d),(0,0,.92*d),.342,.301,18,.014)
 else:
  for j in range(4):
   u=(.303+.143*j)*d;r=.43-.026*j
   loft(h,boot,[(u,r-.063,r-.063),(u+.081,r,r),(u+.186,r-.016,r-.016)],18,True,.016)
   cyl(h,plate,(0,0,u+.162),(0,0,u+.18),r-.009,r-.011,21,.005)
 section='Pauldron '+str(s)
 loft(h,boot,[(-.283,.17,.163),(-.228,.34,.332),(-.085,.431,.426),(.102,.457,.448),(.31,.453,.456),(.366,.468,.465)],22,True,.015)
 cyl(h,mail,(0,0,.221),(0,0,.329),.46,.473,22,.012)
 cyl(h,steel,(0,0,.309),(0,0,.349),.47,.48,24,.006)
 cyl(h,inlay,(0,0,.348),(0,0,.378),.471,.479,24,.006)
 for i in range(10):ball(h@Z(i*36),bright,(0,-.472,.258),.021,9)
 section='Vambrace '+str(s)
 ball(g,dark,E,.305,16)
 h,d=bone(g,E,B)
 loft(h,mail,[(.02,.259,.259),(.102,.34,.34),(.317,.335,.335),(.75*d,.247,.247),(.93*d,.22,.22),(d,.196,.196)],16,False,.011)
 # Brushed steel flutes, slightly proud of the leather/iron cuff with escutcheons.
 for i in range(6):
  L=h@Z(i*60)
  rows=[]
  for j in range(6):
   a=(.153,.19,.25,.68,.76,.794)[j]
   r=(.341,.356,.352,.274,.262,.253)[j]
   row=[]
   for k in range(8):
    ang=(k-3.5)*.139;rise=.048*(1-abs(k-3.5)/3.6)
    row.append((r*sin(ang),-r*cos(ang)-rise,a*d))
   rows.append(row)
  grid(L,plate if i%2 else steel,rows,False,False,True)
  tube(L,mail,[r[0] for r in rows],.013)
  tube(L,inlay,rows[1],.009)
  tube(L,gold,[r[1] for r in rows],.009,5)
  tube(L,bronze,[r[-2] for r in rows],.012,6)
  for k in [1,6]:ball(L,bright,rows[2][k],.025,9)
  shim=L@T(0,-.34,.492*d)@X(-10)
  if i%2==1:
   ward(shim,fx if awakened and not ivory else dark,.772)
  else:
   for xx in (-.078,.078):tube(shim,inlay,[(xx,.029,-.176),(xx*.38,.008,0),(xx*.68,.021,.201)],.009)
 for u,r,w in [(.061,.345,.078),(.144,.362,.051),(.761,.277,.061),(.856,.258,.088)]:
  cyl(h,onyx,(0,0,u*d),(0,0,u*d+w),r,r-.012,24,.01)
  cyl(h,steel,(0,0,u*d+.001),(0,0,u*d+.019),r+.006,r+.005,24,.004)
 if ivory:
  rows=[]
  for j in range(20):
   v=j/19;row=[]
   for i in range(40):
    a=tau*i/40
    rad=.351-.095*v+.019*sin(13*v-3*sin(a))+.008*sin(7*a-14*v)
    row.append((rad*sin(a),-rad*cos(a),(.47+.52*v)*d+.047*cos(a+2.63*v)))
   rows.append(row)
  grid(h,cloak,rows,True,False,True)
  tube(h,cloak,rows[0],.036,7,True)
  tube(h,cloak,rows[-1],.036,7,True)
 ball(g,fold if ivory else onyx,B,.204)
 section='Gauntlet '+str(s)
 scale=1.215 if flex is None else 1+.16*flex[0]
 f=g@M.Translation(B)@H@(M.Scale(scale,4) if style in ('two','point') else I)
 palm(f,s,style,flex)
 ward(f@T(0,-.134,.147),fx if style=='two' and flex is None else inlay,.93)
 ward(f@T(0,.163,.175)@Z(180),fx if style=='two' and flex is None else inlay,.953)
def lightstage(res,samples,cameraheight=3.94,scale=8.78):
 global scene
 scene=bpy.context.scene
 scene.render.engine='CYCLES';scene.cycles.device='CPU'
 scene.cycles.samples=samples;scene.cycles.max_bounces=4;scene.cycles.diffuse_bounces=1;scene.cycles.glossy_bounces=2
 scene.cycles.use_denoising=True;scene.cycles.use_adaptive_sampling=True
 scene.cycles.seed=25;scene.cycles.sample_clamp_indirect=4
 scene.render.threads_mode='FIXED';scene.render.threads=9
 scene.render.resolution_x=192*res;scene.render.resolution_y=208*res;scene.render.resolution_percentage=100
 scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
 scene.render.film_transparent=True;scene.render.filter_size=1.2
 scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
 world=bpy.data.worlds.new('Vault');world.use_nodes=True;scene.world=world
 w=world.node_tree.nodes.get('Background');w.inputs[0].default_value=(.42,.51,.64,1);w.inputs[1].default_value=.244
 cam=bpy.data.cameras.new('Portrait');camera=bpy.data.objects.new('Portrait',cam);scene.collection.objects.link(camera)
 cam.type='ORTHO';cam.ortho_scale=scale;camera.location=(0,-24,cameraheight);camera.rotation_euler=(pi/2,0,0);scene.camera=camera
 lamp('Softbox',(-4,-6,10),535,(1,.798,.594),3.73,(0,0,4))
 lamp('Platinum',(4,-4,5.2),138,(.545,.698,1),2.67,(0,0,4.4))
 lamp('Edge L',(-3,1.8,7.6),577,(.398,.673,.827),2.54,(0,0,4.3))
 lamp('Edge R',(4.1,2,7.86),1077,(1,.72,.396),2.58,(0,0,5))
 lamp('Mask catch',(-1.28,-6,6.67),56,(1,.97,.853),1.111,(0,0,6.7))
 lamp('Floor bounce',(0,-3,.26),111,(.518,.695,.828),3.48,(0,0,2.7))
 lamp('Stripbox',(3.1,-4.6,8.9),122,(1,.957,.825),1.18,(0,0,6.67))
def reset(res,samples):
 global batches,section
 bpy.ops.wm.read_factory_settings(use_empty=True)
 batches=defaultdict(lambda:([],[]));section='General';lightstage(res,samples)
def test():
 reset(3,6);materials()
 G=Z(5);cloakmesh(G,0,.05,0,0);skirt(G,0,0);torso(G,0);head(G@T(0,-.12,6.784)@X(4)@Z(-12))
 for s in (-1,1):
  leg(G,s,(.69,0,0,0))
  arm(G,s,(s*1.55,-.54,3.47),X(157)@Z(-89*s))
 bake();scene.render.filepath=str(Path('study.png').resolve());bpy.ops.render.render(write_still=True)
if __name__=='__main__':test()
def halo(p,r,rgb,strength):
 # Camera-facing falloff field in world space, rendered alongside volumetric-looking coils.
 m=bpy.data.materials.new('Sorcery / haze');m.use_nodes=True
 tree=m.node_tree;tree.nodes.clear()
 n=tree.nodes.new;l=tree.links.new
 co=n('ShaderNodeTexCoord')
 dis=n('ShaderNodeVectorMath');dis.operation='DISTANCE';l(co.outputs['Generated'],dis.inputs[0]);dis.inputs[1].default_value=(.5,.5,.5)
 def op(prev,name,num):
  a=n('ShaderNodeMath');a.operation=name;l(prev,a.inputs[0]);a.inputs[1].default_value=num;return a.outputs[0]
 fall=op(op(op(dis.outputs['Value'],'MULTIPLY',2),'SUBTRACT',1),'ABSOLUTE',0)
 # Clamp the radial edge, including square corners.
 sub=n('ShaderNodeMath');sub.operation='SUBTRACT';sub.inputs[0].default_value=1;sub.use_clamp=True
 l(op(dis.outputs['Value'],'MULTIPLY',2),sub.inputs[1])
 val=op(op(sub.outputs[0],'POWER',1.7),'MULTIPLY',strength)
 tr=n('ShaderNodeBsdfTransparent');em=n('ShaderNodeEmission');em.inputs[0].default_value=(*rgb,1);em.inputs[1].default_value=1.75
 mixn=n('ShaderNodeMixShader');l(val,mixn.inputs[0]);l(tr.outputs[0],mixn.inputs[1]);l(em.outputs[0],mixn.inputs[2])
 out=n('ShaderNodeOutputMaterial');l(mixn.outputs[0],out.inputs[0])
 # Bounding box in all axes so generated coordinate remains centered.
 mesh=bpy.data.meshes.new('Luminous field');mesh.from_pydata([(-r,0,-r),(r,0,-r),(r,0,r),(-r,0,r),(0,-.001,0),(0,.001,0)],[],[(0,1,2,3)])
 mesh.materials.append(m);ob=bpy.data.objects.new('Energy falloff',mesh);scene.collection.objects.link(ob);ob.location=p
 ob.visible_shadow=False;ob.visible_diffuse=False;ob.visible_glossy=False
def spark(g,a,b,width=.026,jag=.135,branch=1):
 a,b=V(a),V(b);rng=random.uniform
 ps=[a]
 for j in range(1,10):
  v=j/10
  ps.append(a.lerp(b,v)+V((rng(-jag,jag),rng(-jag,jag)*.5,rng(-jag,jag))))
 ps.append(b)
 tube(g,fx,ps,[width*(1-.78*j/10) for j in range(11)],6)
 tube(g@T(0,-width*.89,0),core,ps,[width*.51*(1-.8*j/10) for j in range(11)],5)
 if branch:
  for j in (3,6):
   spark(g,ps[j],ps[j]+(b-a)*.24+V((rng(-.32,.32),-.06,rng(-.3,.3))),width*.45,jag*.41,0)
def sigil(p,r,theta,rgb,tilt=0,kind=0):
 global section
 section='Rune engine'
 g=M.Translation(p)@Z(tilt)@Y(theta)
 def point(a,R,d=0):return (cos(a)*R,-d,sin(a)*R)
 def arc(R,start,end,mat,w,depth=0):
  tube(g,mat,[point(start+(end-start)*j/28,R,depth) for j in range(29)],w,6)
 def polygon(G,k,R,delta,mat,w):
  tube(G,mat,[point(tau*i*delta/k,R) for i in range(k)],w,6,True)
 # Counter-rotating astrolabe. Each nested circle connects to the glove.
 for k,rad,mat,w in [(0,1,fx,.018),(1,.923,core,.011),(2,.704,fx,.022),(3,.623,core,.009),(4,.36,fx,.02)]:
  torus(g,mat,(0,-.005*k,0),r*rad,r*rad,w*r**.5,64)
 polygon(g,4,.9*r,1,fx,.016)
 polygon(g@Y(45),4,.9*r,1,fx,.016)
 polygon(g@Y(-theta*1.61),3,r*.68,1,core,.012)
 polygon(g@Y(180-theta*1.61),3,r*.68,1,fx,.019)
 for j in range(12):
  a=j*tau/12
  G=g@Y(j*30)
  if j%3==0:arc(r*1.01,a,a+.28,core,.025,.025)
  pts=[(-.081,.766),(.004,.874),(.085,.761),(.077,.843)] if j%2 else [(-.098,.836),(.082,.801),(0,.769),(0,.878)]
  tube(G,core if j%4==0 else fx,[(x*r,-.026,z*r) for x,z in pts],.013)
  ball(G,core,(0,-.03,r*.981),.028,8)
 for j in range(5):
  a=tau*j/5
  ps=[point(a+1.9*k/16,r*(.05+.36*k/16),.056) for k in range(17)]
  tube(g,fx,ps,.022)
 ball(g,hot,(0,-.035,0),r*.135,16)
 halo(V(p)+V((0,-.04,0)),r*1.34,rgb,.488)
 halo(V(p)+V((0,-.052,0)),r*.47,rgb,.78)
 lamp('Palm radiance',V(p)+V((0,.20,0)),57*r,rgb,.351)
 for j in range(2):
  a=j*pi+theta*.027
  spark(g,point(a,.18*r,.07),point(a+1,r,.061),.022,.095,0)
def energy(p,r,rgb):
 ball(I,core,p,r*.14)
 halo(p,r,rgb,.92);lamp('Finger light',p,32*r,rgb,.3)
def fireloop(g,r,h,t,color):
 global section
 section='Crown'
 for j in range(2):
  ps=[];rs=[]
  for i in range(91):
   a=tau*i/90
   ps.append((r*cos(a),.85*r*sin(a),h+.48*sin(a+t)+.102*sin(6*a+2*t)+j*.086))
   rs.append(.02+.013*cos(a*3+t))
  tube(g,fx if j else core,ps,rs,7)
 for s in (-1,1):
  for j in range(3):
   p=(s*(1.28+j*.11),-.17-j*.19,2.4+j*.29)
   spark(g,p,(s*(1.94+.27*j),-.65+j*.07,5+.45*sin(t+j)),.031,.17)
   halo(pt(g,p),.54,color,.45)
def scintilla(col):
 # Articulated geometry, including optical falloff in the transparent film.
 global glow,gilt,frost,lum,plasma
 pure=tuple(pow(a,1.64) for a in col)
 glow=bpy.data.materials.new('Penumbra • electric haze');glow.use_nodes=True
 tr=glow.node_tree;tr.nodes.clear();n=tr.nodes.new;l=tr.links.new
 tap=n('ShaderNodeAttribute');tap.attribute_name='luminance'
 free=n('ShaderNodeBsdfTransparent');em=n('ShaderNodeEmission');em.inputs[0].default_value=(*pure,1);em.inputs[1].default_value=2.4
 m=n('ShaderNodeMixShader');l(tap.outputs['Fac'],m.inputs[0]);l(free.outputs[0],m.inputs[1]);l(em.outputs[0],m.inputs[2])
 o=n('ShaderNodeOutputMaterial');l(m.outputs[0],o.inputs[0])
 gilt=skin('Glints • gold dust',(1,.536,.077),0,.2,0,3.6)
 frost=skin('Glints • cool white',(.65,.845,1),.03,.2,0,6)
 lum=skin('Glints • colour core',tuple(min(1,a*.96+.211) for a in col),.02,.14,0,6)
 plasma=skin('Electric rim',pure,.02,.2,0,2.7)
def beam(ps,dist,opacity=.48):
 vs=[];ln=[];faces=[]
 p=list(map(V,ps))
 for i,a in enumerate(p):
  tangent=p[min(len(p)-1,i+1)]-p[max(0,i-1)]
  side=V((tangent.z,0,-tangent.x)).normalized()
  for j,b in enumerate((-.999,-.51,-.185,0,.185,.51,.999)):
   w=dist[i] if isinstance(dist,list) else dist
   vs.append(tuple(a+side*b*w+V((0,-.009,0))))
   ln.append((1-abs(b))**3.8*opacity)
   if i>0 and j>0:
    q=len(vs)-1;faces.append((q-8,q-7,q,q-1))
 mesh=bpy.data.meshes.new('Shaped radiance');mesh.from_pydata(vs,[],faces)
 attr=mesh.attributes.new(name='luminance',type='FLOAT',domain='POINT');attr.data.foreach_set('value',ln)
 mesh.materials.append(glow);ob=bpy.data.objects.new('Veil / '+section,mesh);scene.collection.objects.link(ob)
 ob.visible_shadow=False;ob.visible_diffuse=False;ob.visible_glossy=False
def flare(p,r,col,power=1,streak=1):
 p=V(p)
 ball(I,lum,p,r*.126,16)
 halo(p+V((0,-.076,0)),r,col,.71*power)
 halo(p+V((0,-.094,0)),r*.48,col,.96*power)
 for angle,sc in ((0,streak),(1.415,.582),(.826,.278),(-.574,.311)):
  d=V((cos(angle),0,sin(angle)))*sc*min(r,3.77-abs(p.x),8.05-p.z)
  pts=[p+d*j+V((0,-.151,0)) for j in (-1,-.21,0,.25,1)]
  tube(I,hot,pts,[.002,.013*r,.032*r,.011*r,.002],6)
  beam(pts,[.003,.042*r,.112*r,.048*r,.004],.49*power)
def bolt(start,finish,width=.035,rough=.172,forks=2):
 a,b=V(start),V(finish)
 rng=random.uniform;d=b-a;L=d.length
 normal=V((-d.z,0,d.x)).normalized()
 def mid(a,b,acc,n):
  if not n:return [a]
  q=(a+b)*.5+normal*rng(-acc,acc)+V((0,rng(-.28,.28)*acc,0))
  return mid(a,q,acc*.57,n-1)+mid(q,b,acc*.57,n-1)
 path=mid(a,b,L*rough,5 if L>1.38 else 4)+[b]
 n=len(path)-1;rad=[width*(1-.82*i/n)*rng(.72,1.09) for i in range(n+1)]
 tube(I,plasma,path,rad,6)
 tube(I,lum,[v-V((0,r*.92,0)) for v,r in zip(path,rad)],[r*.55 for r in rad],6)
 if width>=.021:beam(path,[r*8.86 for r in rad],.58)
 for k in range(forks):
  i=int(n*(k+1)/(forks+1));q=path[i]+.191*d+normal*L*(1 if k%2 else -1)*rng(.108,.238)
  if abs(q.x)<3.73 and .12<q.z<8.002:bolt(path[i],q,width*.464,.178,0)
def motes(p,n,r,t,up=0,amber=False):
 p=V(p)
 for j in range(n):
  a=j*2.39996+.821*t;q=(.45+.512*(j*7%15)/14)*r
  x=p.x+cos(a)*q;y=p.y+.14*sin(j)-.072*.5;z=p.z+q*sin(a)+up*(j%5)/6
  if abs(x)>3.621 or z<.221 or z>7.814:continue
  k=.014+.018*((j*5)%11)/11;d=(.046+.136*(j%13)/13)*min(1,r)
  v=V((x,y,z));w=V((.58*cos(a)+.42*sin(t+a),0,sin(a)+up))
  mat=gilt if (amber and j%4==1) else lum if j%3==0 else plasma
  tube(I,mat,[v-w*d,v,v+w*.017],[.002,k,.003],5)
def stream(path,w=.025,colour=None,veil=.175):
 ps=list(map(V,path));n=len(ps)-1
 a=[(.009+max(0,sin(pi*i/n))**.85)*w for i in range(n+1)]
 tube(I,plasma if colour is None else colour,ps,a,7)
 if veil:beam(ps,[r*veil/w for r in a],.41)
def surge(p,r,t,tilt=0,fragments=3):
 # Crescent arcs of the wavefront, each with an independent trailing curl.
 for j in range(fragments):
  ps=[]
  for k in range(42):
   i=k/41;a=t+j*tau/fragments+i*tau/fragments*.922
   x=cos(a)*r*(1-.15*i);z=sin(a)*r*(1-.15*i)
   ps.append(pt(T(*p)@X(tilt),(x,.088*cos(3*a),z)))
  stream(ps,.032 if j%2 else .021,core if j%2 else plasma)
  stream([v+V((.032*cos(t+1.34*j),-.033,.061*sin(t+1.34*j))) for v in ps],.011,seam,0)
def intercept(glove,c,t,col):
 global section
 section='Interception • electric discharge'
 p=pt(glove,(-.149,-.033,.959));r=pt(glove,(0,.221,.204));r.y-=.071
 if c==0:
  halo(r,.48,col,.42);motes(r,6,.51,t,.191);return
 if c==3:
  bolt(p,(3.356,-1.92,6.32),.025,.164,2)
  bolt(p,(2.942,-1.61,5.477),.021,.208,1)
  motes(p,13,1.07,t,.406);halo(p,.661,col,.394);return
 u=p.copy();u.y+=.383
 burst=.902 if c==2 else .638
 flare(u,burst,col,.98,.756)
 lamp('Arc flash',u+V((0,.115,.136)),66*burst,col,.332)
 lamp('Reflected arc',(1.69,-1.77,6.35),16*burst,col,.581)
 # Discharge enters at the vertical tips and forks forward, then returns through the gauntlet inlay.
 for i,(x,z,w) in enumerate(([(3.672,7.661,.065),(3.685,6.266,.033),(2.04,7.846,.025),(3.421,5.584,.024)] if c==1 else [(3.656,7.057,.091),(3.618,7.68,.054),(2.107,7.914,.051),(3.421,5.33,.045),(1.203,7.64,.024),(3.533,4.784,.027)])):
  bolt(u,(x,-1.976,z),w,.121 if i==0 else .17,3 if i<3 else 1)
 for side in (-1,1):
  q=pt(glove,(side*.382,-.28,.217))
  bolt(u,q,.019,.116,1);bolt(q,r,.009,.127,0)
 if c==2:surge(u,.781,t,-12,3)
 motes(u,20,1.141,t,.735)
 halo(r,.369,col,.369)


def nexus(p,r,t,colour):
 p=V(p);flare(p,r,colour,.92,1.46)
 lamp('Nexus • spill',p+V((0,.026,-.251)),48*r,colour,.456)
 for j in range(5):
  knots=[]
  for k in range(65):
   f=k/64;a=t+j*tau/5+f*2.61
   amp=r*(.117+.681*f**1.45+.024*sin(a*3+3.51*f))
   knots.append(p+V((amp*cos(a),.143*cos(3*a)-.108,amp*sin(a))))
  stream(knots,.04*(r**.63) if j%2 else .028,plasma if j%2 else core,.19*r)
 motes(p,18,r*1.28,t,.183,True)
def levitate(c,t):
 global section
 section='Kinetic shield • suspended stone'
 rock=skin('Meteorite',(.063,.057,.044),.29,.544,46)
 spine=skin('Basalt shards',(.107,.118,.112),.21,.549,43)
 # Parabolic flight with forward spin, irregular three-dimensional fragments.
 for i in range(18):
  d=1 if i%2 else -1
  k=i//2;ang=i*2.387+t*.63
  x=(1.397+.224*(k%4)+.227*c+.187*sin(ang))*d
  z=.36+k*.327+c*.441+.169*sin(2*ang)
  if c>=2 and d>0:
   x+=.43;z+=.341*k
  if abs(x)>3.473 or z>7.399 or (c<2 and i%3==1):continue
  r=(.058+.091*(.5+.5*sin(i*7.16+1.1)))*(1 if c in (1,2) else .79)
  p=V((x,-.638-1.076*cos(ang),z))
  h=T(*p)@Z(i*42+9*c)@Y(i*31+51*c)@X(19*i+43*c)
  loft(h,rock if i%2 else spine,[(-r,.57*r,.41*r),(0,r,.793*r,.117*r,.055*r),(.62*r,.832*r,.477*r),(.97*r,.33*r,.19*r,.11*r,.203*r)],5,False,.007)
  tube(h,plasma,[(-.714*r,-.367*r,-.21*r),(-.331*r,-.795*r,.061*r),(.41*r,-.576*r,.46*r)],.009)
  if i%3==0:
   q=p+V((.164*sin(ang),.032,.218))
   ball(I,rock,q,.037,7)
   halo(q,.193,(.004,.802,.139),.352)
  if c>=2 and d>0:
   v=p-V((.12+.036*k,0,.327))
   stream([v,v.lerp(p,.343)+V((0,-.035,-.012)),p],.012,fx,.081)
def decree(gloves,t,col):
 global section
 section='Imperative • green lightning'
 h=gloves[1]
 p=pt(h,(-.132,-.035,.798))
 u=p+V((0,.148,.044))
 lamp('Emerald flash',p+V((0,-.237,.063)),22,col,.32)
 flare(u,.624,col,.83,.746)
 for j in range(4):
  q=V((3.462-.391*j,-1.782,5.342+.769*j))
  bolt(u,q,.037 if j<3 else .022,.131,2)
 motes(u,23,1.071,t,.379,True)
 for i in (0,1):
  ps=[]
  for j in range(50):
   k=j/49;a=-.846*pi+k*1.651*pi+i*.26
   ps.append(u+V((1.149*cos(a),.155+.133*sin(a),1.11*sin(a))))
  stream(ps,.023 if i==0 else .014,plasma if i==0 else core,.183)
 q=pt(gloves[-1],(0,-.134,.217))
 plasma_flame(q,.591,t,col)
 bolt(q,q+V((-.241,.01,-1.016)),.024,.173,2)


def storm(gauntlets,chest,c,t,col):
 levitate(c,t)
 if c==3:return decree(gauntlets,t,col)
 global section
 section='Conjuration • void pulse'
 left,right=[pt(gauntlets[i],(0,-.258,.203)) for i in (-1,1)]
 for side,p in ((-1,left),(1,right)):
  if c==0:
   ward(gauntlets[side]@T(0,-.181,.161),core,1.03)
   halo(p,.507,col,.513)
  elif c==1:
   sigil(p,.946,27*side,col,side*18)
   surge(p,1.214,t+side*1.668,23*side,3);motes(p,21,1.394,t,.369,True)
   flare(p,.613,col,.94,.822)
  elif c==2 and side==1:
   # The projecting palm breaks the rotating seals into radial streams.
   surge(p,1.351,t,10,4);surge(p,1.589,t+.73,7,5)
   nexus(p,1.041,t*2,col)
   for i in range(11):
    a=.23+i*tau/11;radius=1.611+.681*sin(a*4.03+t);q=p+V((radius*cos(a),.512,radius*sin(a)))
    q.x=min(3.622,max(.237,q.x));q.z=min(q.z,7.724)
    if q.z>5.737 and q.x<1.143:continue
    v=p.lerp(q,.25)
    bolt(v,q,.039 if i%3 else .053,.116,1)
   motes(p+V((.173,0,-.103)),38,1.821,t,.167,True)
  elif c==2:
   sigil(p,.627,73*side,col,side*33)
   bolt(p,p+V((-.862,.11,-1.63)),.033,.173,2)
  else:
   sigil(p,.567+.127*side,125*side,col,side*41)
   motes(p,12,.911,t,-.338)
  if c in (1,2,3) and not (c==2 and side==1):
   bolt(p,pt(chest,(side*1.141,-.673,5.468)),.032,.133,1)
   bolt(p,pt(chest,(side*(1.719+.21*c),-.619,2.728+.351*sin(t))),.029,.167,2)
 if c==0:
  p=pt(chest,(0,-1.881,4.58));nexus(p,.718,t,col);surge(p,.821,.12,24,3)
  for a in (left,right):bolt(p,a,.033,.138,1)
 elif c==1:
  for p in (left,right):
   q=V((.047,-1.382,4.421))
   bolt(p,q,.034,.13,2)
  flare(q,.352,col,.82,1.02)
 elif c==3:
  bolt(left,right,.032,.112,3)
 # A trailing double helix winds through 3D space, disappearing behind the robe.
 for s,p in ((-1,left),(1,right)):
  knots=[]
  radius=(1.55,2.197,2.26,1.814)[c]
  for j in range(83):
   f=j/82;a=pi*(1.37*f+.5*s)+.84*t
   r=radius*(.65+.31*f+.099*cos(3.14*f+t))
   v=V((r*cos(a),1.451*sin(a),1.282+.381*sin(t+s)+2.493*f+.266*sin(2*a-.911)))
   v=v.lerp(p,max(0,(f-.69)/.31)**2)
   knots.append(v)
  stream(knots,.031 if s==1 else .022,plasma,.221)
  stream([v+V((.077*cos(t+j*.153),.025,.101+.056*cos(j*.31+t))) for j,v in enumerate(knots)],.011,fx,0)
  for j in (22,34,51,62):
   q=knots[j]
   if q.y<.28:bolt(q,q+V((.334*s,-.31,.597)),.017,.168,1)


def plasma_flame(p,r,t,col):
 global section
 section='Witchfire'
 p=V(p)
 # Nested flame fronts. Emissive threads inside a wider sheath of translucent turbulence.
 for j in range(12):
  path=[];angles=[]
  for k in range(27):
   v=k/26;h=.31+.745*(j%5)/5+.151*cos(3*j+t)
   a=j*tau/12+3.73*v+t+1.111*sin(v*5+j*.3)
   w=(.006+.319*(max(0,sin(pi*v))**.69))*(1-.33*v)*(.875+.137*sin(j*7+v*11))
   path.append(p+r*V((w*cos(a)+v*.209*sin(6*v+t+j*.144),w*sin(a),v*h)))
   angles.append(r*(.028+.279*max(0,sin(pi*v))**.78)*(1-.69*v))
  beam(path,angles,.36+.11*sin(3.4*j))
  if j%3==1:stream(path,r*(.023 if j%2 else .016),fx,.17*r)
  if j%3==0:stream(path,r*.013,core,0)
 halo(p+V((0,-.093,.201*r)),.678*r,col,.67)
 lamp('Eldritch fire',p+V((0,-.136,.216*r)),27*r,col,.237)
 ball(I,core,p+V((0,.01,r*.086)),(.101*r,.091*r,.132*r),18)
 motes(p+V((0,-.015,.291*r)),int(15*r),r*.593,t,.52*r,True)
def rest(gauntlets,c,t,col):
 if c==6:c=0
 h=gauntlets[1];p=pt(h,(0,-.291,.292));r=(.531,.938,1.371,.691)[c]
 plasma_flame(p,r,t,col)
 if c in (1,2):
  q=p+V((0,0,r*.34))
  surge(q,r*.467,t,65,3)
  bolt(q,pt(h,(.214,-.103,.482)),.022,.24,2)
  bolt(q,pt(h,(-.243,-.134,.465)),.023,.212,2)
  if c==2:
   bolt(q,q+V((.452,-.042,.788)),.022,.217,2)
   halo(q,.743,col,.245)
def spill(gauntlets,c,t,col):
 global section
 section='Sundering • fractured seal'
 h=gauntlets[-1];p=pt(h,(0,-.197,.279))
 if c==3:return
 if c==0:
  sigil(p,.635,33,col,-21);flare(p,.508,col,.81,.804)
 if c<2:
  lamp('Backfire',p+V((0,-.256,.123)),33-11*c,col,.49)
  for j in range(4):
   a=t+j*pi*.5
   bolt(p,p+V((.75*cos(a+.11),.028,.85*sin(a+.33))),.034,.211,1)
 for j in range(14 if c<2 else 7):
  a=.471*j+.24*t;rad=.621+.13*sin(j*7)+c*(.191+.094*cos(5*j))
  mid=p+V((rad*cos(a),-.1-.087*cos(3*j),rad*sin(a)-.274*c*c))
  m=T(*mid)@Y(-a*180/pi+16*j*c)
  w=.128 if c!=2 else .069
  tube(m,fx,[(-.04,-.01,-w),(.041,0,0),(.019,0,w)],.019,6)
  if c==1:ball(m,gilt,(.03,0,-.012),.036,8)
 motes(p+V((0,0,-.274*c*c)),27-6*c,1.062+c*.233,t,-.237,True)
def crossfade(gauntlets,c,t,col):
 global section
 section='Apotheosis • crossing'
 # The transition starts at the boots. A second wave falls away from the green mantle after landing.
 base=.42 if c==0 else .224
 for s in (-1,1):
  p=pt(gauntlets[s],(0,-.198,.286))
  flare(p,.574 if c==0 else .278,col,.901,.775)
  rr=1.503 if c==0 else 2.386
  knots=[]
  for j in range(81):
   u=j/80;a=2*pi*u*.71+s*pi*.5+t*.324
   v=V((rr*cos(a),1.29*sin(a),base+(3.647 if c==0 else 1.31)*u+.094*sin(3*a)))
   if c==0:v=v.lerp(p,u**5)
   knots.append(v)
  stream(knots,.044 if c==0 else .025,plasma,.302)
  stream([v+V((.114*sin(j*.174+t),.024,.086+.072*cos(j*.224+t))) for j,v in enumerate(knots)],.021,gilt,.1)
  bolt(p,(s*(1.742 if c==0 else 2.238),-.817,base+.23),.029 if c==0 else .019,.082,2)
  for j in range(18):
   f=(j+1)/19;xx=s*(1.54+.743*sin(2.4*j+t));z=.262+3.67*f
   v=V((xx,-.849,z));tube(I,gilt if j%3 else lum,[v,v+V((.055*cos(t+2*j),.011,.166+.187*sin(f*pi)))],[.023,.002],6)
 for j in range(3):
  g=T(0,0,base+.074*j)@X(82)
  torus(g,gilt if j==0 else plasma,(0,0,0),1.63+.211*j,1.274+.127*j,.012+j*.005,72)
def solar(gauntlets,c,t,col):
 global section
 section='Apotheosis • solar storm'
 for side in (-1,1):
  p=pt(gauntlets[side],(0,-.193,.251))
  flare(p,.625,col,.815,.871)
  lamp('Crown • palms',p+V((0,-.334,0)),24,col,.471)
  motes(p,31,.875,t,.235,True)
  # Broken fields of light trail around the wrists rather than running over the face.
  for j in range(2):
   q=V((side*(2.363+.388*j),-.176,1.61+.72*j+.18*c))
   bolt(p,q,.038 if not j else .019,.144,2)
   bolt(p,(side*(1.491+j*.64),.017,7.227+.27*j),.037,.117,2)
  for i in range(25):
   a=(.257+1.837*i/24)*side;rr=2.444+.046*sin(i*3)
   q=V((rr*sin(a),.68,5.441+rr*cos(a)))
   h=.174+.451*(.5+.5*cos(i*2.614+t))**2
   end=q+V((sin(a)*h,0,cos(a)*h))
   if end.z>8.041:end.z=8.041
   stream([q,q.lerp(end,.32),end],.022 if i%3 else .041,core if i%4 else hot,.206)
  for j in range(31):
   v=(j+.11)/31;f=.751+.241*sin(j*3.66+t)
   q=V((side*(1.47+f+.833*sin(j*4)),.221+.962*cos(j),1.464+v*5.866))
   if q.x*p.x>0:stream([q,q+V((.025,0,.105)),q+V((.067,0,.144+.18*f))],.024,gilt if j%3 else hot,.151)
 # A much wider, moving spiral with a luminous edge through the hem.
 for j in range(3):
  path=[]
  for k in range(81):
   f=k/80;a=-.533+pi*f*1.241+j*2.086+t*.497;r=2.676-.355*sin(pi*f)
   path.append(V((r*cos(a),1.348*sin(a),1.116+.112*c+3.373*f+.221*sin(a*4+t))))
  stream(path,.024 if j==0 else .038,fx,.33)
  stream([v+V((.111*sin(j+t+k*.081),0,.088+.064*cos(.122*k))) for k,v in enumerate(path)],.014,core,0)


def sentinel(g,t,c,side,alloy,suit,lining,led):
 global section
 section='Sentinel '+str(side)+' • armour'
 neck=g@T(0,0,-.686)
 cyl(neck,black,(0,0,-.198),(0,0,.338),.356,.399,14)
 for i in range(3):cyl(neck,mail,(0,0,-.046+i*.081),(0,0,.021+i*.081),.491,.469,12,.01)
 # Launching torsos appear from a pair of spatial fractures behind the mantle.
 if c>=2:
  loft(g,suit,[(-2.392,.72,.405),(-2.04,.861,.545),(-1.739,1.034,.592),(-1.248,1.081,.57),(-.921,.81,.46),(-.728,.438,.391)],12,False,.026)
  for k in (-1,1):
   P=lambda mat,arr,b=.018:plate2(g,mat,arr,k,b)
   P(alloy,[(.024,-1.081,.522),(.738,-.878,.459),(1.013,-1.166,.372),(.872,-1.622,.489),(.344,-1.779,.634),(.11,-1.546,.668)])
   P(mail,[(.084,-1.161,.581),(.718,-.977,.476),(.829,-1.027,.469),(.091,-1.264,.608)])
   P(lining,[(.112,-1.841,.622),(.825,-1.673,.501),(.721,-2.131,.446),(.185,-2.267,.562)])
   for i in range(3):
    tube(g,boot,[(k*.281,-.632,-1.896-i*.089),(k*.621,-.557,-1.814-i*.089)],.021,6)
   h=g@T(1.064*k,0,-1.272)@Y(-k*14)
   for j in range(2):
    cyl(h,dark,(0,0,-1.018+j*.281),(0,0,-.682+j*.281),.295+.019*j,.309+.035*j,12,.014)
   loft(h,alloy,[(-.398,.407,.488),(-.346,.429,.506),(-.12,.435,.524),(.157,.413,.442),(.354,.294,.318),(.405,.163,.187)],10,False,.039)
   for z in (-.331,-.176):
    cyl(h,lining,(0,0,z),(0,0,z+.066),.459,.446,12,.009)
   for j in [-1,0,1]:ball(h,steel,(j*.088,-.468,-.236),.023,8)
   P(suit,[(.241,-.722,.361),(.582,-.654,.36),(.938,-.919,.291),(.238,-1.073,.531)])
  for m,z,r in [(dark,-.585,.221),(mail,-.628,.183),(black,-.654,.142),(plasma,-.67,.088)]:
   cyl(g,m,(0,z,-1.813),(0,z-.044,-1.813),r,r,12,.01)
  torus(g,fx,(0,-.719,-1.813),.113,.113,.016,28)
 if c>1:
  # Fully articulated fists, pauldrons and leg armour emerging above the horizon.
  for k in (-1,1):
   h=g@T(1.103*k,0,-1.367)@Y(-k*8)
   fore=h@T(0,0,-.923)@X(-13)
   loft(fore,suit,[(-1.067,.218,.258),(-.944,.273,.286),(-.546,.353,.39),(-.313,.352,.381),(-.164,.244,.264),(.071,.215,.233)],10,False,.028)
   for j,u in enumerate((-.41,-.571,-.905)):
    r=.366-.044*j
    cyl(fore,lining if j==0 else dark,(0,0,u),(0,0,u-.102),r,r-.031,12,.019)
   ball(fore,dark,(0,-.092,-1.218),(.282,.305,.293),12)
   for j in range(4):
    L=fore@T((j-1.5)*.118,-.308,-1.288)
    box(L,alloy,(0,0,0),(.117,.15,.232),.031)
    box(L,suit,(0,.078,-.131),(.115,.164,.127),.024)
   box(fore,suit,(-k*.216,-.211,-1.159),(.212,.211,.29),.051)
   if c==4:continue  # The lower body is still on the other side of the portal.
   L=g@T(.418*k,0,-2.869)@Y(-k*13)
   loft(L,alloy,[(-1.298,.276,.272),(-1.122,.312,.294),(-.592,.408,.396),(-.15,.397,.371),(.083,.347,.367)],12,False,.02)
   for j in range(4):
    cyl(L,suit,(0,0,-.271*j),(0,0,-.271*j-.119),.434-j*.02,.421-j*.021,12,.019)
   plate2(L,mail,[(0,-1.243,.337),(.216,-.97,.329),(.156,-.327,.398),(0,-.228,.438)],k,.016)
  loft(g,dark,[(-3.093,.518,.421),(-2.787,.829,.422),(-2.533,.803,.456),(-2.264,.724,.42)],12,False,.026)
  for z in (-2.488,-2.666,-2.833):
   loft(g,suit,[(z,.82,.458),(z+.085,.794,.443)],12,False,.018)
  box(g,alloy,(0,-.422,-2.655),(.538,.173,.419),.022)
  box(g,mail,(0,-.52,-2.665),(.327,.056,.209),.025)


 # Recessed jaw, three-piece face and crest. Front and side facets carry separate roughness.
 section='Sentinel '+str(side)+' • helm'
 h=g@X(15 if c==1 else 8 if c==2 else 3+3*side)@Z(-side*(6+c*1.5))
 loft(h,alloy,[(-.664,.359,.281,0,-.056),(-.43,.491,.446),(.124,.629,.593),(.35,.593,.564),(.543,.449,.445),(.618,.279,.311)],14,False,.024)
 for k in (-1,1):
  P=lambda mat,arr,b=.011:plate2(h,mat,arr,k,b)
  P(suit,[(0,.56,.332),(.327,.501,.372),(.548,.269,.383),(.544,.126,.433),(.34,.048,.594),(0,.132,.647)])
  P(lining,[(0,.598,.314),(.091,.578,.324),(.099,.167,.653),(0,.137,.666)])
  P(dark,[(.103,.129,.659),(.494,.173,.495),(.481,-.167,.447),(.278,-.248,.571),(.102,-.11,.657)])
  P(black,[(.026,.104,.663),(.49,.077,.519),(.464,-.099,.508),(.156,-.144,.661),(.03,-.048,.673)])
  P(mail,[(.302,-.163,.625),(.512,-.074,.471),(.462,-.344,.446),(.329,-.544,.398),(.255,-.286,.578)])
  P(lining,[(0,.054,.69),(.077,.043,.674),(.158,-.245,.644),(0,-.324,.675)])
  P(boot,[(.011,-.31,.668),(.173,-.274,.633),(.267,-.364,.584),(.211,-.618,.534),(0,-.64,.578)])
  P(dark,[(0,-.374,.676),(.171,-.357,.621),(.19,-.486,.598),(0,-.494,.624)])
  for i in range(3):tube(h,mail,[(.044*k,-.661,-.375-.038*i),(.166*k,-.628,-.371-.038*i)],.006,5)
  cyl(h,suit,(k*.489,.02,-.053),(k*.662,.02,-.053),.281,.211,9,.019)
  cyl(h,mail,(k*.664,.02,-.053),(k*.696,.02,-.053),.171,.167,12,.017)
  P(suit,[(.484,.158,.411),(.641,.123,.247),(.591,-.282,.234),(.429,-.447,.401)],.013)
  torus(h,dark,(k*.234,-.664,-.019),.114,.067,.024,19)
  ball(h,led,(k*.234,-.692,-.019),(.061,.04,.042),14)
  p=pt(h,(k*.234,-.758,-.019));halo(p,.222,(.001,.821,.318),.423 if c>1 else .23)
  if c>1:ball(h,lum,(k*.234,-.732,-.019),(.023,.007,.022),12)
def summoning(gauntlets,c,t,col):
 global section
 alloy=skin('Sentinel • hematite',(.077,.072,.091),.879,.364,37)
 suit=skin('Sentinel • plated shell',(.064,.043,.063),.711,.348,44)
 lining=skin('Sentinel • brow',(.136,.127,.106),.797,.345,52)
 led=skin('Sentinel • activated optics',(.002,.875,.241),.11,.254,0,4.01 if c>1 else .42)
 for s in (-1,1):
  p=pt(gauntlets[s],(0,-.21,.241))
  if not c:
   flare(p,.413,col,.781,.854)
   q=V((s*2.129,.6,4.133))
   bolt(p,q,.034,.121,2);surge(q,.597,t+1.812*s,56,3)
   continue
  x=s*(2.433+.028*sin(t));z=(0,5.872,6.826,7.258)[c]+s*.092
  g=T(x,1.943,z)@Z(-s*5)@M.Scale(.706 if c>1 else .843,4)
  sentinel(g,t,c,s,alloy,suit,lining,led)
  section='Gateway '+str(s)
  gate=V((x,1.113,z-(.654 if c==1 else 2.891)))
  # Oblique spirals thread in front of and behind the steel.
  for i in range(3):
   knots=[]
   for j in range(67):
    k=j/66;a=i*tau/3+k*3.968+t
    radius=(1.027 if c==1 else 1.231)*(.907+.081*cos(3*a-.388))
    knots.append(gate+V((radius*cos(a),.894*sin(a),.423*sin(a+.457)+.813*k-.232+i*.042)))
   stream(knots,.041 if i==0 else .025,core if i==1 else plasma,.182)
  if c>1:
   for k in range(2):
    path=[gate+V(((i-27)/27*1.284,-.932+.051*cos(.355*i),-.123+.067*cos(i*.32+t)+.061*k-.102*sin(i*.099+t))) for i in range(55)]
    stream(path,.053 if k==0 else .031,plasma if k==0 else core,.312)
   motes(gate+V((s*.92,-.89,-.312)),17,.631,t,.627,True)
  halo(gate+V((0,-.074,0)),1.156,col,.619)
  motes(gate,25,1.382,t+.416*s,.917,True)
  flare(p,.542 if c==2 else .36,col,.915,.874)
  bolt(p,gate+V((s*.863,0,.412)),.029,.153,2)
  bolt(p,pt(g,(.02,-.71,-.44 if c==1 else -1.786)),.034,.146,2)
  lamp('Gateway • underlight',gate+V((0,-.801,.118)),41,col,.59)
  lamp('Colossus • edge',pt(g,(.663*s,-.426,.81)),9,(.463,.641,1),.551)
  if c>1:
   halo((x,1.195,z-1.663),1.122,(.032,.053,.074),.226)
   if s==1:
    p0=V((1.486,1.775,6.343+.118*c))
    flare(p0,.358,(1,.607,.197),.456,.814)
    halo(p0,.922,(1,.521,.11),.441)
    lamp('Horizon',p0,71,(1,.556,.193),.674)
  if c>=2:
   for i in range(2):
    q=pt(g,(s*(.974+i*.26),-.928,-1.066))
    bolt(q,pt(g,(s*(.626+.38*i),-.399,.487+.141*i)),.017,.132,2)
    motes(q,12,.756,t,.61)
  else:
   surge((x,.794,z-.171),1.079,t,0,3)


def marble_throne(g,t,col):
 global section
 section='Throne • dais'
 stone=skin('Thassos • sunlit limestone',(.557,.507,.392),.047,.34,35)
 ivorytile=skin('Ivory onyx • cut edge',(.753,.689,.553),.036,.31,23)
 mica=skin('Ash marble',(.164,.139,.114),.23,.352,26)
 giltEdge=skin('Gold leaf',(.726,.404,.114),.87,.247,32)
 slate=skin('Basalt',(.045,.038,.037),.444,.322,45)
 if not ivory:
  stone=skin('Throne • dark steel',(.048,.045,.038),.633,.31,53)
  ivorytile=skin('Throne • brass',(.22,.157,.076),.75,.302,31)
  mica=skin('Throne • volcanic stone',(.022,.026,.028),.275,.38,45)
 for z,w,d,h,ma in [(.003,5.962,4.115,.128,mica),(.113,5.897,4.054,.06,giltEdge),(.164,5.719,3.918,.11,stone),(.276,4.669,2.842,.174,mica),(.449,4.58,2.799,.061,giltEdge),(.501,4.447,2.716,.344,stone)]:
  box(g,ma,(0,-.51 if z<.26 else -.075,z+h*.5),(w,d,h),min(h*.26,.055))
 box(g,slate,(0,-.059,1.31),(3.774,2.247,.976),.114)
 box(g,mica,(0,-.059,1.78),(3.867,2.251,.246),.087)
 # The long raised back has a fine gilt centre spine, notched frame and projecting lateral arms.
 section='Throne • central spine'
 for s in (-1,1):
  pieces=[
   (stone if ivory else slate,[(0,1.18),(2.093,1.18),(2.061,3.217),(1.63,4.022),(1.475,5.87),(.938,7.316),(0,7.316)],1.282),
   (ivorytile if ivory else mica,[(0,1.363),(1.948,1.363),(1.906,3.639),(1.414,4.31),(1.321,5.886),(.876,7.332),(0,7.332)],1.072),
   (bronze,[(0,2.066),(1.628,2.066),(1.304,3.814),(.984,5.291),(.784,7.299),(0,7.299)],.912),
   (stone if ivory else slate,[(0,2.137),(1.294,2.137),(1.132,3.814),(.785,4.912),(.661,7.228),(0,7.228)],.791)]
  for ma,P,y in pieces:
   panel(g,ma,[(s*x,y,z) for x,z in (P if s==1 else P[::-1])],.172,.029)
  for j,(xbot,xtop,zbot,ztop,y,w) in enumerate([(1.828,.898,3.415,7.265,1.058,.031),(1.671,.831,3.777,7.212,1.028,.015),(.972,.681,4.21,7.278,.772,.034)]):
   tube(g,giltEdge if j%2==0 else inlay,[(s*xbot,y,zbot),(s*xtop,y,ztop),(0,y,ztop)],w,7)
  # The bevel of a lateral fin catches the key light.
  for i in range(3):
   x=1.387+.207*i;y=1.014-.14*i;z=6.211-i*.69
   P=[(x-.146,2.948),(x+.06,2.948),(x+.049,3.712),(x-.066,z-.571),(x-.34,z)]
   panel(g,ivorytile if ivory and i==0 else mica,[(s*a,y,b) for a,b in (P if s==1 else P[::-1])],.23,.026)
   tube(g,giltEdge,[(s*(x-.336),y-.025,z-.024),(s*(x-.06),y-.025,z-.577),(s*(x+.05),y-.025,3.715)],.022)
  P=[(1.55,2.801),(2.883,3.084),(2.901,3.302),(2.147,3.102),(1.55,3.052)]
  panel(g,mica,[(s*x,-.014,z) for x,z in (P if s==1 else P[::-1])],.567,.037)
  tube(g,giltEdge,[(s*1.68,-.035,3.026),(s*2.149,-.035,3.091),(s*2.889,-.035,3.291)],.028)
  tube(g,gold,[(s*1.68,-.03,2.906),(s*2.149,-.03,2.986),(s*2.889,-.03,3.172)],.018)
 for x in (-.144,0,.144):
  box(g,giltEdge,(x,.725,6.02),(.057 if x else .114,.064,2.629),.013)
 for u,m,d in [(1,giltEdge,.693),(.778,slate,.633),(.569,inlay,.59)]:
  box(g@T(0,d,6.798)@Y(45),m,(0,0,0),(.68*u,.069,.68*u),.017)
 for i in range(7):
  box(g,giltEdge if ivory else gold,(0,.575,6.541+i*.085),(.08+(3-abs(i-3))*.098,.032,.023),.008)
 for s in (-1,1):
  for i in range(14):
   L=g@T(s*.874,.799,7.029-.209*i)@Y(s*8)
   box(L,giltEdge,(0,0,0),(.052,.046,.155),.013)
 # Traces of the divine corona grow from the backrest once the white mantle appears.
 if ivory:
  section='Throne • solar inlay'
  center=5.07
  for r,m,y,w in [(1.63,giltEdge,.717,.021),(1.582,ivorytile,.693,.023),(1.468,gold,.691,.036),(1.424,core,.663,.014),(1.257,giltEdge,.638,.032),(1.174,fx,.61,.019),(1.068,giltEdge,.63,.016)]:
   torus(g,m,(0,y,center),r,r,w,86)
  for j in range(52):
   h=g@T(0,.595,center)@Y(j*360/52)
   box(h,giltEdge,(0,0,1.329),(.035,.035,.137 if j%3 else .219),.006)
   if j%3==0:ball(h,core,(0,-.025,1.377),.021,8)
 section='Throne • armrests'
 for s in (-1,1):
  h=g@T(1.637*s,-.39,0)
  box(h,stone,(0,0,1.816),(.779,2.333,2.381),.091)
  for z,d,w,mat in [(2.969,.197,.854,ivorytile),(2.861,.064,.819,giltEdge),(2.714,.168,.781,mica),(.895,.105,.841,giltEdge),(.755,.211,.926,stone)]:
   box(h,mat,(0,0,z),(w,2.456,d),.016 if d<.1 else .042)
  box(h,mica,(0,-1.188,1.827),(.594,.093,1.711),.033)
  for side in (-1,1):
   box(h,giltEdge,(side*.284,-1.268,1.806),(.044,.066,1.756),.01)
   box(h,ivorytile,(side*.165,-1.264,1.706),(.093,.074,1.523),.021)
  box(h,bronze,(0,-1.269,1.722),(.081,.062,1.552),.008)
  for r,y,mat in [(.314,-1.281,giltEdge),(.26,-1.316,slate),(.213,-1.338,inlay)]:
   cyl(h,mat,(0,y+.062,2.192),(0,y,2.192),r,r,10,.012)
  ward(h@T(0,-1.353,2.192),giltEdge,1.402)
  for j in range(3):
   box(h,ivorytile,(s*(.344+.094*j),.119*j,1.559),(.098,1.78-j*.202,2.445-.491*j),.028)
 for s in (-1,1):
  origin=pt(g,(s*1.118,.32,5.423))
  halo(origin,.847*min(1,g.col[2].to_3d().length),col,.417)
  lamp('Niche • backlight',pt(g,(s*1.089,.384,5.533)),31,col,.51)
def seatcloth(g,t):
 global section
 section='Emperor • train'
 for s in (-1,1):
  fabric=[]
  for j in range(41):
   v=j/40;row=[]
   for i in range(28):
    u=i/27
    x=s*(.531+.641*u+(.146+.891*u)*v**.615+(.244+.912*u)*v**3+.107*sin(4*pi*u+.821*v)+.077*sin(pi*v)*sin(u*21-.11*t))
    y=.145+.42*u-.13*cos(u*4*pi+3.47*v)-.872*v**3
    z=4.728-4.512*v-.241*u*(1-v)+.16*v**3*(.5+.5*cos(5.63*pi*u+.831*v))
    row.append((x,y,z))
   fabric.append(row)
  grid(g,cloak,fabric,False,False,True,rev=s>0)
  tube(g,fold,fabric[-1],.027)
  tube(g,cloak,[row[-1] for row in fabric],.027)
 section='Emperor • lap folds'
 loft(g,velvet,[(1.904,.894,.782,0,-.173),(2.154,1.015,.824,0,-.186),(2.352,.953,.705,0,-.169),(2.545,.826,.637,0,-.089)],38)
 # Over the lap from the belt, then under gravity between two bent knees.
 folds=[]
 for j in range(35):
  v=j/34;row=[]
  for i in range(49):
   u=(i-24)/24
   x=(.849+.528*v**.424)*u
   y=-.531-min(v*2.33,1.762)+.184*abs(u)**4+.109*cos(u*13+v*4.17)*v+.054*cos(24*u+v*3.18)*v
   z=2.404+.066*sin(v*pi)+.284*(abs(u)*1.42)**1.67*sin(v*2.33)
   z+=v*(.083*sin(10*u-8*v+t*.048)+.04*sin(26*u+3*v)-.063*cos(u*6+3*v))
   z-=max(0,(v-.51-.223*abs(u))/.45)**1.5*(1.177-.57*abs(u)+.153*sin(5*u))
   z-=.887*abs(u)**6*v**.42
   for side in (-1,1):
    dist=(x-side*.791)**2+max(0,z-2.311)**2
    if dist<.237:
     y=min(y,-1.594-.201*side-sqrt(.237-dist))
   row.append((x,y,z))
  folds.append(row)
 grid(g,cloak,folds,False,False,True,rev=True)
 tube(g,cloak,folds[-1],.031)
def court(c,t,col):
 global section
 g=M.Scale(1.053,4)
 marble_throne(g,t,col)
 seatcloth(g,t)
 body=g@T(0,0,-1.217)
 for s in (-1,1):
  leg(body,s,((1.102+.221*s if c==0 else .889+.07*s),-1.598-.217*s,1.505,0))
 G=body@T(0,0,3.812)@X([8,2,-3,0][c])@Z([-9,-3,0,-3][c])@T(0,0,-3.812)
 torso(G,t);neck=G@T(0,-.1,6.789)
 section='Emperor • baldric'
 b=G@T(0,-.061,3.996)
 loft(b,onyx,[(-.205,.819,.613),(-.18,.861,.702),(.151,.853,.652),(.199,.817,.598)],32)
 box(b,onyx,(0,-.699,0),(.724,.114,.41),.021)
 for rx,rz,d,w,m in [(.353,.204,-.774,.049,bright),(.302,.163,-.79,.014,inlay)]:
  tube(b,m,[(-rx,d,rz),(rx,d,rz),(rx,d,-rz),(-rx,d,-rz)],w,8,True)
 box(b,bright,(.161,-.809,0),(.342,.044,.039),.01)
 head(neck@Z([16,0,12,6][c])@X([1,1,0,6][c])@Y(2*cos(t)),neck)
 for s in (-1,1):
  if s==-1 or c==0:
   W=((1.398 if s>0 else 1.051)*s,-1.472,4.517+.089*s) if c==0 else (1.543*s,-1.411,4.496)
   H=Z(s*4)@X(102)@Z(-s*22)
   arm(G,s,W,H,'fist' if c==0 and s<0 else 'relax')
  else:
   W=[None,(1.51,-1.227,4.735),(1.651,-.958,5.289),(1.624,-1.117,5.068)][c]
   H=Z(24)@X([0,59,18,41][c])@Z(165)
   arm(G,s,W,H,'ask' if c!=2 else 'two')
   p=pt(G@T(*W)@H,(0,-.208,.485 if c!=2 else .976))
   if c==1:
    motes(p,11,.448,t,.545,True);flare(p,.278,col,.81,1)
   else:
    q=p+V((.114,0,.34))
    flare(q,.536,col,.956,1.063);surge(q,.531,t,23,4);motes(q,18,.634,t,.37,True)
    bolt(p,q,.024,.171,1);lamp('Decree • gold',q,16,col,.46)
 if c==1:
  for s in (-1,1):
   bolt(pt(g,(s*1.473,-1.436,3.131)),pt(g,(s*2.143,-1.421,5.531)),.031,.211,2)
   motes(pt(g,(s*1.981,-.5,4.751)),18,.841,t,.484,True)
 for s in (-1,1):
  motes(pt(g,(s*2.327,-.281,4.218)),16,1.073,t,1.135,True)


def pose(row,c,phase=None):
 global section
 t=c*pi/2 if phase is None else phase
 run=row in (1,2,11,12,13,14,15,16)
 white=row==4 and c in (1,2)
 cast=run or row==7 or (row==6 and c>0) or white or (row==3 and c in (1,2))
 materials(white or (row==8 and c>0),cast or (row==8 and c>0))
 green=(.0002,.792,.092);blue=(.015,.37,1);sun=(1,.526,.064);red=(1,.056,.005)
 rgb=sun if white or (row==8 and c>0) else blue if row==3 else red if row==5 else green
 emission(rgb);scintilla(rgb)
 from ascendant import story,omen
 if row==8:
  court(c,t,rgb);omen(c,t);return
 yaw,tilt,lean,twist=0,0,0,0
 face,chin,roll=0,2.5,0
 lift,bob,breath=0,0,0
 wind,drift,flare=.08,.01,.04
 stride=0
 feet={s:(.69,-.032*s,.01,0) for s in (-1,1)}
 arms={};gauntlets={}
 if row==0:
  t=0 if c==6 else t
  u=0 if c==6 else c
  yaw=-13;breath=.034*sin(t);chin=[4,6,8,3][u]
  arms[1]=([(1.817,-.911,3.903),(1.927,-1.128,4.147),(2.121,-1.226,4.471),(1.994,-1.115,4.116)][u],Z(41)@X([79,68,62,72][u])@Z(177),'ask')
  arms[-1]=((-1.474,-.672,3.521+.058*sin(t)),X(153)@Z(80),'fist')
  wind=.174+.132*sin(t);drift=.333*sin(t+.2);flare=.091+.093*sin(t)
  twist=3.14*sin(t);face=[5,18,27,10][u]-twist
 elif row in (9,10):
  a=((row-9)*8+c)*tau/16
  arms[1]=((1.734,-.946,3.892),Z(44)@X(79)@Z(177),'ask')
  arms[-1]=((-1.482,-.657,3.519),X(153)@Z(80),'fist')
  face=43*sin(a);chin=3-21*cos(a)
  twist=6*sin(a);t=0;lean=-2*cos(a);wind=.11;drift=.03*sin(a)
 elif run:
  # Hover on a fixed pair of boots. Pitch into the pull, turn the mask
  # toward the heading and let the heavier cloth follow a quarter beat later.
  from compass import HEADINGS
  az=tau*HEADINGS.index(row)/8
  dx,dz=sin(az),cos(az)
  yaw=dx*(56+6*dz)-7*(1-abs(dx))
  face=-.24*yaw;chin=3-18*dz;roll=-5*dx
  lean=4+5*abs(dx)-4*dz
  twist=-6*dx
  lift=.73+.068*sin(t)
  wind=1.68+.16*sin(t-.94)
  drift=-.54*dx+.135*cos(t-.83)
  flare=.34+.048*sin(t-.32)
  for s in (-1,1):
   # The raised knee stays on one side throughout a full orbit.
   leading=s==(-1 if dx>0 else 1)
   feet[s]=(.44,-.19 if leading else .41,.39 if leading else .13,19 if leading else 26)
   reach=2.44+.10*cos(t)
   arms[s]=((s*reach,-.82-.22*s*dx,4.15+.39*dz+.24*s*dx+.066*sin(t)),Y(s*(116-12*dz))@X(22),'cast')
  if row in (1,2):
   # Bank the entire pelvis around the flight axis. Keep the eyes level.
   yaw=dx*66
   chin=-39;face=-12*dx;roll=-4*dx
   lean=6;twist=-4*dx
   wind=.72+.16*sin(t-.94)
   drift=.52*dx+.13*cos(t-.83)
   flare=.13
   for s in (-1,1):
    near=s*dx<0
    feet[s]=(.46,.32 if near else -.24,.12 if near else .61,34 if near else 25)
    arms[s]=((s*(2.02 if near else 1.84),.45 if near else -1.63,3.59 if near else 4.79+.07*sin(t)),Y(s*132)@X(18),'cast')
 elif row==3:
  yaw=[1,6,9,4][c];face=[8,22,34,14][c];chin=[3,-1,-5,3][c];twist=[0,2,3,0][c]
  drift=-.153*c
  W=[(1.617,-.792,4.078),(1.776,-1.354,5.448),(1.532,-1.512,5.802),(1.781,-1.169,5.095)][c]
  arms[1]=(W,Z([122,148,157,123][c])@Y([-48,-14,-3,-26][c])@X([18,-5,-4,2][c]),'two')
 elif row==4:
  lift=[0,.198,.239,0][c];bob=[-.286,0,.014,-.135][c];lean=[10,-2,-3,5][c]
  chin=[11,-8,-15,2][c];wind=[.18,.88,.76,.39][c];flare=[.23,.62,.804,.26][c]
  for s in (-1,1):
   feet[s]=([.754,.47,.42,.711][c],[.08,.68,.91,.01][c],[.018,.561+.092*s,.943+.129*s,.01][c],[0,17,21,0][c])
   if c==0:arms[s]=((.734*s,-1.244,4.11),X(102)@Z(-87*s),'fist')
   if c==1:arms[s]=((2.53*s,-1.096,4.889),Y(74*s)@X(21),'cast')
   if c==2:arms[s]=((2.685*s,-.775,5.835),Y(51*s)@X(21),'open')
   if c==3:arms[s]=((1.928*s,-.634,3.862),Y(123*s)@X(9),'relax')
 elif row==5:
  face=[-8,-19,-16,-2][c];chin=[6,19,27,13][c];lean=[3,9,17,8][c];roll=-6*sin(t*.5)
  bob=[0,-.041,-.23,-.093][c];drift=.24
  arms[-1]=([(-1.25,-1.28,4.93),(-.88,-1.32,4.651),(-.73,-1.25,4.266),(-1.4,-.78,3.63)][c],Y(-16)@X(47+18*c),'fist' if c>0 else 'cast')
 elif row==6:
  chin=[12,2,-8,-4][c];roll=2.319*sin(t);face=[-11,1,7,-8][c]
  wind=[.229,.565,1.103,.726][c];twist=2.018*sin(t);flare=[.083,.292,.428,.364][c]
  for s in (-1,1):
   W=[(.848*s,-1.497,4.345),(1.847*s,-1.377,4.271+.161*s),(2.661*s,-.938,4.834),(2.543*s,-.873,4.583-.116*s)][c]
   H=Z([18,46,81,72][c]*s)@X([51,71,65,71][c])@Z(174)
   arms[s]=(W,H,'fist' if not c else 'cast')
 elif row==7:
  yaw=[0,0,1,-6][c];twist=[-4,1,4,-20][c];lean=[8,-3,9,-3][c]
  face=[4,-1,7,14][c];chin=[14,-3,-6,5][c]
  wind=[.36,.856,1.234,.821][c];drift=[.103,-.076,-.474,.154][c];flare=[.216,.516,.745,.462][c]
  for s in (-1,1):
   if c==0:arms[s]=((s*.916,-1.528,4.426-s*.117),Z(-s*51)@Y(s*-45)@X(7),'cast')
   if c==1:arms[s]=((s*2.303,-1.269,4.984+.062*s),Z(s*4)@Y(s*45)@X(2),'cast')
   if c==2:arms[s]=((1.501,-2.092,5.284),Z(16)@Y(10)@X(-7),'cast') if s==1 else ((-2.091,-.776,4.246),Z(-13)@Y(-54)@X(8),'cast')
   if c==3:arms[s]=((2.441,-1.799,5.941),Z(27)@Y(19)@X(7),'point') if s==1 else ((-1.613,-.716,3.517),X(157)@Z(89),'relax')

 base=T(0,0,lift)@Z(yaw)
 if run:base=base@M.Scale(.906,4)
 if row in (1,2):
  base=T(.45*dx,0,.03)@base@T(0,0,3.82)@X(38+1.4*sin(t))@T(0,0,-3.82)
 lower=base@T(0,0,bob)
 chest=lower@T(0,0,3.82)@Z(twist)@X(lean)@T(0,0,-3.82+breath)
 cloakmesh(lower,t,wind,drift,flare,lean)
 skirt(lower,t,1 if run else 0,feet,bob)
 for s in (-1,1):
  xf,y,z,a=feet[s]
  leg(lower,s,(xf,y,z-bob,a))
 torso(chest,t)
 head(chest@T(0,-.113,6.784)@Z(face)@X(chin)@Y(roll),chest@T(0,-.113,6.784))
 for s in (-1,1):
  W,H,st=arms.get(s,((s*(1.56+.058*sin(t)),-.51+.063*s*sin(t),3.47+.108*sin(t+s)),X(157)@Z(-89*s),'relax'))
  arm(chest,s,W,H,st)
  glove=chest@M.Translation(W)@H
  gauntlets[s]=glove
  if row==3 and s==1:intercept(glove,c,t,rgb)
 if run:
  from compass import slipstream
  slipstream(row,c,gauntlets)
  section='Motion • falling embers'
  for j in range(8):
   a=j/7;v=pt(lower,((.41+.48*sin(3*j+t))*(-1)**j,1.604+.932*a,.763+.613*a+.167*sin(j+t)))
   if abs(v.x)<3.315:
    tube(I,fx if j%3 else gilt,[v,v+V((.037*sin(t+j),0,.052+.065*a))],[.014,.002],5)
 if row==6:summoning(gauntlets,c,t,rgb)
 if row==5:spill(gauntlets,c,t,rgb)
 if row==4 and not white:crossfade(gauntlets,c,t,rgb)
 if white:
  solar(gauntlets,c,t,rgb)
  section='Ascension'
  for s in (-1,1):
   for r in (2.32,2.431):
    ps=[]
    for j in range(61):
     f=j/60;a=.12+1.936*f
     ps.append((s*r*sin(a),.22-.64*f,5.54+r*cos(a)))
    tube(I,fx if r==2.32 else core,ps,[.009+.016*sin(pi*j/60) for j in range(61)],6)
   for j in range(9):
    ang=s*(30+j*8+c*2)
    G=T(0,.196,5.54)@Y(ang)@T(0,0,2.394)
    tube(G,fx,[(0,0,-.17),(-.048,0,-.036),(0,0,.27+.108*(j%2)),(.048,0,-.036)],.016,6,True)
    ball(G,core,(0,-.015,.009),.044,9)
  halo((0,1.08,5.45),2.687,sun,.556)
  lamp('Ascension',(0,-.97,2.2),54,(1,.826,.42),1)
 if not run:story(row,c,t,gauntlets,chest,rgb)
 if row in (9,10):
  from compass import gaze
  gaze(row,c,chest)
def frame(row,c,res=2,samples=10,folder='frames',save=False):
 start=time.monotonic();random.seed(row*9+c);reset(res,samples);pose(row,c);bake()
 path=Path(folder).resolve();path.mkdir(exist_ok=True,parents=True)
 scene.render.filepath=f"//{row:02}-{c}.png" if save else str(path/f"{row:02}-{c}.png")
 if save:
  bpy.ops.wm.save_as_mainfile(filepath=str(path/f'{row:02}-{c}.blend'))
 scene.render.filepath=str(path/f"{row:02}-{c}.png")
 bpy.ops.render.render(write_still=True)
 print(f'{row}/{c} {time.monotonic()-start:.2f}s',flush=True)
