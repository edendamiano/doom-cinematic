"""Check a native Doom package before an optional local install."""
from pathlib import Path
import argparse,hashlib,io,json,os,struct,tempfile,zipfile
ID='doom-cinematic'
FILES=['pet.json','spritesheet.webp']
def require(test,reason):
 if not test:raise ValueError(reason)
def blocks(raw,start):
 while start<len(raw):
  require(start+8<=len(raw),'Incomplete block')
  tag=raw[start:start+4]
  n=int.from_bytes(raw[start+4:start+8],'little')
  at=start+8;start=at+n+n%2
  require(start<=len(raw),'Truncated block')
  yield tag,raw[at:at+n]
def triple(b,i):return int.from_bytes(b[i:i+3],'little')
def timeline(buf):
 require(buf[:4]==b'RIFF' and buf[8:12]==b'WEBP','Not WebP')
 require(int.from_bytes(buf[4:8],'little')==len(buf)-8,'Incorrect length')
 it=blocks(buf,12)
 tag,payload=next(it,(None,b''))
 require(tag==b'VP8X' and len(payload)==10 and payload[:4]==bytes([18,0,0,0]),'Expected transparent animation')
 require((triple(payload,4)+1,triple(payload,7)+1)==(1536,3536),'Canvas mismatch')
 require(next(it,None)==(b'ANIM',bytes(6)),'Expected a looping animation')
 times=[]
 for tag,b in it:
  require(tag==b'ANMF' and len(b)>24 and b[:6]==bytes(6) and b[15]==2,'Unexpected blend, offset or disposal')
  rect=(triple(b,6)+1,triple(b,9)+1)
  require(rect==((768,208) if times else (1536,3536)),'Update outside idle strip')
  duration=triple(b,12)
  require(60<=duration<=6000,'Extreme interval')
  ids=[k for k,v in blocks(b,16)]
  require(ids in ([b'VP8L'],[b'ALPH',b'VP8 ']),'Missing color/alpha')
  times.append(duration)
 require(200<=len(times)<=640 and 120000<=sum(times)<=240000,'Missing idle programme')
 return times
def unpack(file):
 with zipfile.ZipFile(file) as z:
  require(sorted(z.namelist())==sorted(ID+'/'+n for n in FILES),'Unexpected archive layout')
  require(all(0<i.file_size<=25165824 for i in z.infolist()),'Invalid file size')
  data={n:z.read(ID+'/'+n) for n in FILES}
 desc=json.loads(data[FILES[0]])
 require(isinstance(desc,dict) and desc.get('id')==ID and desc.get('displayName')=='Doom · Cinematic' and desc.get('spriteVersionNumber')==3 and desc.get('spritesheetPath')==FILES[1],'Manifest mismatch')
 web=data[FILES[1]];times=timeline(web)
 print('OK',desc['displayName'],'v3 · 1536 × 3536 RGBA',len(times),'updates',sum(times),'ms')
 print('WebP SHA-256',hashlib.sha256(web).hexdigest())
 return data
def atlas_check(data):
 from PIL import Image,ImageChops
 def alpha(im):
  a=im.getchannel('A');b=a.getbbox()
  if b:require(min(*b[:2],192-b[2],208-b[3])>=2,'Clipped cell '+str(b))
  return b
 with Image.open(io.BytesIO(data[FILES[1]])) as img:
  def tile(row,col):return img.crop((192*col,208*row,192*(col+1),208*(row+1)))
  count=0;gaze=set()
  for row in range(17):
   poses=set()
   for col in range(8):
    a=tile(row,col);used=col<4 or row in (9,10) or (row,col)==(0,6)
    require(bool(alpha(a))==used,'Wrong occupancy '+str((row,col)))
    if not used:continue
    count+=1
    poses.add(a.convert('RGBa').tobytes())
    if row in (9,10):gaze.add(a.crop((50,0,142,56)).tobytes())
    if (row,col)==(0,0):idle=a.convert('RGBa').tobytes()
    if (row,col)==(0,6):require(idle==a.convert('RGBa').tobytes(),'Neutral mismatch')
   need=8 if row in (9,10) else 1 if row in (0,4) else 3 if row in (3,5,6,7,8) else 4
   require(len(poses)==need,'Unexpected pose count at row '+str(row))
  require(count==77 and len(gaze)==16,'Gesture count')
  hover=tile(4,0).convert('RGBa').tobytes()
  times=timeline(data[FILES[1]])
  require(len(times)==img.n_frames,'Decode count')
  for i,ms in enumerate(times):
   img.seek(i);img.load()
   require(img.info['duration']==ms,'Timing divergence')
   a=tile(0,0)
   require(alpha(a) is not None,'Empty idle')
   for c in range(1,4):
    require(a.getchannel('A').tobytes()==tile(0,c).getchannel('A').tobytes(),'Desynchronized idle')
   require(tile(4,i%4).convert('RGBa').tobytes()==hover,'Hover restarted')
 print('Atlas OK · 77 occupied, 59 transparent, 16 gaze directions, 8 movement cycles. Hover stable.')

def install(data,home):
 root=Path(home).expanduser().absolute()/'pets'
 folder=root/ID
 root.mkdir(parents=True,exist_ok=True)
 require(not folder.is_symlink(),'Refusing symlink')
 if folder.exists():
  require(folder.is_dir(),'Not a directory')
  if all((folder/n).is_file() and (folder/n).read_bytes()==b for n,b in data.items()):
   print('Already installed',folder)
   return
  raise FileExistsError('Different version present. Back it up before installing: '+str(folder))
 with tempfile.TemporaryDirectory(dir=root,prefix='.stage-doom-') as d:
  p=Path(d)/ID;p.mkdir()
  for n,b in data.items():(p/n).write_bytes(b)
  require(all((p/n).read_bytes()==b for n,b in data.items()),'Copy mismatch')
  p.rename(folder)
 print('Installed',folder)
if __name__=='__main__':
 cli=argparse.ArgumentParser(description=__doc__)
 cli.add_argument('package',type=Path,nargs='?',default=Path('release/Doom.zip'))
 cli.add_argument('--atlas',action='store_true',help='Check all 136 cells using Pillow')
 cli.add_argument('--install',action='store_true',help='Install the verified archive if the destination is free')
 cli.add_argument('--home',type=Path,default=Path(os.getenv('CODEX_HOME') or Path.home()/'.codex'))
 args=cli.parse_args()
 result=unpack(args.package)
 if args.atlas:atlas_check(result)
 if args.install:install(result,args.home)
