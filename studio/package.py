"""Build from the transparent 3× render set in beauty/. Run from the studio directory."""
import sys,os,zipfile,subprocess
from pathlib import Path
from PIL import Image
from atlas import native
from viewer import page,export
from pacing import gallery, working
from radiance import finish
src=Path('lit')
out=Path(os.getenv('DOOM_OUTPUT','release'))
scenes={'grimoire-24':'Grimoire','tempest-23':'Tempest','eclipse-24':'Eclipse','breath-00':'Doom','greet-12':'Look','relic-18':'Diadem','bolt-18':'Lightning','bolt-25':'Absorption','legion-28':'Sentinels','aegis-23':'Aegis','shade-22':'Wraith','ascend-29':'Ascension','throne-24':'Throne','move01-01':'Flight','move10-02':'Gaze'}
sources='radiance.py compass.py tempest.py eclipse.py grimoire.py sculpt.py detail.py atelier.py full.py produce.py package.py theater.html player.js offerings.py play.css play.js spellfx.js desk/icon.py desk/Doom.icns desk/status.sh desk/Info.plist desk/main.swift desk/SceneDriver.swift desk/spells.py desk/WorkspacePresence.swift desk/FollowService.swift desk/SessionGate.swift desk/ClientFollower.swift desk/studio.doomcinematic.follow.plist desk/ClickSequence.swift desk/MagicRipple.swift desk/RuneArt.swift desk/PetTarget.swift desk/PetGestures.swift desk/README.md desk/build.sh viewer.py pacing.py atlas.py gesture.py landing.py sorcery.py ascendant.py relic.py relicfx.py shades.py cinema.py second_act.py courtroom.py storm.cpp expose.py score.py master.py requirements.txt STUDIO.md verify.py NOTICE.md LICENSE audit_scenes.py sanitize-scenes.cjs'.split()
def mac_gif(rig):
 # One legal two-round path. The runtime picks a different path on each task.
 from desk.spells import working as performance
 import io,struct
 data=rig.read_bytes()
 if struct.unpack_from('<8sII',data)!=(b'DOOMRIG4',14,40):raise ValueError('Unexpected work animation')
 seq=[2,7,6,10,5,11,1,13,3,9,0,8,4,12]
 offset=16
 frames=[]
 for name,ms in performance():
  duration,n=struct.unpack_from('<II',data,offset)
  offset+=8
  if ms!=duration or offset+n>len(data):raise ValueError('Invalid pose '+name)
  frames.append((duration,data[offset:offset+n]))
  offset+=n
 if offset!=len(data):raise ValueError('Trailing pose data')
 bases=[]
 for i in range(16):
  with Image.open(src/f'breath-{i:02}.png') as im:
   bases.append(im.convert('RGBA').resize((384,416),Image.Resampling.LANCZOS))
 total=sum(ms for ms,_ in frames)
 elapsed=0
 images=[];times=[]
 # Sample a single palette for the full loop so the native armour stays stable.
 swatches=Image.new('RGB',(20*108,28*117))
 for segment in seq:
  for ms,pose in frames[segment*40:segment*40+40]:
   with Image.open(io.BytesIO(pose)) as im:
    frame=Image.alpha_composite(bases[int(elapsed*6*16/total)%16],im.convert('RGBA'))
   tile=Image.new('RGB',frame.size,(12,20,23))
   tile.paste(frame,(0,0),frame)
   tile=tile.resize((288,312),Image.Resampling.LANCZOS)
   i=len(images)
   swatches.paste(tile.resize((108,117),Image.Resampling.NEAREST),(i%20*108,i//20*117))
   images.append(tile)
   times.append(10*(round((elapsed+ms)/10)-round(elapsed/10)))
   elapsed+=ms
 palette=swatches.quantize(colors=256,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
 images=[im.quantize(palette=palette,dither=Image.Dither.NONE) for im in images]
 images[0].save(out/'Doom.gif',save_all=True,append_images=images[1:],palette=palette.getpalette(),
                optimize=False,loop=0,duration=times,disposal=1)

def movie_gif():
 rig=Path('desk/Spells.bin')
 if rig.is_file():return mac_gif(rig)
 sequence=working()
 ims=[];times=[]
 for n,d in sequence:
  with Image.open(src/(n+'.png')) as im:
   small=im.resize((288,312),Image.Resampling.LANCZOS)
   frame=Image.new('RGB',small.size,'#101c1b')
   frame.paste(small,(0,0),small)
   ims.append(frame.quantize(colors=240,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE))
   times.append(round(d/10)*10)
 ims[0].save(out/'Doom.gif',save_all=True,append_images=ims[1:],duration=times,disposal=1,loop=0,optimize=False)
def studio():
 subprocess.run(['node','sanitize-scenes.cjs','beauty','portable'],check=True)
 with zipfile.ZipFile(out/'Doom-Studio.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for file in sources:z.write(file)
  for stem,title in scenes.items():z.write(Path('portable')/(stem+'.blend'),title+'.blend')
 with zipfile.ZipFile(out/'Doom-Studio.zip') as z:
  assert z.testzip() is None and len(z.namelist())==len(sources)+len(scenes)
def run():
 out.mkdir(exist_ok=True,parents=True)
 if '--scenes' in sys.argv:studio();return
 finish('beauty',src)
 expected={n for v in gallery().values() for n,_ in v}
 for n in sorted(expected):
  with Image.open(src/(n+'.png')) as im:
   assert im.size==(576,624) and im.mode=='RGBA',n
   im.verify()
 data=native(out,quality=76)
 if '--pet-only' in sys.argv:return
 clip=Path(os.getenv('DOOM_WEB_MOVIE',out/'Doom.mp4'))
 export(page(src,data['spritesheet.webp']),out/'Doom.html',clip,os.getenv('DOOM_INDEX'))
 movie_gif();studio()
if __name__=='__main__':run()
