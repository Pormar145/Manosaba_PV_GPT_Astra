from lib import *
from PIL import ImageFilter,ImageOps
import cv2 as cv,numpy as np,math,subprocess,time,random
from functools import lru_cache
from math import sin,cos,pi,exp
cv.setNumThreads(3)
W,H=1920,960
cx,cy=W//2,H//2
A=cv.LINE_AA
C=ct.CDLL(str(Path("work/paint.dll").resolve()))
ivory=(255,243,220); scar=(218,14,51);gold=(214,171,116)
F=Path('C:/Windows/Fonts')
fonts=['NotoSerifSC-VF.ttf','BOD_R.ttf','BOD_I.ttf','times.ttf','simkai.ttf','GARA.TTF','NotoSerifJP-VF.ttf']
def sat(x):return min(1,max(0,x))
def sm(x):
 x=sat(x);return x*x*(3-2*x)
def eo(x):return 1-(1-sat(x))**3
def ramp(t,a,b):return sm((t-a)/(b-a))
def win(t,a,b,d=.26):return sm((t-a)/d)*sm((b-t)/d)
def lin(x,y,p):return x+(y-x)*p
def pt(x,y):return round(x),round(y)
def blank(col=(11,6,13)):
 a=np.empty((H,W,3),np.uint8);a[:]=col;return a
def arr(im):return np.array(im)
@lru_cache(100)
def font(s,k=0,weight=600):
 f=ImageFont.truetype(str(F/fonts[k]),s)
 if k in [0,6]:f.set_variation_by_axes([weight])
 return f
@lru_cache(240)
def words(s,sz,col=ivory,gap=0,k=0,wt=600,shadow=0):
 f=font(sz,k,wt)
 widths=[f.getlength(c) for c in s]
 im=Image.new('RGBA',(int(sum(widths)+len(s)*gap+sz*1.5),int(sz*2.2)))
 d=ImageDraw.Draw(im);x=sz*.64
 for c,w in zip(s,widths):
  d.text((x,sz*1.36),c,font=f,fill=col,anchor='ls')
  x+=w+gap
 if shadow:
  m=im.getchannel('A');b=Image.new('RGBA',im.size,(6,1,8,0));b.putalpha(m.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(shadow)).point(lambda a:min(245,a*3)))
  im=Image.alpha_composite(b,im)
 return arr(im.crop(im.getbbox()))
def blend(a,o,x,y,op=1,plus=False):
 if op<=0:return
 h,w=o.shape[:2];x,y=pt(x,y)
 if x>=W or y>=H or x+w<0 or y+h<0:return
 assert o.flags.c_contiguous and a.flags.c_contiguous and o.shape[2]==4
 C.blend(ct.c_void_p(a.ctypes.data),ct.c_void_p(o.ctypes.data),W,w,h,x,y,round(sat(op)*255),int(plus))
def put(a,o,x=cx,y=cy,w=None,op=1,ang=0,plus=False):
 h0,w0=o.shape[:2]
 if w is None:w=w0
 if w<=1 or op<=.002:return
 z=w/w0
 h=h0*z
 if not ang:
  if x+w*.5<0 or x-w*.5>W or y+h*.5<0 or y-h*.5>H:return
  if z!=1:o=cv.resize(o,(max(1,round(w)),max(1,round(h))),interpolation=cv.INTER_AREA if z<.6 else cv.INTER_LINEAR)
  blend(a,o,x-w/2,y-h/2,op,plus)
 else:
  mat=cv.getRotationMatrix2D((w0*.5,h0*.5),ang,z)
  r=ang*pi/180;bw=abs(cos(r))*w+abs(sin(r))*h;bh=abs(sin(r))*w+abs(cos(r))*h
  l=max(0,int(x-bw*.5));t=max(0,int(y-bh*.5));u=min(W,int(x+bw*.5)+1);v=min(H,int(y+bh*.5)+1)
  if u<=l or v<=t:return
  mat[:,2]+=[x-l-w0/2,y-t-h0/2]
  blend(a,cv.warpAffine(o,mat,(u-l,v-t)),l,t,op,plus)
def txt(a,s,x,y,sz,col=ivory,gap=0,k=0,wt=600,op=1,sh=0,z=1,ang=0):
 o=words(s,sz,col,gap,k,wt,sh)
 put(a,o,x,y,o.shape[1]*z,op,ang)
@lru_cache(48)
def pic(s):
 p=Path('art')/(s+('.jpg' if s[0] in 'sm' else '.png'))
 return arr(Image.open(p))
def cam(s,z=1,x=.5,y=.5,ang=0,blur=0,shake=0):
 o=pic(s) if type(s)==str else s
 h,w=o.shape[:2]
 m=cv.getRotationMatrix2D((w*x,h*y),ang,max(W/w,H/h)*z)
 m[:,2]+=[cx-x*w+shake*sin(T*91),cy-y*h+shake*cos(T*153)]
 a=cv.warpAffine(o[:,:,:3] if o.shape[-1]==3 else cv.cvtColor(o,cv.COLOR_RGBA2RGB),m,(W,H),borderMode=cv.BORDER_REFLECT_101)
 if blur>1:a=soft(a,blur)
 return a
def soft(a,r):
 h,w=a.shape[:2]
 b=cv.resize(a,(max(2,int(w/r)),max(2,int(h/r))),interpolation=cv.INTER_LINEAR)
 return cv.resize(cv.GaussianBlur(b,(5,5),1),(w,h))
def mix(a,b,f):
 return cv.addWeighted(a,1-sat(f),b,sat(f),0)
def mono(a,lo=(13,6,23),hi=ivory):
 lut=np.linspace(lo,hi,256).astype('uint8').reshape(1,256,3)
 return cv.LUT(cv.cvtColor(cv.cvtColor(a,cv.COLOR_RGB2GRAY),cv.COLOR_GRAY2RGB),lut)
def dim(a,d):return cv.convertScaleAbs(a,alpha=d)
def cut(a,b,p,slope=.52):
 x=int((W+H*abs(slope))*p-abs(slope)*H*.5)
 mask=np.zeros((H,W),np.uint8)
 cv.fillConvexPoly(mask,np.int32([[0,0],[x+slope*cy,0],[x-slope*cy,H],[0,H]]),255,A)
 cv.copyTo(b,mask,a)
 return a
def line(a,x,y,u,v,col=gold,w=2):cv.line(a,pt(x,y),pt(u,v),col,w,A)
def dia(a,x,y,r,col=gold,fill=False):
 p=np.int32([[x-r,y],[x,y-r*1.46],[x+r,y],[x,y+r*1.46]])
 if fill:cv.fillConvexPoly(a,p,col,A)
 else:cv.polylines(a,[p],True,col,2,A)
def rule(a,x,y,l,c=gold):
 for j in (-1,1):
  line(a,x+j*20,y,x+j*l,y,c,1);dia(a,x+j*l,y,4,c,True)
 dia(a,x,y,9,c);dia(a,x,y,3,c,True)
@lru_cache(20)
def flareimg(col):
 y,x=np.mgrid[-1:1:320j,-1:1:320j]
 o=np.zeros((320,320,4),np.uint8);o[:,:,:3]=col
 o[:,:,3]=np.uint8(np.maximum(0,1-(x*x+y*y)**.5)**2.4*255)
 return o
def glow(a,x,y,w,c=(255,164,108),alpha=.6):put(a,flareimg(c),x,y,w,alpha,plus=True)
def ray(a,x,y,r,t=0,col=ivory):
 for j in range(4):
  v=t+j*pi/2;u=r*(1 if j%2 else .56)
  line(a,x,y,x+u*cos(v),y+u*sin(v),col,1)
 glow(a,x,y,r*2,col,.6)
def thread(a,pts,w=4,col=scar):
 p=np.array(pts,np.int32)
 cv.polylines(a,[p],False,(57,0,16),w+2,A)
 cv.polylines(a,[p],False,col,w,A)
 cv.polylines(a,[p-[0,1]] if False else [np.int32(p-[0,1])],False,(255,91,85),1,A)
def ribbon(a,y=460,d=65,rate=1.0,phase=0,th=4):
 x=np.arange(-20,1950,8);v=x/310
 thread(a,np.c_[x,y+d*(np.sin(v+T*rate+phase)+.34*np.sin(v*2-T*2.3))],th)
def dust(a,n=90,warm=True,speed=1):
 for j in range(n):
  u,v,r,b=rand[j]
  x=(u*2100+speed*(24*T+85*sin(v*64+T*.4))%2100)%2100-90;y=(v*1150-speed*T*(17+b*52))%1150-100
  if not (0<x<W and 0<y<H):continue
  col=(255,203,136) if warm else (237,217,255)
  c=tuple(int(m) for m in ((.5+.5*sin(T*1.7+j*3.7))*.77*(np.array(col)-a[int(y),int(x)])+a[int(y),int(x)]))
  cv.circle(a,pt(x,y),1+int(r**5*3),c,-1,A)
  if j%17==0:glow(a,x,y,50,col,.23)
rand=np.random.default_rng(18).random((500,4))
# Wing silhouettes and veins, independently articulated
@lru_cache(64)
def moth(phase,style):
 im=Image.new('RGBA',(480,410));d=ImageDraw.Draw(im)
 for sign in [-1,1]:
  def points(p):
   z=.16+.84*(.5+.5*cos(phase*2*pi/20))**.65
   return [(240+sign*x*z,220+y-x*(1-z)*.36) for x,y in p]
  c=[(170,0,40),(242,212,165),(36,9,28)][style]
  border=[(62,0,23),(112,57,55),(5,1,11)][style]
  fiber=[(255,68,88),(255,247,197),(130,33,48)][style]
  for poly in [[(0,0),(50,-66),(103,-110),(181,-145),(217,-149),(209,-106),(179,-51),(170,-24),(139,-9),(121,18),(70,24)],[(3,5),(95,5),(140,20),(147,64),(126,85),(123,100),(105,102),(90,122),(69,113),(53,131),(30,109)]]:
   d.polygon(points(poly),c,outline=border,width=6)
  for x,y in [(183,-131),(171,-52),(130,0),(123,60),(70,106)]:
   d.line(points([(3,7),(x*.55,y*.27),(x,y)]),fiber,3)
  for x,y in [(182,-96),(166,-74),(147,-42),(94,81),(68,91)]:
   u,v=points([(x,y)])[0];d.ellipse((u-4,v-6,u+4,v+6),fiber)
  d.line(points([(0,-10),(10,-50),(40,-81)]),border,4)
 d.ellipse((233,188,247,298),border)
 return arr(im)
def butterfly(a,x,y,w,phase,ang=0,style=0,op=1):
 put(a,moth(int(phase*20)%20,style),x,y,w,op,ang)
def swarm(a,n,t,speed=1,style=0,scale=1):
 for j in range(n):
  u,v,b,r=rand[211+j]
  x=(u*2300+sin(8*b+t*2)*153+speed*t*135)%2300-190
  y=(v*1460-t*speed*(130+220*r))%1460-210
  butterfly(a,x,y,(34+r**5*224)*scale,t*(2.3+2*r)+v,42*sin(t*2+b*36),style,.93)
def finish(a,bright=0,fade=1,split=1,tint=0,vig=100):
 small=cv.resize(a,(240,120),interpolation=cv.INTER_AREA)
 halo=cv.resize(cv.GaussianBlur(cv.subtract(small,(154,154,154)),(9,9),2.1),(W,H))
 b=np.empty_like(a)
 C.grade(*[ct.c_void_p(o.ctypes.data) for o in (a,b,halo)],int(T*8983),int(bright*256),int(sat(fade)*256),int(split),round(sat(tint)*256),vig)
 return b


people=[61,101,47,132,134,119,88,118,57,20,68,150,135]
@lru_cache(16)
def arch(k):
 w,h=332,510
 im=Image.new('RGBA',(w,h));d=ImageDraw.Draw(im)
 def shape(r):
  return [(166+sign*(166-r)*sin(i*pi/100),r+(194-r)*(1-cos(i*pi/100))+i*.46) for sign in (-1,1) for i in (range(50,-1,-1) if sign==-1 else range(51))]+[(w-r,h-r),(r,h-r),(r,217)]
 for i,col in [(1,gold),(4,(25,14,26)),(10,(174,126,89)),(12,(44,23,44)),(21,gold)]:
  d.polygon(shape(i),col)
 m=Image.new('L',im.size);ImageDraw.Draw(m).polygon(shape(24),255)
 u=Image.fromarray(pic('m13_1')).crop((775,90,1267,834)).resize(im.size)
 u=Image.blend(Image.new('RGB',im.size,(50,14,37)),u,.67)
 portrait=Image.fromarray(pic('p'+str(k))).resize((387,387),Image.Resampling.LANCZOS)
 u.paste(portrait,(-28,125),portrait)
 im.paste(u,(0,0),m)
 for j in [-1,1]:
  for r in [6,16,26]:d.line((166+j*r,60,166+j*(r+68),140),fill=gold,width=2)
 d.polygon([(166,34),(183,78),(166,112),(149,78)],(114,14,32),outline=ivory,width=3)
 for x in [13,w-14]:
  for y in (219,228,457,466):d.line((x-11,y,x+11,y),gold,width=5)
 return arr(im)
def gallery(t):
 u=sm(t/2.5)
 z=1+1.45*(1-u)+.035*sin(t*1.5)
 a=cam('m13_1',1.4+.3*u,.5,.43,blur=12);a=dim(a,.22)
 for j,k in enumerate(people):
  x=(j-3 if j<7 else j-9.5)*248
  y=-200 if j<7 else 200
  r=eo((t-.048*abs(j-3))/.76)
  put(a,arch(k),960+x*z,480+(y+205*(1-u))*z+(1-r)*190,237*z,r)
 a=dim(a,1-.43*ramp(t,1.66,2.5))
 ribbon(a,485,42+130*(1-u),1.3,.2,4)
 if t>1.35:
  p=eo((t-1.35)/.86)
  put(a,banner,960,480,1580*p,.98)
  txt(a,'十三名少女，囚于孤岛。',960,480,76,ivory,14,wt=650,op=p,sh=5,z=1.09-.09*p)
  txt(a,'X I I I',960,367,49,gold,10,1,op=p,sh=4)
  rule(a,960,573,350*p)
 dust(a)
 return a
banner=np.zeros((220,1440,4),np.uint8);banner[:,:,:3]=(18,6,17)
banner[:,:,3]=np.uint8(247*np.clip(np.minimum(1-abs(np.linspace(-1,1,1440))[None,:],1-abs(np.linspace(-1,1,220))[:,None])*5,0,1))
roman='I II III IV V VI VII VIII IX X XI XII XIII'.split()
@lru_cache(2)
def wheel(reverse):
 a=np.zeros((1480,1480,4),np.uint8)
 g=(*gold,236);c=(*scar,245)
 for r,w in [(731,2),(718,5),(706,2),(598,2),(585,4),(562,2),(507,1),(313,3),(304,2),(92,4),(73,2)]:
  cv.circle(a,(740,740),r,c if r in [585,92] else g,w,A)
 def pol(v,r):return pt(740+sin(v)*r,740-cos(v)*r)
 for i in range(260):
  v=2*pi*i/260
  cv.line(a,pol(v,564),pol(v,543 if i%5==0 else 554),g,3 if i%5==0 else 1,A)
 for j in range(13):
  v=2*pi*j/13
  cv.line(a,pol(v,507),pol(v+2*pi*5/13,507),c,2,A)
  cv.line(a,pol(v,310),pol(v,543),g,1,A)
  cv.circle(a,pol(v,506),49,g,2,A);cv.circle(a,pol(v,506),12,g,3,A)
  dia(a,*pol(v,506),20,c)
  dia(a,*pol(v+pi/13,652),6,g,True)
 im=Image.fromarray(a)
 for j,s in enumerate(roman):
  o=Image.fromarray(words(s,60,ivory,4,1))
  v=2*pi*(j+1)/13
  o=o.rotate(-v*180/pi,expand=True,resample=Image.Resampling.BICUBIC)
  x,y=pol(v,649);im.alpha_composite(o,(x-o.width//2,y-o.height//2))
 return arr(im)
def clock(a,x,y,w,ang,op=.8):
 put(a,wheel(0),x,y,w,op,ang)
def logoimage():
 im=Image.open('art/l5.png').crop((0,661,1263,1314))
 return arr(im)
logo=logoimage()
subtitleShade=banner.copy()
subtitleShade[:,:,3]=np.uint8(235*np.exp(-((np.linspace(-1,1,220)[:,None]*1.96)**2+(np.linspace(-1,1,1440)[None,:]*1.68)**4)))
def sub(a,s,t,b,e):
 f=win(t,b,e,.18)
 if f:
  put(a,subtitleShade,960,865,1490,.74*f)
  txt(a,s,960,859,49,ivory,5,wt=600,sh=5,op=f)
def jail(a,t):
 for j in range(-5,6):
  x=960+j*247+93+97*t
  v=eo((t-.028*abs(j))/.39)
  for dx in [-19,19]:
   line(a,x+dx,-20,x+dx-126*v,-20+1080*v,(10,5,19),42)
  line(a,x+34,-20,x+34-126*v,-20+1080*v,(104,78,117),4)
  line(a,x-31,-20,x-31-126*v,-20+1080*v,(43,28,58),5)
def hands(t):
 u=t/2.28;z=1.08+.4*u+.24*u**6
 a=cam("s470_9" if t<2.1 else 's470_10',z,.515,.456,-3+u*3)
 dust(a,52)
 x=np.linspace(-100,2050,155)
 y=480+96*(1-u)*np.sin(x/133+t*2)+31*(1-u)*np.sin(x/57-t)
 i=max(2,int(len(x)*eo(t/1.55)))
 thread(a,np.c_[x[:i],y[:i]],5)
 if u>.81:glow(a,960,480,730,(255,117,87),ramp(u,.81,1))
 return a
def main1(t):
 global T
 T=t
 bright=0;fade=1;split=1;tint=0
 if t<4.66:
  p=sm(t/4.6)
  a=cam('s400_2',1.61-.49*p,.491+.028*p,.433+.053*p,-3.6+3.6*p,blur=max(0,18-16*t))
  glow(a,1660-230*p,371,1580,(255,147,64),.61)
  dust(a,140)
  a=dim(a,.1+.9*ramp(t,.24,1.3))
  butterfly(a,945+88*t*t,513-108*t+60*sin(t*4),241+112*t,t*2.85,-25-25*t)
  fade=ramp(t,0,.68)
  sub(a,'明明以为，我们还能再做朋友……',t,.73,3.56)
  sub(a,'还能重新来过……',t,3.56,6.8)
  bright=.42*ramp(t,4.33,4.66)
 elif t<6.94:
  a=hands(t-4.66);sub(a,'还能重新来过……',t,3.56,6.77)
  split=1+12*ramp(t,6.57,6.94)
 elif t<7.32:
  a=blank()
  if t<7.05:
   a=mono(hands(2.18),scar,(14,5,15));put(a,pic('c81'),960,480,2320)
 elif t<10.46:
  u=t-7.32
  if u<1.62:
   a=cam('m1_1',1.38-.29*eo(u/1.63),.436,.5,-3+u,shake=24*exp(-6*u))
   dust(a,180,False);jail(a,u)
   glow(a,560,200,1150,(189,153,255),.44)
   fade=eo(u/.14)
  else:
   p=u-1.62
   a=cam('s490_1',1.25+.67*exp(-p*5)+.13*p,.434,.325+.083*eo(p),2-4*p,shake=14*exp(-5*p))
   dust(a,100,False);bright=.26*exp(-9*p)
   if p>1.18:jail(a,(p-1.18)*2.6)
 elif t<14.69:
  a=gallery(t-10.46)
  bright=.45*ramp(t,14.43,14.69)
 elif t<18.35:
  p=(t-14.69)/3.66
  a=cam('s360_1',1.11+.55*p,.462-.056*p,.465-.127*p,-2+p*4)
  glow(a,317+114*p,105,1490,(255,221,154),.65)
  dust(a,125)
  butterfly(a,1760-p*2060,690-p*535+75*sin(p*8),85+260*p**3,p*9,26,1)
  sub(a,'我相信，不会发生凶杀案的。',t,14.93,18.18)
  bright=.4*exp(-8*p)+.67*ramp(p,.90,1)
 elif t<19.75:
  u=t-18.35
  a=cam('s270_2',1.07+.52*exp(-8*u)+.08*u,.5,.5,7*exp(-3*u),shake=27*exp(-7*u))
  if u<.09:a=mono(a,(255,250,231),scar)
  swarm(a,22,u,1.18)
  fade=1-ramp(u,.87,1.29);split=3+13*exp(-7*u)
 elif t<22.07:
  u=t-19.75
  a=cam('s500_1',1.05+.11*u+.62*ramp(u,1.8,2.4),.5,.53)
  a[::4]=dim(a[::4],.51)
  for j in range(5):
   x=int((t*696+j*183)%960)
   a[x:x+4]=np.roll(a[x:x+4],int(24*sin(4*j+74*t)),1)
  a=mix(a,mono(a,(14,9,24),(171,243,252)),.56)
  split=4+14*exp(-u*12);fade=eo(u/.16)
  sub(a,'只要发生凶杀案……',t,19.75,22.02)
 elif t<25.12:
  u=t-22.07
  z=1.035+1.28*exp(-u*4)+.1*u
  a=cam('m13_1',z,.50,.54,0,shake=15*exp(-8*u))
  a=mix(a,cam('s700_1',z,.5,.54),ramp(u,.48,1.36))
  a=dim(a,1-.41*ramp(u,.3,1))
  clock(a,960,483,1240+1060*exp(-u*3),-12*u-55*exp(-u*4),.72*eo(u))
  dust(a,115)
  put(a,banner,960,475,1680,.87*eo(u))
  txt(a,'魔女审判',960,460,174,ivory,36,wt=750,op=eo(u/.58),z=1+.38*exp(-4*u),sh=10)
  txt(a,'THE   WITCH   TRIAL',960,622,30,gold,9,1,op=eo(u),sh=4)
  rule(a,960,304,305*eo(u))
  sub(a,'我们就会举行魔女审判。',t,22.09,24.94)
  bright=.55*exp(-9*u)
 elif t<27.57:
  u=t-25.12
  a=cam('s580_1',1.36+.12*u,.555+.147*eo((u-1.1)/.49),.407)
  b=cam('s590_1',1.52+.10*u,.398,.39)
  f=eo((u-1.1)/.49)
  if f:
   x=lin(2320,960,f)
   for j in range(H):
    i=min(W,int(x+(480-j)*.49));a[j,i:]=b[j,i:]
   line(a,x+235,0,x-235,960,scar,7)
  dust(a,57,False)
  sub(a,'被选为魔女的囚犯……',t,25.12,27.48)
 elif t<29.5:
  u=t-27.57
  a=dim(cam('s470_1',1.2+.51*u,.5,.42,blur=4),.55)
  clock(a,960,460,1210-120*u,-u*26-78*sm(u/1.9),.85)
  put(a,banner,960,465,1370,.93)
  txt(a,'一人一票',960,455,115,ivory,28,sh=8,z=.92+.07*u)
  txt(a,'V O T E',960,583,37,gold,14,1,sh=5)
  ribbon(a,545,45*(1-sm(u/1.85)),2)
  dust(a,60);split=2+10*ramp(u,1.64,1.93)
 elif t<31.32:
  u=t-29.5
  a=mono(cam('s700_4',1.08+.36*exp(-6*u),.5,.5,shake=23*exp(-5*u)),(27,0,11),(231,0,41))
  txt(a,'处刑',960,443,437,ivory,105,wt=900,sh=10,z=1+.43*exp(-11*u)+.046*u)
  ribbon(a,448,20,1.4,0,10)
  swarm(a,31,u,1.6,2)
  sub(a,'将被处以死刑。',t,29.54,31.26)
  fade=1-ramp(u,1.28,1.8);split=3+22*exp(-9*u)
 else:
  u=t-31.32
  a=dim(cam('m12_1',1.38,.5,.5,blur=13),.42)
  glow(a,943,342,1620,(154,121,208),.83)
  clock(a,960,540,1120+49*u,12*u,.36)
  put(a,pic('p150'),960,521-18*u,1190+50*u)
  dust(a,82,False)
  txt(a,'相信',392,447,173,ivory,16,sh=10,op=eo((u-.24)/.65))
  if u>1.68:
   txt(a,'怀疑',1528,447,173,(255,44,73),16,sh=9,op=eo((u-1.68)/.33))
   ribbon(a,499,48,3,1)
  sub(a,'我会为了最终能相信，而首先去怀疑。',t,31.4,34.48)
  fade=sm(u/.37)
 return finish(a,bright,fade,split,tint)


@lru_cache(8)
def paper(j):
 k=['p58','p27','p0','p55','p143','p60'][j]
 name=['钥匙','苹果','手机','碎片','书册','钢笔'][j]
 a=Image.fromarray(pic('c129')).convert('RGB').resize((672,930))
 a=Image.blend(a,Image.new('RGB',a.size,(233,218,190)),.38)
 d=ImageDraw.Draw(a);ink=(50,33,40);red=(127,9,31)
 d.rectangle((26,24,646,905),outline=ink,width=3)
 d.rectangle((33,31,639,898),outline=ink,width=1)
 for x in [33,639]:
  for y in [31,898]:d.polygon([(x,y-13),(x+12,y),(x,y+13),(x-12,y)],ink)
 d.text((65,64),'EXHIBIT   '+roman[j],font=font(39,1),fill=ink)
 d.text((602,88),'物 证 记 录',font=font(26),anchor='rm',fill=red)
 d.line((64,124,607,124),ink,3)
 d.line((64,735,607,735),ink,3)
 for y in range(762,854,27):d.line((313,y,607,y),ink)
 d.text((69,790),name,font=font(67,0,800),anchor='lm',fill=ink)
 im=Image.fromarray(pic(k));im=im.crop(im.getbbox());im.thumbnail((490,536))
 x,y=336-im.width//2,430-im.height//2
 b=Image.new('RGBA',im.size,(46,24,24));b.putalpha(im.getchannel('A').point(lambda v:v*.38))
 a.paste(b,(x+12,y+14),b);a.paste(im,(x,y),im)
 d.ellipse((452,693,595,836),outline=red,width=6);d.ellipse((462,703,585,826),outline=red,width=2)
 d.text((523,767),'检',font=font(74,0,800),fill=red,anchor='mm')
 return arr(a.convert('RGBA'))
def board(b):
 places=[(0,0,-10),(1090,391,9),(2040,-185,-5),(3160,175,12)]
 k=min(3,max(0,int((b+32)//4)))
 q=b+32-k*4
 u=sm((q-2.7)/1.28)
 x,y,r=places[k];xx,yy,rr=places[min(k+1,3)]
 z=.87+.08*cos(q*pi/2)-.29*sin(u*pi)
 ax=lin(x,xx,u)+138*sin(b*.51);ay=lin(y,yy,u)+40*cos(b*.6)
 a=dim(cam('m12_1',2.1,.31+ax*.000103,.46+ay*.0002,5*sin(b*.34),blur=6),.31)
 clock(a,960-ax*.2,470,1510,b*3,.36)
 for j,(px,py,ang) in enumerate(places+[(710,-660,17),(2380,918,8)]):
  l=960+(px-ax)*z;v=480+(py-ay)*z
  if -580<l<2500 and -640<v<1600:
   put(a,paper(j),l,v,642*z,1,ang+sin(b*.48)*5)
 pins=[]
 for px,py,ang in places:
  pins.append((960+(px-ax-175)*z,480+(py-ay-285)*z))
 thread(a,[(-30,878),*pins,(2420,-100)],6)
 for l,v in pins:
  cv.circle(a,pt(l,v),18,(53,2,18),-1,A);cv.circle(a,pt(l-3,v-4),13,scar,-1,A);cv.circle(a,pt(l-7,v-9),5,ivory,-1,A)
 dust(a,60)
 if k<4:
  right=k%2==0
  l=1490 if right else 430
  put(a,subtitleShade,l,470,973,.76*win(q,-.3,3.64,.54))
  title=['搜查','取证','对质','推理'][k]
  txt(a,title,l,466,146,ivory,18,wt=800,sh=9,op=win(q,-.3,3.64,.54),z=1+.25*exp(-q*3))
  if q<3.46:rule(a,l,594,228*win(q,-.1,3.46,.4))
 if 2.83<q<3.94 and k!=3:a=mix(a,soft(a,10),sin(u*pi)*.51)
 return a
@lru_cache(1)
def panes():
 sub=cv.Subdiv2D((0,0,W,H))
 for j in range(72):
  u,v,r,f=rand[j]
  sub.insert((cx+(u-.5)*W*(.22+.78*r),cy+(v-.5)*H*(.21+.79*r)))
 polys,_=sub.getVoronoiFacetList([])
 result=[]
 for p in polys:
  x,y,w,h=cv.boundingRect(p);l=max(0,x);top=max(0,y);w=min(x+w,W)-l;h=min(y+h,H)-top
  if w<2 or h<2:continue
  mask=np.zeros((h,w),np.uint8)
  pp=np.int32(p-[l,top]);cv.fillConvexPoly(mask,pp,255,A)
  result.append((l,top,w,h,mask,pp))
 return result
def shatter(a,old,f):
 for j,(x,y,w,h,m,p) in enumerate(panes()):
  r,s,t,v=rand[j]
  q=max(0,f*1.32-.22*r)
  if q>=1:continue
  z=1+q*q*(1+s*2)
  xx=x+w*.5;yy=y+h*.5
  ux=960+(xx-960)*(1+q*2.3)+830*(s-.5)*q
  uy=480+(yy-480)*(1+q*2.5)+1330*(r-.5)*q+340*q*q
  if abs(ux-960)>1000+w*z or abs(uy-480)>560+h*z:continue
  tile=cv.cvtColor(old[y:y+h,x:x+w],cv.COLOR_RGB2RGBA)
  tile[:,:,3]=m
  cv.polylines(tile,[p],True,(238,218,255,190),2,A)
  put(a,tile,ux,uy,w*z,1-sm(q*1.1),(v-.5)*q*220)
def duel(hiro,u):
 direction=-1 if hiro else 1
 z=exp(-u*7.2)
 a=mono(cam('m13_1',1.38+.1*u,.48,.38, -direction*8,blur=5),(9,5,24),(128,22,47) if hiro else (35,86,131))
 px=960-343*direction
 clock(a,px,465,1490+123*u,direction*(38+27*u),.68)
 put(a,pic('c2' if hiro else 'c4'),960-3200*z*direction,482,2690,1,(-19 if hiro else 4)+12*z)
 glow(a,px,360,1470,(238,10,23) if hiro else (66,174,255),.6)
 o=pic('c35' if hiro else ('c110' if u<.26 else 'c194'))
 w=1500+175*u+550*z
 x=(1528 if hiro else 226)+direction*(111*u-1050*z)
 y=(900 if hiro else 1040)+22*u+320*z
 put(a,o,x,y,w,1,6*direction*(1-u))
 put(a,pic('c8' if hiro else 'c47'),970+direction*490*u,524+340*u,2240+350*u,.86,18*u)
 if u>.05:
  tx=960+direction*(515+540*exp(-(u-.05)*9))
  txt(a,'指证' if hiro else '反驳',tx,469,211,ivory,17,wt=900,sh=12,ang=direction*9)
  txt(a,'二阶堂希罗' if hiro else '樱羽艾玛',tx,665,50,ivory,19,wt=700,sh=7)
  rule(a,tx,267,196)
 dust(a,84,hiro,5)
 return a
def triptych(b):
 k=max(0,min(2,int((b-16)/2)))
 u=(b-16-2*k)/2
 a=dim(cam('m13_1',1.17+.026*(b-16),.5,.5,blur=3),.59)
 clock(a,1210,480,1444,8*b,.51)
 for j in range(3):
  p=eo((b-16-1.73*j)/1.08)
  if p<=0:continue
  o=pic(['s30_1','s40_1','s220_1'][j])
  x=[.509,.535,.462][j];y=[.39,.32,.33][j]
  z=1.34+.055*(b-16-j*1.74)
  h,w=o.shape[:2]
  cx=320+j*640
  m=cv.getRotationMatrix2D((w*x,h*y),0,(H/h)*z)
  m[:,2]+=[cx-w*x,480-h*y+(1-p)*1200*(-1 if j%2 else 1)]
  v=cv.warpAffine(o,m,(W,H),borderMode=cv.BORDER_REFLECT)
  poly=np.int32([[cx-165,0],[cx+469,0],[cx+165,960],[cx-469,960]])
  if j==0:poly[0,0]=0
  if j==2:poly[2,0]=1920
  mask=np.zeros((H,W),np.uint8)
  cv.fillConvexPoly(mask,poly,255,A)
  cv.copyTo(dim(v,p),mask,a)
  line(a,cx-168,0,cx-472,960,gold,2)
 if b>=22:ribbon(a,763-(b-22)*160,68,3)
 dust(a,104,False)
 return a
def sparks(a,f):
 for j in range(96):
  u,v,r,b=rand[j]
  x=W*u+55*sin(f*5+7*r);y=(H*v-f*(280+470*r))%H
  line(a,x,y,x+7*sin(6*b),y+5+27*r,(254,126+int(114*b),48),1+int(r*3))
  if r>.78:glow(a,x,y,82,(255,70,23),.69)
def broken(a,u):
 x=np.linspace(-100,960,151)
 for j in [-1,1]:
  bend=sm(u/.88)
  y=486+(1-bend)*24*np.sin(x/185+6*u)+bend*(x/960)**3*(265*np.sin(x/216+u*4)+j*95)
  thread(a,np.c_[960+j*(954-x+850*bend),y],5)
def finale(t):
 u=t-46-64*60/174
 a=mono(cam('m13_1',1.12+.012*u,.5,.467,blur=4),(6,3,12),(71,12,32))
 clock(a,960,465,1586-45*u,7*u,.25)
 glow(a,960,481,1710,(132,7,23),.54)
 dust(a,145)
 swarm(a,20,u,.48,0,.72)
 a=dim(a,1-.32*eo(u/.7))
 for j in (-1,1):
  x=np.arange(-120,436)
  thread(a,np.c_[960+j*(942-x),489+25*np.sin(x*.011+2*u)*(1-x/436)],3)
  dia(a,960+j*504,489,8,scar,True)
 w=1075+447*exp(-4.55*u)-10*u
 put(a,logo,960,446,w,eo(u/.6))
 if .67<u<2.1:
  xx=342+1267*(u-.67)/1.43
  ray(a,xx,453+185*sin((xx-240)*.005),99,.18*u)
 txt(a,'MAGICAL GIRL WITCH TRIALS',960,812,32,gold,11,1,op=ramp(u,.46,1.32))
 if u>2:
  butterfly(a,2160-1345*eo((u-2)/3.7),103+108*sm((u-2)/3.5)+90*sin(3*u)*max(0,1-(u-2)/3.5),136,u*2.1,-20)
 return finish(a,.67*exp(-7*u),1-ramp(u,5.14,6.26),1)

@lru_cache(1)
def cracked():
 return duel(True,.99)
def main2(t):
 b=(t-46)*174/60
 bright=0;fade=1;tint=0;split=1
 if b< -16:
  a=board(b)
  pulse=(b+32)%4
  bright=.44*exp(-5*pulse)
  if b< -32:fade=sm((t-34.6)/.28)
 elif b< -12:
  u=(b+16)/4
  a=cam('p87',1.04+.5*u,.505,.51,ang=-8+12*u)
  clock(a,956,453,831+396*u,110*u,.39)
  ray(a,905,449,260*(1-u),u)
  put(a,pic('c81'),960,480,2010*u+870,sm(u*2))
  split=1+9*u
 elif b< -8:
  u=(b+12)/4
  a=mono(cam('s470_9',1.32-.2*u,.5,.465),(24,0,12),(173,3,33))
  ribbon(a,520,83*(1-u),1.4)
  txt(a,'这一票，你投给谁？',960,458,113,ivory,22,sh=10,z=1+.23*exp(-8*u))
  dust(a,41);bright=.23*exp(-12*u)
 elif b< -2:
  u=(b+8)/6
  k=int(u*6)
  a=cam(['m9_1','m9_2','m12_1','m3_2','m14_1','s700_1'][k],1.03+u**2*.98,.5,.50,-2.8+u*5.6)
  dust(a,120,False,5)
  if k%2:a=mix(a,mono(a,(9,5,19),(202,15,38)),.49)
  butterfly(a,960+105*sin(u*6),480+93*cos(u*5),194+94*u+u**14*2310,u*6,28*sin(8*u))
  split=3+9*u
 elif b<0:
  u=(b+2)/2
  a=mono(cam('s470_9',2.25+.2*u,.515,.45),(16,12,28),(237,234,225))
  thread(a,[(0,480),(1920,480)],4)
  fade=win(u,.02,1,.17)
 elif b<8:
  u=b%4/4
  a=duel(b>=4,u)
  bright=.55*exp(-9*u);split=1+13*exp(-8*u)
 elif b<16:
  u=(b-8)/8
  a=cam('s440_0' if b<12 else 's440_1',1.16+.48*exp(-6*u)+.16*u,.5,.5,-49*(1-u)**2)
  if b<12:shatter(a,cracked(),u*2)
  dust(a,143,False,3)
  bright=.44*exp(-4*(b%4));split=2
 elif b<24:
  a=triptych(b)
  bright=.19*exp(-4*((b-16)%2))
 elif b<28:
  u=(b-24)/4
  a=cam(['s50_4','s50_1','s50_2','s50_3'][int(b-24)],1.41-.22*u,.41+.04*u,.41,6-10*u)
  sparks(a,u);glow(a,1123,857,1373,(255,80,16),.78*u)
 elif b<32:
  u=(b-28)/4
  a=cam('s10_'+str(1+int(u*4)),1.15+.45*u,.465,.38,-4+6*u,shake=11*exp(-4*u))
  sparks(a,1+u);split=2
  if u>.75:ribbon(a,480,98,1.8,2,7)
 elif b<36:
  u=(b-32)/4
  a=dim(cam('s20_1',1.07+1.14*(1-u)**3,.50,.31+.17*eo(u),3*(1-u)),.90)
  glow(a,960,105,1352,(211,201,255),.10)
  dust(a,201,False,2)
  put(a,pic('c8'),960,480,1850+1040*u,1-u,u*18)
  bright=.57*exp(-12*u)
 elif b<40:
  u=(b-36)/4
  a=cam('s360_2',1.11+.52*u,.44-.067*u,.395-.053*u,-3+6*u)
  dust(a,141)
  swarm(a,17,u,.85,1,.69)
  bright=.44*ramp(u,.64,1)
 elif b<48:
  u=(b-40)/8
  a=cam('s700_4' if b<44 else 's700_6',1.11+.69*u,.5,.49-.14*u,3-7*u)
  swarm(a,44,u*3,1.42,0,1.05)
  dust(a,67)
  bright=.39*exp(-5*(b%4))
  if b>=47:butterfly(a,500+630*(b-47),540,350+4810*(b-47)**2,1.08+1.91*(b-47),36,2)
 elif b<52:
  u=(b-48)/4
  a=cam('s580_3',2.22+.34*u,.64,.345)
  v=cam('s590_4',2.26+.35*u,.412,.312)
  l=round(928+62*u)
  a[:,l:]=v[:,l:]
  line(a,l,0,l,960,scar,5)
  dust(a,90,False);split=1+9*ramp(u,.76,1)
 elif b<56:
  u=(b-52)/4
  a=cam('s470_10' if u<.43 else 's470_9',1.28+.41*exp(-6*u),.515,.464,2*sin(pi*u))
  broken(a,u)
  put(a,pic('c47'),960,480,1850+1620*u,.9,17*u)
  glow(a,960,480,1440,ivory,.56*u)
  bright=.3*exp(-11*u)+.73*ramp(u,.71,1)
 elif b<64:
  u=(b-56)/8
  a=cam('s380_1',1.09+1.07*(1-u)**2,.5-.009*u,.311+.171*eo(u),-6+8*eo(u))
  a=dim(a,.935)
  glow(a,1537,125,1350,(255,218,172),.20)
  dust(a,146)
  swarm(a,12,u*1.5,.68,1,.74)
  if u>.39:
   butterfly(a,2060-(u-.39)*2090,570-200*sin(u*5),80+223*(u-.39),u*6.5,15)
  bright=.51*exp(-14*u)+.81*ramp(u,.888,1)
 else:return finale(t)
 return finish(a,bright,fade,split,tint)


def scene(t):
 global T
 T=t
 if t<34.6:return main1(t)
 return main2(t)
def proof(tlist,name,w=480,cols=3):
 h=w//2
 out=Image.new('RGB',(cols*w,(h+16)*math.ceil(len(tlist)/cols)));d=ImageDraw.Draw(out)
 for j,t in enumerate(tlist):
  v=scene(t)
  x=j%cols*w;y=j//cols*(h+16)
  out.paste(Image.fromarray(cv.resize(v,(w,h),interpolation=cv.INTER_AREA)),(x,y))
  d.text((x,y+h),'%.2f'%t)
 out.save('work/'+name+'.jpg',quality=93)
if __name__=='__main__':
 if 'proof' in sys.argv:
  proof([.64,2.2,5.9,8.2,9.3,11.3,13.84,16.35,18.93,20.63,23.67,25.92,27.11,28.52,30.3,32.47,33.66,34.33],'part1')
 elif 'proof2' in sys.argv:
  proof([35.6,36.7,38.2,39.8,40.9,42.21,43.7,44.35,45.65,46.75,48.24,49.17,50.83,51.88,53.55],'part2')
  proof([54.9,55.82,56.65,57.62,58.7,59.45,60.38,61.56,62.8,63.6,64.98,65.92,67.23,68.66,70.84],'part3')
 else:
  fps=30
  first=int(sys.argv[1]);last=int(sys.argv[2])
  proc=subprocess.Popen([ff,'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x960','-r',str(fps),'-i','-','-vf','pad=1920:1080:0:60:black,scale=out_color_matrix=bt709,format=yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v','libx264','-preset','veryfast','-crf','14','-threads','8','-g','60','work/v%d.mp4'%first],stdin=subprocess.PIPE)
  start=time.time()
  for i in range(first,last):
   a=scene(i/fps)
   proc.stdin.write(memoryview(a))
   if i%120==0:print(i,round(time.time()-start,2),flush=True)
  proc.stdin.close()
  assert proc.wait()==0

