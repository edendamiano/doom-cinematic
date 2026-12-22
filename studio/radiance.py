"""Transparent optical pass for the stage. Composite the Cycles plates before scaling.
Blur only emitted light. Work in premultiplied colour so the glow also works over
light desktops. At each frame leave the transparent gutter around the native cell.
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from functools import lru_cache

@lru_cache(maxsize=1)
def gutter(h,w):
    y,x = np.ogrid[:h,:w]
    edge = np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y))
    return np.clip((edge-12)/23,0,1).astype('f')[...,None]

def expose(frame):
    rgba=np.asarray(frame,dtype='f')/255
    rgb,a=rgba[:,:,:3],rgba[:,:,3:4]
    peak=rgb.max(2,keepdims=True)
    sat=peak-rgb.min(2,keepdims=True)
    intensity=np.clip((peak-.66)*3.1,0,1)**2*a
    # Keep the white hood and brushed steel darker than the energized runes.
    bright=rgb**3.0*intensity*np.clip(.08+2.25*sat,0,1)
    light=Image.fromarray(np.rint(bright*255).astype('uint8'))
    def scatter(r):
        return np.asarray(light.filter(ImageFilter.GaussianBlur(r)),dtype='f')/255
    halo=.68*scatter(3)+1.74*scatter(11)+1.52*scatter(29)
    halo*=gutter(*a.shape[:2])
    haze=1-np.exp(-halo)
    opacity=haze.max(2,keepdims=True)
    # No hard black matte. Preserve occlusion in the unlit areas of the robe.
    composite=1-(1-rgb*a)*(1-haze)
    alpha=a+(1-a)*opacity
    rgba[:,:,:3]=composite/np.maximum(alpha,1e-6)
    rgba[:,:,3:4]=alpha
    return Image.fromarray(np.rint(rgba.clip(0,1)*255).astype('uint8'))

def finish(source,output):
    source,output=Path(source),Path(output)
    output.mkdir(exist_ok=True)
    for p in sorted(source.glob('*.png')):
        target=output/p.name
        if target.exists() and target.stat().st_mtime>=max(p.stat().st_mtime,Path(__file__).stat().st_mtime):
            continue
        with Image.open(p) as plate:
            expose(plate).save(target,compress_level=1)

if __name__=='__main__':
    finish('beauty','lit')
