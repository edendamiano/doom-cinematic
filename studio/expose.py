"""Finish the animated plates. Recompile storm.cpp locally, then run this file."""
from pathlib import Path
import numpy as np
import ctypes as ct
from PIL import Image
import sys,json,time,os
lib=ct.CDLL(str(Path('storm.dylib').resolve()))
render=lib.frame
render.restype=None;render.argtypes=[ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_int,ct.c_int,ct.c_void_p]
tags=['gem','heart','strike','ward','eye-1','eye1','cell-1','cell1','machine-1','machine1','sun','wraith-1','wraith1','hand-1','hand1']
def generate(i,base=Path('takes'),w=1440):
 h=round(w*.425)
 data=json.loads((base/f'{i:04}.json').read_text())
 pts=np.array([data.get(k,[0.,0.,0.]) for k in tags],dtype='float32',order='C')
 with Image.open(base/f'{i:04}.png') as src:
  plate=np.ascontiguousarray(src.convert('RGBA').resize((w,h),Image.Resampling.LANCZOS))
 output=np.zeros((h,w,3),dtype='uint8')
 render(plate.ctypes.data,output.ctypes.data,w,h,i,pts.ctypes.data)
 return Image.fromarray(output)
if __name__=='__main__':
 start=time.monotonic();folder=Path(sys.argv[1]);folder.mkdir(exist_ok=True)
 for item in sys.argv[2:]:
  r=item.split('-')
  for i in range(int(r[0]),int(r[-1])+1):
   dest=folder/f'{i:04}.png'
   if dest.exists():continue
   a=Path('takes')/f'{i:04}.png'
   if not a.is_file() and folder.name=='checks':
    opts=[Path('proofB'),Path('proof')]
    if not any((p/a.name).is_file() for p in opts):continue
    base=next(p for p in opts if (p/a.name).is_file())
   else:
    base=Path('takes')
    if not a.is_file():continue
   try:result=generate(i,base)
   except OSError:continue
   result.save(folder/f'temp{i:04}.png',compress_level=1)
   os.replace(folder/f'temp{i:04}.png',dest)
   if i%20==0:print(i,round(time.monotonic()-start,1),flush=True)
 print('elapsed',round(time.monotonic()-start,2))
