"""Manosaba cover art. Run from Project: python -B cover.py"""
import cv2 as cv, numpy as np, random, math,sys,os
from math import sin,cos,pi,exp,sqrt
from PIL import Image, ImageDraw, ImageFilter,ImageFont, ImageCms
from pathlib import Path
cv.setNumThreads(5)
def sat(x):return np.clip(x,0,1)
def byte(x):return np.clip(x,0,255).astype(np.uint8)
def rgb(c):return np.asarray(c,np.float32)
def art(name):
 p=Path('art')/(name+'.png')
 return np.asarray(Image.open(p if p.exists() else p.with_suffix('.jpg')))
def blurred(m,k):
 if k<=.05:return m
 n=max(1,int(k/3.3))
 if n==1:return cv.GaussianBlur(m,(0,0),k)
 return cv.resize(cv.GaussianBlur(cv.resize(m,(m.shape[1]//n,m.shape[0]//n),interpolation=cv.INTER_AREA),(0,0),k/n),(m.shape[1],m.shape[0]),interpolation=cv.INTER_LINEAR)
def plus(a,b,strength=1):return cv.addWeighted(a,1,b,strength,0)
def shade(a,tone,mask):
 alpha=sat(mask)[:,:,None]
 return byte(a*(1-alpha)+rgb(tone)*alpha)
def shine(a,c,m):
 return byte(a+(1-a.astype('f')/255)*m[:,:,None]*rgb(c))
def trans(img,origin,target,m=1,angle=0,reflect=False):
 M=cv.getRotationMatrix2D(origin,-angle,m)
 if reflect:
  M[0,:]*=-1
  M[0,2]+=2*origin[0]
 M[:,2]+=np.array(target)-origin
 return cv.warpAffine(img,M*S,(W,H),flags=cv.INTER_CUBIC)
def spot(x,y,rx,ry=None):
 return np.exp(-((X-x)/rx)**2-((Y-y)/(ry or rx))**2)
def pt(x,y):return (int(round(x*S)),int(round(y*S)))
def line(l,coords,c,w=1,close=False):
 cv.polylines(l,[np.rint(np.array(coords)*S).astype('i')],close,c,max(1,round(w*S)),cv.LINE_AA)
def area(l,coords,c):cv.fillPoly(l,[np.rint(np.array(coords)*S).astype('i')],c,cv.LINE_AA)
def disc(l,x,y,r,c,w=-1):
 cv.circle(l,pt(x,y),max(1,round(r*S)),c,max(1,round(w*S)) if w>0 else -1,cv.LINE_AA)
def curve(c,count=80):
 t=np.linspace(0,1,count)[:,None];v=1-t
 return (v**3*c[0]+3*t*v**2*c[1]+3*v*t**2*c[2]+t**3*c[3])
def path(c):
 return np.vstack([curve(c[i:i+4]) for i in range(0,len(c)-1,3)])
def empty():return np.zeros((H,W,3),'uint8')
def back():
 ref=art('m13_1')
 a=trans(ref,(ref.shape[1]*.5,ref.shape[0]*.46),(960,h*.465),h*1.25/ref.shape[0])
 a=blurred(a,S*2.2)
 mid=np.abs(X-960)/960
 lum=cv.cvtColor(a,cv.COLOR_RGB2GRAY).astype('f')/255
 mul=(.15+.92*mid**1.7)[:, :,None]
 a=byte(a*mul*rgb([.83,.73,.86])+rgb([6,2,14]))
 a=shade(a,(10,4,20),spot(960,h*.49,408,h*.49)*.89)
 a=shine(a,(30,64,154),spot(367,313,525,496)*.75)
 a=shine(a,(199,6,35),spot(1578,411,550,584)*.68)
 a=shine(a,(60,155,241),spot(181,217,330,283)*.61)
 a=shine(a,(255,45,55),spot(1820,228,290,455)*.59)
 a=shine(a,(110,11,34),spot(942,h*.61,440,350)*.47)
 a=shade(a,(5,2,14),sat((Y/h-.60)*2.2)*.67)
 return a
def clock(a):
 l=empty()
 x=960;y=h*.523
 r=h*.474
 def cir(R,c,w=1.0):disc(l,x,y,R*r,c,w)
 def pol(k,R):return (x+r*R*sin(k),y-r*R*cos(k))
 def band(k,R,c,len1,w):
  aa=np.linspace(k-len1,k+len1,60)
  line(l,[pol(t,R) for t in aa],c,w)
 pale=(224,177,111);dark=(108,63,45);ruby=(112,5,20)
 for R,col,w in [(1.035,dark,1),(1,pale,1.7),(.99,dark,1),(.952,ruby,2),(.891,dark,1.4),(.869,pale,1.2),(.84,dark,1),(.78,ruby,1.4),(.73,dark,1.3),(.616,dark,1.1),(.58,ruby,2),(.478,dark,1),(.411,ruby,1)]:
  cir(R,col,w)
 for i in range(13*20):
  k=i*(2*pi/260)
  big=i%5==0
  line(l,[pol(k,.9),pol(k,.941 if big else .922)],pale if big else dark,2 if big else 1)
 for j in range(13):
  k=j*(2*pi/13)
  line(l,[pol(k,.812),pol(k+10*pi/13,.812)],(130,17,24),1.5)
  line(l,[pol(k,.635),pol(k+8*pi/13,.635)],(96,53,28),1)
  line(l,[pol(k,.73),pol(k,.882)],dark,2)
  band(k,.991,pale,.185,2)
  band(k,.847,dark,.154,2)
  for R,z in ((.8,.044),(.97,.023)):
   P=[pol(k-z*.53,R),pol(k,R+z),pol(k+z*.53,R),pol(k,R-z)]
   line(l,P,pale,1.7,True)
   disc(l,*pol(k,R),z*r*.26,(192,27,23))
  disc(l,*pol(k,.8),r*.055,dark,1.3)
  disc(l,*pol(k,.8),r*.065,dark,1)
  for t in (-1,1):
   disc(l,*pol(k+.15*t,.97),2.8,pale)
   line(l,[pol(k+.034*t,.97),pol(k+.142*t,.97)],dark,1)
   line(l,[pol(k+.074*t,.795),pol(k+.205*t,.795)],dark,1)
  # six-pointed filigree facets
  q=k+pi/13
  line(l,[pol(q,.765),pol(q-.021,.808),pol(q,.849),pol(q+.021,.808)],ruby,1,True)
  disc(l,*pol(q,.809),3.5,pale)
 l=byte(l*(.18+.54*sat(((X-960)/490)**2+((Y-y)/(.44*h))**2))[:,:,None])
 a=plus(a,blurred(l,6*S),.45)
 return plus(a,l,.95)
def character(a,side,scale,tx,ty,angle):
 ema=side<0
 origin=(962,480) if ema else (447,553)
 cut=trans(art('c194' if ema else 'c35'),origin,(tx,ty),scale,angle)
 m=cut[:,:,3]
 g=m.astype('f')/255
 body=cut[:,:,:3]
 cold=(134,202,255) if ema else (255,66,62)
 spread=sat((side*(X-tx)/325+.26))
 rim=blurred(m,S*6)/255.0
 rim=byte(255*rim).astype('f')/255
 a=shade(a,(5,1,9),blurred(m,S*27).astype('f')/255*.85)
 a=shine(a,cold,sat(rim*1.09)*(.20+.48*spread))
 brd=sat(1-rim)*g
 body=byte((body.astype('f')-85)*1.06+rgb((86,85,91) if ema else (89,81,86)))
 body=shine(body,cold,brd*(.37+1.45*spread))
 body=shine(body,cold,spot(tx+side*240,ty-199,245,300)*.28)
 body=shine(body,(255,8,33),spot(tx,ty+1,181,51)*.12)
 body=shade(body,(11,2,19),sat((Y/h-.69)*2.6)**2*.59)
 return shade(a,body,g)
def glint(l,x,y,r,c,rot=0,aspect=1):
 for s in range(4):
  v=rot+s*math.pi*.5
  for k in [1,0.46]:
   a=r*k*(aspect if s%2==0 else 1)
   w=r*k*.066
   area(l,[(x+w*sin(v),y-w*cos(v)),(x+a*cos(v),y+a*sin(v)),(x-w*sin(v),y+w*cos(v))],c)
 disc(l,x,y,r*.067,c)
def moth(a,x,y,r):
 l=empty()
 # the butterfly is drawn as two pairs of curved, veined, translucent wings
 for d in [-1,1]:
  def pos(p):
   u,v=np.array(p,dtype='f').T
   u=u*d*(.87 if d<0 else 1)+v*.085
   v=v+u*.19
   return np.array([x+u*r,y+v*r]).T
  def ink(p,c,w=1):
   line(l,pos(path(p)),c,w)
  bottom=[(0,.01),(.43,-.24),(.70,.05),(.62,.22),(.60,.29),(.52,.28),(.50,.36),(.47,.5),(.36,.39),(.34,.48),(.32,.57),(.22,.48),(.19,.51),(.13,.57),(.18,.73),(.23,.82),(-.03,.57),(.09,.31),(0,.01)]
  top=[(0,0),(.21,-.64),(.67,-.49),(1,-.83),(.97,-.66),(.97,-.46),(.89,-.39),(.84,-.35),(.87,-.28),(.80,-.25),(.73,-.22),(.79,-.15),(.69,-.11),(.63,-.09),(.66,-.03),(.56,0),(.47,.03),(.41,.12),(.34,.12),(.23,.13),(.11,.07),(0,0)]
  for curvepath in [bottom,top]:
   area(l,pos(path(curvepath)),(91,1,18))
   pp=pos(path(curvepath)*np.array([.915,.87]))
   area(l,pp,(242,8,48))
   line(l,pos(path(curvepath)),(255,79,70),1)
  for p1,p2,p3 in [((.24,-.34),(.72,-.26),(.93,-.66)),((.36,-.29),(.67,-.14),(.82,-.31)),((.13,.04),(.47,-.16),(.79,-.23)),((.17,.05),(.45,-.06),(.7,-.13)),((.22,.11),(.44,-.01),(.6,-.02)),((.16,-.11),(.32,.14),(.49,.38)),((.19,.03),(.21,.18),(.33,.45)),((.15,.13),(.14,.41),(.23,.56)),((.01,.0),(.4,.06),(.58,.21)),((.42,-.50),(.61,-.36),(.84,-.53))]:
   ink([(0,0),p1,p2,p3],(100,1,12),1.9)
  for j,(u,v,z) in enumerate([(.91,-.57,2),(.88,-.5,1.6),(.83,-.42,1.5),(.82,-.34,1.3),(.72,-.215,2),(.56,.18,1.6),(.45,.28,2),(.31,.39,1.5),(.24,.44,1.5)]):
   disc(l,*pos((u,v)),z,(255,187,125))
  ink([(0,-.017),(-.02,-.102),(.06,-.21),(.105,-.24)],(251,176,96),1)
 line(l,[(x-2,y-6),(x+2,y+25)],(52,0,8),5)
 a=shine(a,(235,6,19),spot(x,y,103,75)*.58)
 a=plus(a,blurred(l,8*S),.45)
 return shade(a,l,np.max(l,axis=2).astype('f')/100)
def thread(a,pts,width,defocus=0,fade=1):
 q=path(pts)
 l=empty()
 for dw,off,c in [(width*1.42,1.2,(56,0,19)),(width*1.14,.6,(172,1,28)),(width*.74,-.25,(235,1,46)),(width*.23,-width*.4,(255,63,49))]:
  line(l,q+[0,off],c,dw)
 if defocus:l=blurred(l,S*defocus)
 a=plus(a,blurred(l,S*(defocus+7)),.52*fade)
 a=shade(a,l,sat(l[:,:,0].astype('f')/125)*fade)
 return a
def front(a):
 k=h/1080
 def silk(c,w,f=0,op=1):
  nonlocal a
  a=thread(a,[(x,y*k) for x,y in c],w,f,op)
 silk([(-80,656),(298,1053),(842,782),(1070,841),(1331,863),(1610,1190),(2000,1024)],2,0,.70)
 silk([(-80,805),(358,1071),(681,967),(917,858),(1255,757),(1547,747),(2010,1073)],6.2,.42,1)
 silk([(-68,810),(391,1130),(810,866),(917,858),(1500,823),(1482,791),(1992,658)],1.8,0,.53)
 silk([(-120,980),(532,1316),(935,722),(1301,921),(1384,968),(1740,1121),(2120,820)],9,5,.61)
 return a
def glass(a):
 bg=art('m13_1')
 tex=trans(bg,(bg.shape[1]*.5,bg.shape[0]*.372),(960,h*.39),.60*h/bg.shape[0])
 tex=blurred(tex,1.9*S)
 tex=byte(tex*(spot(960,h*.23,334,h*.19)*.38+spot(960,h*.82,465,h*.24)*.36)[:,:,None])
 return plus(a,tex,.87)
def emblems(a):
 im=art('l5')[661:1314,0:1263,3]
 w=805 if h==1080 else 830
 py=h*.531
 m=trans(im,(625,330),(960,py),w/1250)
 s=spot(960,py,444,252)
 a=shade(a,(6,0,12),.87*s)
 a=shade(a,(9,1,11),sat(blurred(m,S*16).astype('f')/104)*.98)
 a=shine(a,(237,32,35),blurred(m,9*S).astype('f')/255*.47)
 m=m.astype('f')/255
 v=(Y-py)*1250/w
 u=(X-960)*1250/w
 deco=(np.abs(v)>272)|((abs(u)>528)&(v>-20))
 a=shade(a,(63,6,19),np.roll(m,round(4*S),0))
 a=shade(a,(195,93,60),np.roll(m,round(1.5*S),0))
 ivory=rgb([255,251,239])
 grad=sat(np.sin((u*.45+v)*.016)*.38+.40)
 col=ivory-rgb([3,25,31])*grad[:,:,None]
 col=col-rgb([6,49,108])*(deco*(.54+.45*grad))[:,:,None]
 a=shade(a,col,m)
 l=empty()
 for dx,dy,R in [(0,-309,16),(0,314,18),(-585,15,28),(586,15,20),(-169,-276,17),(278,70,8)]:
  x,y=960+dx*w/1250,py+dy*w/1250
  glint(l,x,y,R,(240,188,158),-.24,1.23)
  disc(l,x,y,R*.07,(255,250,222))
 return plus(plus(a,blurred(l,8*S),2.2),l,1)

def fragments(a):
 # cut small refracted planes from the illustration and bevel the edges
 seeds=random.Random(921)
 org=a.copy()
 l=empty()
 shards=[(52,66,245,-42,3.7), (180,93,80,-32,.15),(79,167,46,-18,.5),
 (585,36,71,36,.3),(765,122,32,-30,.4),(798,173,14,-56,0),
 (1137,51,92,-64,1.6),(1112,180,43,51,0),
 (1589,57,112,22,.4),(1698,92,44,48,.3),(1928,198,320,64,4.2),
 (1836,365,89,77,.3),(1820,424,32,68,0),(1869,583,46,114,.5),(1924,634,115,145,1.2),
 (1410,830,74,115,.5),(1487,944,43,134,0),(1256,1023,125,149,1.7),
 (1150,951,29,159,0),(1006,1024,26,81,.4),(1090,909,13,127,0),
 (1910,1003,408,-59,5),(1780,869,90,150,.7),(1776,921,24,136,.3),
 (468,966,89,39,.15),(497,1001,36,30,0),(481,775,47,60,.2),
 (715,921,48,56,.4),(787,1016,74,24,1.1),(257,902,69,30,.3),
 (45,1021,420,34,6),(92,919,70,6,.3), (36,633,146,64,1.7),
 (20,459,40,82,.2),(445,222,26,125,.25)]
 for j,(cx,cy,length,deg,f) in enumerate(shards):
  x,y=pt(cx,h*cy/1080)
  L=length*S
  R=round(L*.72+f*3*S+5)
  x0,y0=max(x-R,0),max(y-R,0)
  x1,y1=min(x+R,W),min(y+R,H)
  crop=a[y0:y1,x0:x1]
  if not crop.size: continue
  g=math.radians(deg)
  u=np.array([cos(g),sin(g)])*L;v=np.array([-sin(g),cos(g)])*L*seeds.uniform(.14,.38)
  xy=np.array([x-x0,y-y0])
  p1,p2,p3,p4=[np.rint(xy+i*u+j*v).astype('i') for i,j in [(seeds.uniform(-.52,-.37),-.5),(.54,-.18),(.03,.5),(-.52,.18)]]
  shape=np.array([p1,p2,p3,p4])
  alpha=np.zeros_like(crop[:,:,0])
  cv.fillConvexPoly(alpha,shape,255,cv.LINE_AA)
  M=cv.getRotationMatrix2D((float(x),float(y)),seeds.uniform(-40,80),1.25)
  M[:,2]-=[x0+seeds.uniform(-.8,.8)*L,y0+seeds.uniform(-1.3,1.3)*L]
  tex=cv.warpAffine(org,M,(x1-x0,y1-y0),borderMode=cv.BORDER_REFLECT)
  base=(36,95,172) if cx<960 else (180,25,69)
  top=(185,224,255) if cx<960 else (255,177,158)
  tex=byte(tex*.57+rgb(base)*.53)
  z=byte(tex*.78+rgb(top)*.17)
  cv.fillConvexPoly(z,np.array([p1,p2,p4]),(42,15,50),cv.LINE_AA)
  cv.fillConvexPoly(z,np.array([p1,p1+np.int32(v*.16),p2]),top,cv.LINE_AA)
  tex=cv.addWeighted(tex,.54,z,.46,0)
  yy,xx=np.ogrid[:crop.shape[0],:crop.shape[1]]
  spec=np.exp(-(((xx-xy[0])*cos(g+.6)+(yy-xy[1])*sin(g+.6))/L+.12)**2/.008)
  tex=shine(tex,top,spec*.72)
  cv.polylines(tex,[shape],True,top,max(1,round(1.35*S)),cv.LINE_AA)
  cv.line(tex,p2,p4,(255,233,182),max(1,round(S*.85)),cv.LINE_AA)
  cv.line(tex,p2,p3,(255,240,226),max(1,round(S*2)),cv.LINE_AA)
  fx=f*S
  k=alpha.astype('f')/255
  if fx>.5:
   tex=byte(blurred(tex*k[:,:,None],fx)/(blurred(k,fx)[:,:,None]+1.e-5))
   k=blurred(k,fx)
  crop[:]=shade(crop,tex,k*(.82 if f<1 else .75))
  if j in [1,7,8,13,17,23,26,28]:
   glint(l,(p2[0]+x0)/S,(p2[1]+y0)/S,10.5,top,-.35)
 return plus(plus(a,l,.8),blurred(l,S*8),2)
def air(a):
 r=random.Random(603)
 m=empty()
 for i in range(475):
  x=r.uniform(0,1920)
  y=r.uniform(0,h)
  v=y/h
  if 590<x<1330 and .32<v<.73:continue
  if .29<v<.63 and (85<x<550 or 1370<x<1800):continue
  c=r.choice([(250,150,73),(251,234,176),(231,31,18),(254,98,28),(231,63,75)]) if x>625 else r.choice([(104,193,250),(173,229,254),(255,186,137)])
  strength=r.uniform(.23,.95)
  c=tuple(int(x*strength) for x in c)
  k=r.random()**4.8
  R=.3+k*2.2
  if r.random()<.04:glint(m,x,y,4+6*k,c,-.25,1)
  elif i%4==0:line(m,[(x,y),(x+r.uniform(-4,1)*R,y+R*1.5)],c,R*.72)
  else:disc(m,x,y,R*.89,c)
 a=plus(plus(a,blurred(m,3*S),.86),m,.86)
 l=empty()
 for i in range(135):
  x=r.uniform(0,1920);y=r.uniform(0,h)
  if .14<h**-1*y<.72: continue
  c=r.choice([(251,113,77),(220,40,44),(215,128,41)]) if x>700 else (113,187,252)
  disc(l,x,y,r.uniform(1,6),c)
 a=plus(a,blurred(l,5*S),.47)
 # edge lights and a low red haze over the flying threads
 a=shine(a,(56,151,254),spot(49,102,276,200)*.39)
 a=shine(a,(251,21,9),spot(1861,115,249,280)*.46)
 a=shine(a,(255,34,28),spot(1336,h*.89,476,138)*.14)
 a=shine(a,(255,40,26),spot(1816,h*.94,153,227)*.25)
 a=shine(a,(54,104,232),spot(90,h*.77,245,237)*.29)
 a=shine(a,(250,15,16),spot(987,h*.79,180,131)*.17)
 return a

def finish(a):
 m=((X-960)/1210)**2+((Y-h*.45)/(h*.79))**2
 a=byte(a*(1-.40*m*m)[:,:,None])
 a=plus(a,blurred(cv.subtract(a,(177,177,177)),S*13),.18)
 a=cv.addWeighted(a,1.23,blurred(a,.86*S),-.23,0)
 grain=np.random.default_rng(13).normal(0,1.45,(H,W)).astype("f")
 a=byte(a.astype("f")+grain[:,:,None])
 return a
def draw(height,quality):
 global S,W,H,h,X,Y
 S=quality;h=height
 W,H=pt(1920,h);X=np.arange(W,dtype='f')[None,:]/S;Y=np.arange(H,dtype='f')[:,None]/S
 a=clock(glass(back()))
 tall=h==1200
 a=character(a,-1,1.17 if tall else 1.097,336,h*.43,2.75)
 a=character(a, 1,1.23 if tall else 1.14,1585,h*.430,2)
 behind=a.copy()
 a=front(a)
 # the thread slips through the hand
 hold=spot(578,880*h/1080,55,43)*2
 a=shade(a,behind,hold)
 a=air(fragments(a))
 a=emblems(a)
 a=moth(a,960,h*.247,90)
 a=finish(a)
 im=Image.fromarray(a)
 if S==2:
  profile=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
  name='../Manosaba_PV_Cover_16x'+('9' if h==1080 else '10')+'.jpg'
  im.save(name,quality=97,optimize=True,subsampling=0,icc_profile=profile)
  with Image.open(name) as jpg:
   jpg.load()
   print(name,jpg.size,Path(name).stat().st_size,flush=True)
   im=jpg.resize((1440,round(h*.75)),Image.Resampling.LANCZOS)
 im.save('work/cov'+str(h)+'.jpg',quality=96,subsampling=0)
if __name__=='__main__':
 if len(sys.argv)>1:draw(int(sys.argv[1]),float(sys.argv[2]))
 else:
  for v in (1080,1200):draw(v,2)

