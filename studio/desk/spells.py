"""Compile a transparent magic pass from lit/ with no duplicate mascot or face."""
from pathlib import Path
from PIL import Image, ImageFilter
import json,numpy as np,struct,io
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pacing import working
def make(source,output,proof=None):
 out=bytearray()
 seq=working()
 board=Image.new('RGB',(7*192,2*208),'#101b1c')
 base=Image.open(source/'breath-00.png').convert('RGBA').resize((384,416))
 chosen=['grimoire-24','edict-23','tempest-26','relic-17','eclipse-23','bolt-21','aegis-23']
 for name,ms in seq:
  art=Image.open(source/(name+'.png')).convert('RGBA').resize((384,416),Image.Resampling.LANCZOS)
  a=np.asarray(art,dtype=float)
  r,g,b=a[:,:,:3].transpose(2,0,1)
  y,x=np.ogrid[:416,:384]
  luminous=np.clip((np.maximum.reduce([g,b,r])-80)/92,0,1)
  chroma=np.clip((np.maximum.reduce([g,b,r])-np.minimum.reduce([g,b,r])-14)/39,0,1)
  core=np.clip((np.minimum.reduce([g,b,r])-154)/65,0,1)
  strength=np.maximum(luminous*chroma,core)
  metal=np.clip((np.maximum(g,b)-r-5)/22,0,1)
  if name.startswith(("eclipse","relic","grimoire")): metal=np.maximum(metal,np.clip((r-156)/58,0,1))
  strength*=np.maximum(metal,core)
  strength*=np.where((y>260)&(abs(x-192)<51)&(np.maximum(g,b)<154),0,1)
  occ=(x-192)**2/49**2+(y-71)**2/53**2
  strength*=np.clip((occ-.9)*2,0,1)
  strength*=np.clip((365-y)/32,0,1)
  if name.startswith('grimoire'):
   strength=np.maximum(strength, np.clip((y-119)/12,0,1)*np.clip((228-y)/20,0,1)*np.clip((64-abs(x-192))/14,0,1))
  if name.startswith('eclipse'):
   strength=np.maximum(strength, np.clip((x-247)/18,0,1)*np.clip((359-x)/20,0,1)*np.clip((226-y)/22,0,1))
  # Keep the original hood and lower mantle. The animated upper body
  # replaces the resting gauntlets on a soft, cape-coloured backing.
  arm=np.clip((y-89)/23,0,1)*np.clip((268-y)/24,0,1)
  arm=arm*np.clip((occ-.56)*2,0,1)
  strength=np.maximum(strength,arm)
  a[:,:,3]*=strength
  a[:,:,:3]=np.minimum(255,a[:,:,:3]*1.10)
  fx=Image.fromarray(a.astype('uint8'))
  behind=Image.new("RGBA",base.size,(6,17,15,0))
  matte=np.array(base.getchannel('A').filter(ImageFilter.GaussianBlur(2.2)),dtype=float)
  matte=np.clip((matte-23)*1.8,0,255)*arm
  behind.putalpha(Image.fromarray(matte.astype('uint8')))
  fx=Image.alpha_composite(behind,fx)
  if name in chosen:
   x0=chosen.index(name)*192
   for j,im in enumerate([fx,Image.alpha_composite(base,fx)]):
    im=im.resize((192,208),Image.Resampling.LANCZOS)
    board.paste(im,(x0,j*208),im)
  b=io.BytesIO();fx.save(b,'WEBP',quality=90,method=4,alpha_quality=100)
  out.extend(struct.pack('<II',ms,len(b.getvalue()))+b.getvalue())
 output.write_bytes(out)
 if proof:board.save(proof)
if __name__=='__main__':make(Path('lit'),Path('desk/Spells.bin'),None)
