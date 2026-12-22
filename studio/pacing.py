"""Timing shared by the native idle band and the interactive studio, in ms."""
from math import exp
COUNTS=dict(grimoire=48,tempest=48,eclipse=48,breath=16,greet=13,relic=36,edict=46,bolt=44,legion=56,aegis=46,shade=44,ascend=58,throne=25,land=24)
DIR=(11,13,1,15,12,16,2,14)
def cell(key,i):return f'{key}-{i:02}'
def duration(key,i):
 n=COUNTS[key]
 if key=='tempest':
  # Decelerate for the charge; resolve the swept blade in one uninterrupted pass.
  return round(83+31*exp(-((i-21)/4.3)**2)-19*exp(-((i-29)/4.1)**2))
 if key in ('grimoire','eclipse'):
  return round(82+17*exp(-((i-24)/8)**2))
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
# The host selects a row, and the image clock supplies its current pose.
# No scene borrows idle frames to extend its duration.
CASTS = dict(grimoire=(13,40), edict=(9,36), tempest=(9,41), relic=(9,27),
             eclipse=(8,41), bolt=(9,36), aegis=(8,38))
SPELLS = tuple(CASTS)
def working():
 return [(cell(k,i),round(duration(k,i)*1.16))
         for k,(a,b) in CASTS.items() for i in range(a,b+1)]

def cycle(k,indices):
 s=[cell(k,i) for i in indices]
 return s+s[-2:0:-1]
# Each secondary scene has a dedicated silhouette and colour. No entry
# or exit pose is needed because the client may switch at any instant.
SCENES={
 0:[cell('breath',i) for i in range(16)],
 3:cycle('greet',[5,7,9,11,12]),
 4:[cell('gift'+symbol,i) for symbol in ('book','storm','sun','crown')
    for i in (1,2,3,3,3,3,3,3,2,1)],
 5:cycle('shade',range(16,32)),
 6:cycle('legion',range(21,36)),
 8:cycle('throne',range(0,25,2)),
}
def programme():
 tracks=working()
 # Use short time slices within a cast for independent secondary updates.
 # Each complete work pose retains its original duration.
 indexes={r:0 for r in SCENES}
 # Finish whole cycles at the seam, including the last-to-first step.
 counts={0:48,3:32,4:40,5:90,6:84,8:72}
 order=[r for _,r in sorted(((i+0.5)/count,r) for r,count in counts.items() for i in range(count))]
 cursor=0
 for i,(name,ms) in enumerate(tracks):
  if i==0:
   yield name,ms,0
   continue
  events=[]
  for j in range(2 if ms>=86 else 1):
   if cursor==len(order):break
   row=order[cursor]
   cursor+=1
   frames=SCENES[row]
   prev=frames[indexes[row]]
   indexes[row]=(indexes[row]+1)%len(frames)
   if frames[indexes[row]]!=prev:events.append((frames[indexes[row]],row))
  yield name,ms-24*len(events),7
  for n,r in events:yield n,24,r
 assert cursor==len(order)
def layout():
 rows={r:[seq[0]]*4 for r,seq in SCENES.items()}
 rows[7]=[working()[0][0]]*4
 entries={(0,6):'breath-00'}
 for r in range(17):
  if r in rows:names=rows[r]
  else:names=[f'move{r:02}-{i:02}' for i in range(8 if r in (9,10) else 4)]
  entries.update({(r,c):nm for c,nm in enumerate(names)})
 return entries
