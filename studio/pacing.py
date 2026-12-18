"""Timing shared by the native idle band and the interactive studio, in ms."""
from math import exp
COUNTS=dict(breath=16,greet=13,relic=36,edict=46,bolt=44,legion=56,aegis=46,shade=44,ascend=58,throne=25,land=24)
DIR=(11,13,1,15,12,16,2,14)
SPELLS=('edict','legion','relic','bolt','shade','aegis','ascend')
def cell(key,i):return f'{key}-{i:02}'
def duration(key,i):
 n=COUNTS[key]
 if key=='breath':return 265
 if key=='greet':return 64 if i<12 else 380
 if key=='throne':return 93 if i<24 else 1820
 u=(i+.5)/n
 # Longer lead, concise stroke and an extended crest with drifting embers.
 crest=exp(-((u-.53)/.137)**2)
 ease=exp(-((u-.02)/.177)**2)+exp(-((u-.98)/.177)**2)
 return round((68+18*ease+38*crest)*(1.09 if key in ('ascend','legion') else 1.0))
def motion(key):
 if key=='move':return [(f'move{d:02}-{i:02}',142) for d in (1,15,12,16,2,14,11,13) for i in range(4)]
 if key=='gaze':return [(f'move{9+i//8:02}-{i%8:02}',187) for i in range(16)]
 return [(cell(key,i),duration(key,i)) for i in range(COUNTS[key])]
def gallery():
 assets={k:motion(k) for k in [*COUNTS,'move','gaze']}
 assets['greet']+=assets['greet'][-2:0:-1]
 # Connect a single ascent to a seated performance. Cut back on the same rest pose.
 bridge=assets.pop('land')[1:]
 seat=assets['throne']
 lift=assets['ascend']
 assets['throne']=lift[:30]+bridge+seat+seat[-2::-1]+bridge[::-1]+lift[29:]
 return assets
def resting():
 # The host can reselect any active idle cell mid-shot. Four copies of the SAME
 # time sample let it do so independently from this image's animation clock.
 # Each quiet interlude covers a full slow breath, ending at the shared rest pose.
 out=[]
 for key,seconds in zip(SPELLS,(16,14,20,15,17,19,26)):
  for i,weight in zip((0,2,4,2,0,14,12,14),(14,10,12,9,14,10,12,9)):
   out.append((cell('breath',i),round(seconds*1000*weight/90)))
  # Enter and settle on the same stance. Give active hand movements the full
  # sample rate and let the spell linger at its crest.
  out+=motion(key)
 return out
def layout():
 rows={0:['breath-00']*4,3:('bolt',21),4:['greet-12']*4,5:('shade',23),6:('legion',27),7:('relic',18),8:('throne',23)}
 entries={(0,6):'breath-00'}
 for r in range(17):
  if r in rows:
   names=rows[r]
   if isinstance(names,tuple):
    k,m=names
    names=[cell(k,m+j) for j in (-1,0,1,0)]
  else:names=[f'move{r:02}-{i:02}' for i in range(8 if r in (9,10) else 4)]
  entries.update({(r,c):nm for c,nm in enumerate(names)})
 return entries
