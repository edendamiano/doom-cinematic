"""Package the offline studio with a rolling decoder and an unmodified native texture."""
from pacing import gallery
import json,base64,io
from pathlib import Path
from PIL import Image
def b64(b):return base64.b64encode(b).decode('ascii')
def page(source,atlas):
 source=Path(source)
 tracks=gallery()
 art={}
 for entries in tracks.values():
  for nm,ms in entries:
   if nm in art:continue
   with Image.open(source/(nm+'.png')) as im:
    b=io.BytesIO();im.save(b,'WEBP',quality=91,method=4,alpha_quality=100)
    art[nm]=b64(b.getvalue())
 text=Path('theater.html').read_text()
 def compact(t):return json.dumps(t,ensure_ascii=False,separators=(',',':'))
 for name,data in [('PLAYER_SCRIPT',Path('player.js').read_text()),('TRACKS_DATA',compact(tracks)),('HIGH_DATA',compact(art)),('ATLAS_DATA',b64(atlas))]:
  assert text.count(name)==1
  text=text.replace(name,data)
 print('Gallery:',len(art),'3D renders,',len(text),'bytes',flush=True)
 return text
def export(html,out,video,external=None):
 out=Path(out)
 if external:Path(external).write_text(html.replace('MOVIE_URL','release/Doom.mp4'))
 out.write_text(html.replace('MOVIE_URL','data:video/mp4;base64,'+b64(Path(video).read_bytes())))
