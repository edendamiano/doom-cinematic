"""Release regression tests. Run from the top level with python3 -m unittest discover."""
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile
from studio import verify
class NativePetTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.file=Path(__file__).resolve().parent.parent/'release'/'Doom.zip'
  cls.files=verify.unpack(cls.file)
 def test_repeat_install(self):
  with TemporaryDirectory() as tmp:
   for _ in range(2):verify.install(self.files,tmp)
   target=Path(tmp)/'pets'/verify.ID
   self.assertEqual({f.name:f.read_bytes() for f in target.iterdir()},self.files)
 def test_does_not_overwrite_user_edits(self):
  with TemporaryDirectory() as tmp:
   target=Path(tmp)/'pets'/verify.ID
   target.mkdir(parents=True)
   manifest=target/'pet.json';manifest.write_text('edited')
   with self.assertRaises(FileExistsError):verify.install(self.files,tmp)
   self.assertEqual(manifest.read_text(),'edited')
   self.assertFalse((target/'spritesheet.webp').exists())
 def test_invalid_archive(self):
  f=io.BytesIO()
  with ZipFile(f,'w') as z:z.writestr('../unrelated.txt','test')
  with self.assertRaises(ValueError):verify.unpack(f)
 def test_corrupt_image(self):
  f=io.BytesIO()
  with ZipFile(f,'w') as z:
   for name,payload in self.files.items():
    z.writestr(verify.ID+'/'+name,payload[:-25] if name.endswith('.webp') else payload)
  with self.assertRaises(ValueError):verify.unpack(f)
 def test_timing(self):
  from studio import pacing
  ticks=verify.timeline(self.files[verify.FILES[1]])
  self.assertEqual(ticks,[ms for _,ms,_ in pacing.programme()])
  self.assertEqual(sum(ticks),sum(t for _,t in pacing.working()))
  self.assertEqual(len(ticks),547)
  self.assertEqual(sum(ticks),20160)
 def test_exclusive_scenes(self):
  from studio import pacing
  casts=pacing.working()
  order=list(dict.fromkeys(n.split('-')[0] for n,t in casts))
  self.assertEqual(order,['grimoire','edict','tempest','relic','eclipse','bolt','aegis'])
  self.assertTrue(all(70<=t<=150 for _,t in casts))
  layout=pacing.layout()
  self.assertEqual(layout[0,6],'breath-00')
  allowed={0:{'breath'},3:{'greet'},4:{'giftstorm','giftbook','giftsun','giftcrown'},
           5:{'shade'},6:{'legion'},7:set(order),8:{'throne'}}
  for row,keys in allowed.items():
   samples={layout[row,c] for c in range(4)}
   self.assertEqual(len(samples),1)
   samples.update(n for n,_,r in list(pacing.programme())[1:] if r==row)
   self.assertEqual({n.split('-')[0] for n in samples},keys)
 def test_scene_clock(self):
  from studio import pacing
  web=self.files[verify.FILES[1]]
  frames=list(pacing.programme())
  self.assertEqual([verify.triple(b,3)*2 for tag,b in verify.blocks(web,12) if tag==b'ANMF'],
                   [208*r for _,_,r in frames])
  poses=[]
  for i,(name,t,row) in enumerate(frames):
   if not i or row==7:poses.append((name,t))
   else:poses[-1]=(poses[-1][0],poses[-1][1]+t)
  self.assertEqual(poses,pacing.working())
 def test_cast_links(self):
  from studio.desk.spells import Performance, SPELLS, TRACKS, FRAMES, working
  self.assertEqual(list(TRACKS),[*SPELLS,*(k+'2' for k in SPELLS)])
  self.assertEqual(len(list(working())),14*40)
  self.assertTrue(all(48<=t<=110 for _,t in working()))
  durations=dict(working())
  for key in TRACKS:
   ticks=[durations[f'{key}-{i:02}'] for i in range(FRAMES)]
   self.assertEqual(sum(ticks),TRACKS[key][0],key)
   self.assertGreater(max(ticks)-min(ticks),12,key)
   # The next clip supplies the endpoint, with the same tangent.
   end=Performance(key,1)
   eps=1.e-6
   for next_key in TRACKS:
    start=Performance(next_key,0)
    if end.start==start.start:continue
    for part in range(3):
     before=Performance(key,1-eps).sample(part)
     after=Performance(next_key,eps).sample(part)
     last=end.sample(part)
     first=start.sample(part)
     for a,b,c,d in zip(before,last,first,after):
      self.assertAlmostEqual(b,c,places=8)
      self.assertAlmostEqual((b-a)/eps,(d-c)/eps,delta=.05)
  for key in SPELLS:
   for hand in (0,1):
    def path(track,i):return Performance(track,i/FRAMES).sample(hand)[:3]
    # Require distinct wrist trajectories through the heart of the spell.
    distances=[sum((x-y)**2 for x,y in zip(path(key,i),path(key+'2',i)))**.5
               for i in range(10,31)]
    self.assertGreater(sum(distances)/len(distances),.45,(key,hand))
 def test_working_costume(self):
  # A missing piece anywhere on the body lets the independently animated
  # native figure show through. Include the actual WebP idle updates.
  from studio.desk import spells
  from studio import pacing
  import struct
  try:
   from PIL import Image
   import numpy as np
  except ImportError:self.skipTest('Pillow and NumPy enable pose inspection')
  idle={}
  with Image.open(io.BytesIO(self.files[verify.FILES[1]])) as atlas:
   for index,(pose,_,row) in enumerate(pacing.programme()):
    if index and (row!=0 or pose in idle):continue
    atlas.seek(index)
    tile=atlas.crop((0,0,192,208)).getchannel('A')
    idle[pose if index else 'initial']=np.asarray(tile.resize((384,416),Image.Resampling.LANCZOS))
  self.assertTrue({'breath-%02d'%i for i in range(16)}.issubset(idle))
  footprint=np.maximum.reduce(list(idle.values()))>=16
  data=(self.file.parents[1]/'studio'/'desk'/'Spells.bin').read_bytes()
  self.assertEqual(struct.unpack_from('<8sII',data),(b'DOOMRIG4',14,40))
  offset=16
  detail={}
  visor={}
  # Half-widths of the underlying silhouette in successive horizontal bands.
  # Includes the raised chin and both extreme native gaze directions.
  hood=((27,30,13),(30,35,24),(35,40,30),(40,45,37),(45,50,40),(50,55,43),
        (55,60,45),(60,70,46),(70,75,48),(75,80,51),(80,85,54),(85,106,56),
        (106,116,53),(116,124,50),(124,131,44))
  for name,expected in spells.working():
   duration,n=struct.unpack_from('<II',data,offset)
   offset+=8
   self.assertEqual(duration,expected)
   with Image.open(io.BytesIO(data[offset:offset+n])) as image:
    self.assertEqual(image.size,(384,416))
    rgba=np.asarray(image.convert('RGBA'))
   offset+=n
   alpha=rgba[:,:,3]
   for top,bottom,width in hood:
    self.assertEqual(alpha[top:bottom,192-width:192+width].min(),255,(name,top))
   visor.setdefault(name.split('-')[0],[]).append(rgba[53:99,171:213,:3].mean(axis=-1))
   self.assertEqual(alpha[footprint].min(),255,(name,'native silhouette'))
   # One cloth panel continues behind the boots, including the centre.
   self.assertEqual(alpha[245:380,86:310].min(),255,(name,'full hem'))
   for x,y,r,b in ((98,155,134,245),(238,145,300,222)):
    self.assertEqual(alpha[y:b,x:r].min(),255,name)
   # Compare brushed metal on each side separately, excluding the bright
   # cores of the spells, their coloured auras and the dark backing cloth.
   for x in (90,238):
    rgb=rgba[139:230,x:x+59,:3]
    lum=rgb.mean(axis=-1)
    steel=(lum>52)&(lum<201)&(np.ptp(rgb,axis=-1)<32)
    detail.setdefault((name.split('-')[0],x),[]).append(steel)
  self.assertEqual(offset,len(data))
  self.assertEqual(len(visor),14)
  for key,poses in visor.items():
   self.assertGreater(np.std(poses,axis=0).mean(),10,key)
  self.assertEqual(len(detail),28)
  for key, poses in detail.items():
   self.assertGreater(np.std(poses,axis=0).sum(),400,key)
 def test_eight_way_flight(self):
  from studio import pacing
  try:from PIL import Image
  except ImportError:self.skipTest('Pillow enables full pixel inspection')
  self.assertEqual(pacing.DIR,(11,13,1,15,12,16,2,14))
  art=set()
  with Image.open(io.BytesIO(self.files[verify.FILES[1]])) as atlas:
   for row in pacing.DIR:
    for col in range(4):
     frame=atlas.crop((192*col,208*row,192*(col+1),208*(row+1)))
     x,y,r,b=frame.getchannel('A').getbbox()
     self.assertGreaterEqual(min(x,y,192-r,208-b),2)
     self.assertGreater(b-y,150)
     art.add(frame.tobytes())
  self.assertEqual(len(art),32)
 def test_bounds(self):
  web=bytearray(self.files[verify.FILES[1]])
  base=web.index(b'ANMF')
  nxt=base+8+int.from_bytes(web[base+4:base+8],'little')
  self.assertEqual(web[nxt:nxt+4],b'ANMF')
  web[nxt+11]=1
  with self.assertRaises(ValueError):verify.timeline(bytes(web))
 def test_atlas(self):
  try:import PIL
  except ImportError:self.skipTest('Pillow enables full pixel inspection')
  verify.atlas_check(self.files)
if __name__=='__main__':unittest.main()
