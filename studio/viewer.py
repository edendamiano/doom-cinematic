"""Package the offline studio with a rolling decoder and an unmodified native texture."""
from pacing import gallery
import json,base64,io
from pathlib import Path
from PIL import Image
def b64(b):return base64.b64encode(b).decode('ascii')
def template():
 text=Path('theater.html').read_text()
 scripts='\n'.join(Path(p).read_text() for p in ['player.js','spellfx.js','play.js'])
 return text.replace('PLAYER_SCRIPT',scripts).replace('PLAY_CSS',Path('play.css').read_text())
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
 text=template()
 def compact(t):return json.dumps(t,ensure_ascii=False,separators=(',',':'))
 for name,data in [('TRACKS_DATA',compact(tracks)),('HIGH_DATA',compact(art)),('ATLAS_DATA',b64(atlas))]:
  assert text.count(name)==1
  text=text.replace(name,data)
 print('Gallery:',len(art),'3D renders,',len(text),'bytes',flush=True)
 return text
def export(html,out,video,external=None):
 out=Path(out)
 if external:
  # Split embedded payloads so the static site uses the same frames as the offline file.
  root=Path(external).parent/'release'
  root.mkdir(parents=True,exist_ok=True)
  head,tail=html.split(',art=',1)
  frames,tail=tail.split(",atlas='",1)
  sheet,tail=tail.split("';",1)
  groups=list(json.loads(frames).items())
  split=len(groups)//2
  def encode(entries):return json.dumps(dict(entries),separators=(',',':'))
  (root/'poses-1.js').write_text('const art='+encode(groups[:split])+';\n')
  (root/'poses-2.js').write_text('Object.assign(art,'+encode(groups[split:])+');\n')
  (root/'atlas.js').write_text("const atlas='"+sheet+"';\n")
  scripts=''.join('<script src="release/'+name+'.js"></script>\n' for name in ('poses-1','poses-2','atlas'))
  externalPage=head.replace('<script>\nconst tracks=',scripts+'<script>\nconst tracks=')+';'+tail
  assert scripts in externalPage
  Path(external).write_text(externalPage.replace('MOVIE_URL','release/Doom.mp4'))
 out.write_text(html.replace('MOVIE_URL','data:video/mp4;base64,'+b64(Path(video).read_bytes())))
