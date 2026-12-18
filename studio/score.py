"""Crownfall. A through-composed twenty-second cue in D, with synthetic foley.
No samples or network resources are used. All synchronization points are film frames.
"""
import wave
import numpy as np
from math import pi
rate=48000
length=rate*20
out=np.zeros((length,2),dtype=np.float64)
rng=np.random.default_rng(52026)
tau=2*pi
def times(seconds):
 return np.arange(round(seconds*rate))/rate
def smooth(x):
 y=np.clip(x,0,1)
 return y*y*(3-2*y)
def shape(t,a,r):
 return smooth(t/max(a,.0001))*smooth((t[-1]-t)/max(r,.0001))
def freq(midi):
 return 440*2**((midi-69)/12)
def put(frame,a,pan=0,level=1):
 i=round(frame*rate/24);lo=max(0,-i);hi=min(len(a),length-i)
 if hi<=lo:return
 theta=(np.asarray(pan)*.953+1)*pi/4
 out[i+lo:i+hi]+=np.stack([a*np.cos(theta),a*np.sin(theta)],axis=1)[lo:hi]*level
def texture(t,low,high,colour=0):
 # Band limited turbulence, independent for each source.
 n=len(t);z=np.fft.rfft(rng.standard_normal(n));hz=np.fft.rfftfreq(n,1/rate)
 z*=np.maximum(hz,low)**(-colour)*np.exp(-np.square(hz/high)*.62)*smooth((hz-low*.32)/low)
 x=np.fft.irfft(z,n)
 return x/(x.std()+1e-9)
def swell(frame,end,key,amp,pan,attack=.32,release=.46,choir=False):
 t=times((end-frame)/24)
 env=shape(t,attack,release)
 for q in [-1,0,1]:
  c=rng.uniform(-.006,.006)+q*.0048
  drift=.78*np.sin(tau*rng.uniform(.31,.79)*t+4.51*q)
  vibr=.037*np.sin(tau*(4.46+.27*q)*t)
  f=freq(key)*(1+c)
  phase=tau*f*t+vibr+.184*drift+rng.random()*tau
  sig=np.zeros_like(t)
  for h in range(1,14 if choir else 8):
   hz=f*h
   if choir:
    v=.53/h+np.exp(-((hz-694)/193)**2)*.487+np.exp(-((hz-1141)/226)**2)*.223+.118*np.exp(-((hz-2550)/361)**2)
   else:v=h**(-1.28)*(.935+.376*np.exp(-((hz-394)/174)**2))
   sig+=v*np.sin(phase*h+.14*h+.024*t*h*h)
  sig*=.816+.159*drift+.049*np.sin(tau*(2.77+.21*q)*t)
  put(frame,sig*env,.71*pan+.268*q,amp*.402)
def impact(f,base,gain=1,pan=0):
 t=times(1.789)
 phi=tau*(t*base+2.681*(1-np.exp(-31*t))+1.535*(1-np.exp(-6.76*t)))
 a=(np.sin(phi)+.462*np.sin(2*phi+.28)+.184*np.sin(3*phi+.798))*np.exp(-t*2.938)
 a+=.58*texture(t,38,133,.46)*np.exp(-4.95*t)+.203*texture(t,136,1689,.74)*np.exp(-24*t)
 put(f,a*shape(t,.003,.271),pan,gain*.62)
def chime(f,note,level,pan=0,duration=3,reverse=False):
 t=times(duration);pitch=freq(note)
 a=np.zeros_like(t)
 for j,(h,w) in enumerate([(1,.92),(1.006,.33),(2.01,.517),(2.678,.177),(3.92,.167),(5.184,.133),(7.132,.045),(9.8,.033)]):
  a+=w*np.sin(tau*h*pitch*t+.62*j)*np.exp(-t*(2.524+.479*h)/duration)
 a*=shape(t,.006,.346)
 put(f-len(t)*24/rate if reverse else f,a[::-1] if reverse else a,pan,level)
def cloud(f,d,lo,hi,amp,pan=0,att=.21,tail=.54,tilt=.53):
 t=times(d);a=texture(t,lo,hi,tilt)*shape(t,att,tail)
 put(f,a,pan,amp)
def sweep(start,end,low,high,level,p=0,width=.58,wind=True):
 t=times((end-start)/24);u=t/t[-1];a=low*t+(high-low)*t*u*u/3
 tone=np.sin(tau*a+.15*np.sin(31*t))+.33*np.sin(tau*1.996*a+.487*np.sin(11*t))
 if wind:
  # The chord is heard through a moving resonant band of air.
  edge=max(low,high)
  breath=texture(t,max(31,min(low,high)),edge*2.5,.79)
  pressure=texture(t,39,213,.97)
  flutter=texture(t,15,68,.64)
  tone=tone*(.194+.196*flutter)+.829*breath+.425*pressure
  tone+=.311*texture(t,edge*.628,4.12*edge,.532)*(u**2)
 put(start,tone*shape(t,.67*t[-1],.192*t[-1]),p+width*(2*u-1),level)
def splinters(f,end,count,lo,hi,level):
 for j in range(count):
  d=rng.uniform(.047,.319);t=times(d);pitch=rng.uniform(lo,hi)
  sig=(np.sin(tau*pitch*t)+.46*np.sin(tau*pitch*1.427*t)+texture(t,.82*pitch,2*pitch,.422)*1.362)
  put(rng.uniform(f,end),sig*np.exp(-7*t/d)*shape(t,.001,.01),rng.uniform(-1,1),level*rng.uniform(.21,.91))
def crack(f,gain):
 t=times(.462)
 env=(np.exp(-38*t)+.387*np.exp(-9*t))*(.73+.27*np.cos(tau*32*t))
 put(f,(texture(t,41,12531,.385)+.476*texture(t,259,3194,.68))*env*shape(t,.0006,.071),.24,gain)
def orchestration(start,end,keys,gain,attack=.46,tail=.54,choir=False):
 positions=[0,-.4,.44,-.63,.25,.71,-.36,.62,-.75]
 for j,key in enumerate(keys):
  swell(start+.429*j,end,key,gain*(1.118-.048*j),positions[j],attack,tail,choir and j>2)
# Still air, interrupted by the three notes of the broken crown.
for p in (-.78,.78):
 cloud(0,14.43,48,731,.026,p,.87,1.709,.72)
 cloud(0,12.16,1410,9750,.0033,p,.89,2.69,.44)
orchestration(0,104,[26,33,38,45,53],.083,1.06,.914)
swell(16,91,60,.027,.59,1.66,1.317)
for f,k,g,p in [(11,74,.092,-.47),(29,69,.088,.327),(47,65,.104,.173)]:chime(f,k,g,p)
chime(56,50,.084,-.236,1.84,True)
impact(56,48.99,.496)
sweep(62,82,52,237,.117,.114,.44)
crack(80,.206);impact(81,37,.681)
orchestration(71,155,[22,29,41,50,57],.078,.895,.72)
sweep(91,113,71,734,.168,.114,.781)
# The lightning reaches the raised fingers, then folds into a bass fundamental.
crack(111,.748);crack(113,.371);crack(119,.196)
impact(112,36.708,1.009)
for j in (-1,1):
 cloud(112,2.3,34,174,.158,j*.511,.075,1.836,.821)
 cloud(111,1.754,132,3181,.062,j*.641,.081,1.246)
sweep(111,152,693,71,.078,.152,-.731)
splinters(111,147,51,938,5914,.087)
chime(131,57,.076,.42,1.228)
orchestration(128,216,[24,31,43,50,51],.082,1.16,.388)
for f in [148,160,174,184,191,198]:impact(f,49,.299 if f!=160 else .597,-.26)
splinters(160,208,44,135,976,.124)
sweep(154,186,87,591,.083,0,.755)
sweep(185,215,122,1060,.13,0,-.86)
chime(214,62,.121,-.378,1.922,True)
# Two pistons rise on opposite sides. Different speeds and resonances give them size.
orchestration(208,292,[26,33,38,45,50,53,60],.141,.328,.62)
swell(225,278,38,.153,.318,.599,.631,True)
impact(215,36.708,.971);crack(215,.473)
for j in (-1,1):
 f=232+j*4
 sweep(f-14,f+16,41,112,.169,.613*j,.122*j)
 cloud(f-9,1.68,191,1559,.064,j*.738,.52,.376,.83)
 for v in [0,3.5,5.3]:
  chime(f+v,31+4*j,.123,j*.63,.61)
  crack(f+v,.151 if v==0 else .037)
 impact(f,52,.556,j*.531)
 cloud(f,.707,93,357,.18,j*.45,.024,.65,.71)
 f=253+3*j
 impact(f,41.204,.856,.41*j)
 crack(f,.209);chime(f,57+5*j,.127,.54*j,1.961)
 sweep(f-4,f+13,1169,149,.084,j*.48,.316*j)
impact(275,36.708,.63)
# A pair of whispering veils takes the chord apart.
orchestration(272,348,[25,32,43,50,56,58],.087,.721,.38,True)
for j in [-1,1]:
 cloud(284+3*j,2.45,363,4888,.038,j*.81,1.381,.63,.791)
 sweep(286,323,187+j*43,595+j*52,.068,0,.851*j)
 chime(333,62+2*j,.103,-.714*j,1.649,True)
splinters(304,342,57,441,2864,.066)
impact(315,43.65,.484)
sweep(315,347,54,194,.243,.011,.039)
sweep(325,348,244,1377,.142,-.12,.6)
chime(348,74,.118,.53,.93,True)
# Five frames of near-silence, followed by the first major third.
out*= (1-.966*smooth((np.arange(length)*24/rate-344)/3.7))[:,None]
impact(352,36.708,1.134);crack(352,.437)
for p in (-.791,.791):cloud(352,4.697,148,13275,.061,p,.042,4.45,.272)
orchestration(351,479,[26,33,38,45,50,54,57,62,69],.131,.379,1.176,True)
orchestration(366,446,[42,50,57,61,66],.044,1.21,1.51,True)
for f,k,p in [(352,74,-.51),(366,78,.55),(379,81,.268),(401,62,-.31),(421,69,.311),(444,74,0)]:
 chime(f,k,.126 if k<78 else .073,p,3.3)
sweep(382,401,81,218,.08,0,-.58)
impact(399,54.99,.433);impact(444,36.708,.695)
splinters(354,391,20,2524,6714,.029)
# Diffuse the orchestra into a hall without smearing the direct transient.
dry=out.copy()
for j in range(2):
 t=times(2.6);ir=texture(t,91,5992,.432)*np.exp(-2.986*t)*smooth((t-.041)/.038)
 ir*=.198/np.linalg.norm(ir)
 for delay,level in [(.033,.112),(.069,.081),(.107,.065),(.151,.048),(.214,.041)]:
  ir[round(rate*(delay+.00621*j))]+=level
 n=1<<int(np.ceil(np.log2(len(ir)+length)))
 y=dry[:,1-j]*.65+dry[:,j]*.35
 out[:,j]+=np.fft.irfft(np.fft.rfft(y,n)*np.fft.rfft(ir,n),n)[:length]
out=np.tanh(out*1.098)*shape(times(20),.182,.811)[:,None]
out*=.643/np.max(np.abs(out))
print("Peak and RMS dB",20*np.log10(np.max(np.abs(out))),20*np.log10(np.sqrt(np.mean(out*out))))
with wave.open("score.wav","wb") as wav:
 wav.setparams((2,2,rate,0,"NONE","PCM"))
 wav.writeframes(np.rint(out*32767).astype('<i2').tobytes())

