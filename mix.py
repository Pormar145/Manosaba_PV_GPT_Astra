from aud import *
from scipy import signal
T=74.5
mix=np.zeros((round(R*T),2),np.float32)
rng=np.random.default_rng(115)
def db(v):return 10**(v/20)
def load(s):
 if type(s)==int:s='Scenario_%03d'%s
 p=next(Path('sound').glob('*'+s+'*.wav'))
 return sf.read(p,always_2d=True,dtype='float32')[0]
def add(t,s,level=-17,start=0,l=100,fade=.007,out=.05,echo=0,pan=0,low=0,speed=1,rev=False):
 a=(load(s) if isinstance(s,(str,int)) else s)[int(start*R):int((start+l)*R)].copy()
 if len(a.shape)==1:a=a[:,None]
 if speed!=1:a=signal.resample_poly(a,100,int(speed*100),axis=0)
 if low:a=signal.sosfilt(signal.butter(2,low,fs=R,output='sos'),a,axis=0).astype('f')
 if rev:a=a[::-1].copy()
 n=len(a)
 rms=np.sqrt((a[:n//2400*2400].reshape(n//2400,-1)**2).mean(1))
 a*=db(level)/max(.00001,np.percentile(rms,96),np.max(rms)*.7)
 a[:min(n,int(fade*R))]*=np.linspace(0,1,min(n,int(fade*R)))[:,None]
 a[n-min(n,int(out*R)):]*=np.linspace(1,0,min(n,int(out*R)))[:,None]
 a=a*np.float32([[1-pan,1+pan]])**.5
 for k in range(7 if echo else 1):
  i=round((t+k*.264)*R)
  if i>=len(mix):break
  mix[i:i+n]+=a[:len(mix)-i]*(1 if not k else echo*.61**(k-1))*np.array([1,1] if not k else ([1,.5] if k%2 else [.5,1]))
def tone(t,level=-18,hz=45,dec=.5):
 x=np.arange(0,dec*5,1/R)
 a=np.sin(2*np.pi*(x*hz-4*np.exp(-35*x)))*np.exp(-x/dec)
 add(t,a,level,fade=.002)
def air(t,dur=.52,level=-25,pan=.15):
 x=np.linspace(-1,1,int(dur*R));a=rng.standard_normal(len(x))
 a=signal.sosfilt(signal.butter(2,[130,2300],fs=R,btype='band',output='sos'),a)*np.exp(-6*x*x)
 add(t-dur/2,a,level,pan=pan,echo=.14)
def tick(t,p=0):
 x=np.arange(0,.14,1/R)
 a=(np.sin(x*15800)+np.sin(x*12500)+rng.normal(size=x.shape)*.45)*np.exp(-x*94)
 add(t,a,-30,pan=p,fade=.0003,echo=.18)
add(0,24,-34,fade=.45,out=1.7)
add(.12,'Bgm_024',-24,l=7,fade=.22,out=1.5,echo=.18)
add(.24,57,-34,l=6,out=2.8,pan=-.4)
add(.85,'Adv04_Ema023',-13.8,echo=.16)
air(4.68,1.3,-32)
add(6.35,56,-26,echo=.3)
add(6.87,120,-22,speed=.69,echo=.18)
tone(6.94,-16,41)
add(7.21,4,-21,speed=.85,echo=.24)
add(7.24,'Bgm_024',-24,start=7.2,l=11,fade=.7,out=.9,low=4200)
add(8.92,162,-22,echo=.18)
add(10.1,36,-26,echo=.2)
for j in range(13):tick(10.48+j*.215,-.65+j*.10)
tone(12.93,-21,63)
add(13.77,8,-31,l=2,out=.6)
air(14.69,.7,-26)
add(14.97,'Adv13_Ema010',-13.7,echo=.13)
add(17.29,33,-29,l=1.16,rev=True)
tone(18.35,-14,39,.9)
add(18.34,52,-23,speed=.72,echo=.32)
add(18.5,35,-24,l=5)
add(19.52,3,-25)
add(19.47,74,-39,l=2.9,fade=.07,out=.4)
add(19.72,'Adv04_Warden026',-14,1.68,echo=.115,low=6400)
add(22.03,33,-26,speed=.87,echo=.18)
air(21.99,.86,-22)
add(22.10,'Bgm_004',-24,l=7.38,fade=.28,out=.43)
add(25.19,'Adv04_Warden027',-14,echo=.15)
add(25.02,66,-20)
add(26.29,66,-21,pan=-.4)
add(27.38,36,-28,l=2.18,out=.24)
for j in range(5):tick(27.4+j*.42,(-1)**j*.3)
add(29.42,32,-22,speed=.64,echo=.28)
tone(29.51,-16,48,.72)
add(30.75,162,-23)
add(31.52,'Trial13_Nanoka017',-13,echo=.19)
add(32.7,33,-34,l=1.63,rev=True)
B=60/174
def beat(i):return 46+i*B
add(33.72,'Song_001',-14.3,32.03,34.44,fade=.68,out=.12)
add(beat(61),'Song_001',-25,44.31+61*B,1.11,fade=.75,out=.1,echo=.76,low=4500)
for i in [-32,-28,-24,-20]:
 add(beat(i),28,-24,pan=.43 if i%8 else -.43,speed=.94)
add(beat(-16),43,-22,l=1.7)
add(beat(-8),58,-25,l=2.2,out=.42)
add(beat(-2),162,-19)
for j in (0,4,16,24,32,40,48,56,64):
 tone(beat(j),-20 if j!=64 else -16,47 if j%16==0 else 52,.44)
for j in [-16,-12,0,4,8,20,32,40,48,52,56,63]:air(beat(j),.58,-23,(-1)**(j//4)*.58)
for j in [0,4,40]:add(beat(j),56,-25,pan=.4 if j==4 else -.4)
for j in [8,32,52]:add(beat(j),120,-24,speed=(.95 if j==8 else .72))
add(beat(64),33,-23,out=1.7,echo=.18,speed=.84)
add(beat(64),8,-25,l=4,fade=.04,out=1.0)
add(beat(64)+.2,24,-32,fade=.75,out=2)
mix[-R:]*=np.linspace(1,0,R)[:,None]
mix=.94*np.tanh(mix*1.04)
sf.write('work/mix.wav',mix,R,subtype='PCM_24')

