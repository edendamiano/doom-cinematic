"""Make a QuickTime-compatible local edition with H.264 and 48 kHz AAC."""
import os, sys, subprocess, wave, hashlib
from pathlib import Path
from PIL import Image
import imageio_ffmpeg
def make():
 frames=Path('grade')
 sources=[frames/f'{i:04}.png' for i in range(480)]
 missing=[p.stem for p in sources if not p.is_file()]
 if missing:raise RuntimeError('Render remaining frames first. Missing '+str(len(missing))+' starting with '+missing[0])
 for i,p in enumerate(sources):
  with Image.open(p) as im:
   assert im.size==(1440,612) and im.mode=='RGB',p
   im.verify()
 with wave.open('score.wav') as a:assert (a.getframerate(),a.getnchannels(),a.getnframes())==(48000,2,960000)
 ff=imageio_ffmpeg.get_ffmpeg_exe()
 folder=Path(os.getenv('DOOM_OUTPUT','release'));folder.mkdir(exist_ok=True)
 web='--web' in sys.argv
 movie=Path('web-film.mp4') if web else folder/'Doom.mp4'
 tmp=folder/'Crownfall.in-progress.mp4'
 subprocess.run([ff,'-v','error','-y','-framerate','24','-start_number','0','-i','grade/%04d.png','-i','score.wav',
  '-map','0:v:0','-map','1:a:0','-map_metadata','-1','-metadata','title=Crownfall · 碎冠',
  '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
  '-c:v','libx264','-crf','19' if web else '15','-preset','slow' if web else 'medium','-threads','7','-g','48','-force_key_frames','0,2.333333,4,6.666667,9,12,14,16.666667',
  '-c:a','aac','-b:a','224k','-ar','48000','-movflags','+faststart','-t','20',str(tmp)],check=True)
 assert imageio_ffmpeg.count_frames_and_secs(str(tmp))==(480,20.0)
 subprocess.run([ff,'-v','error','-xerror','-i',str(tmp),'-map','0:v','-map','0:a','-f','null','-'],check=True)
 os.replace(tmp,movie)
 print('24 fps / 480 frames / 20.0 seconds / stereo',movie.stat().st_size,hashlib.sha256(movie.read_bytes()).hexdigest())
if __name__=='__main__':make()
