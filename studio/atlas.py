"""A standard animated image with a static v3 sprite map and sparsely updated idle poses.
Each delta replaces one independent scene strip, with no alpha accumulation or frame disposal.
The host controls the selected slot, independently of the embedded clock."""
import io,struct,functools,json,zipfile
from pacing import programme,layout
from pathlib import Path
from PIL import Image
sz=192,208
SOURCE=Path('lit')
def frame(name):
 with Image.open(SOURCE/(name+'.png')) as im:
  return im.convert('RGBA').resize(sz,Image.Resampling.LANCZOS)
def strip(name):
 a=frame(name)
 band=Image.new('RGBA',(768,208))
 for c in range(4):band.paste(a,(c*192,0))
 return band
def le3(i):return i.to_bytes(3,'little')
def block(k,data):
 return k+struct.pack('<I',len(data))+data+bytes(len(data)%2)
def webchunk(im,q=90,method=4):
 b=io.BytesIO();im.save(b,format='WEBP',quality=q,method=method,lossless=q==100,exact=q==100,alpha_quality=100)
 data=b.getvalue();at=12;result=bytearray()
 while at<len(data):
  head=data[at:at+4];n=struct.unpack_from('<I',data,at+4)[0]
  if head in (b'VP8 ',b'VP8L',b'ALPH'):result+=data[at:at+8+n+n%2]
  at+=8+n+n%2
 return bytes(result)
def web_anim(dest,base,frames,quality=80):
 data=bytearray(block(b'VP8X',bytes((18,0,0,0))+le3(base.width-1)+le3(base.height-1))+block(b'ANIM',bytes(6)))
 @functools.cache
 def band(n):return webchunk(strip(n),100 if n.startswith("gift") else quality)
 for i,(nm,msec,row) in enumerate(frames):
  w,h,raw=(base.width,base.height,webchunk(base,100)) if not i else (768,208,band(nm))
  data+=block(b'ANMF',le3(0)+le3(104*row)+le3(w-1)+le3(h-1)+le3(msec)+bytes([2])+raw)
 Path(dest).write_bytes(block(b'RIFF',b'WEBP'+data))
def native(folder,quality=80):
 from verify import unpack,atlas_check
 folder=Path(folder);folder.mkdir(parents=True,exist_ok=True)
 dest=Path('doom-cinematic');dest.mkdir(exist_ok=True)
 data=dict(id=dest.name,displayName='Doom · Cinematic',description='绿袍静候，拖动时八向悬空飞行，工作七式连咏。双哨兵等回复，红影示警，白袍王座待审阅。',spriteVersionNumber=3,spritesheetPath='spritesheet.webp')
 (dest/'pet.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
 base=Image.new('RGBA',(1536,3536))
 for (r,c),nm in layout().items():base.paste(frame(nm),(192*c,208*r))
 timeline=list(programme())
 web_anim(dest/data['spritesheetPath'],base,timeline,quality)
 archive=folder/'Doom.zip'
 with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for name in ['pet.json',data['spritesheetPath']]:z.write(dest/name,arcname=dest.name+'/'+name)
 files=unpack(archive);atlas_check(files)
 print(len(timeline),'image frames,',sum(i for _,i,_ in timeline)/1000,'seconds')
 return files
if __name__=='__main__':
 from radiance import finish
 finish('beauty', SOURCE)
 native('release')
