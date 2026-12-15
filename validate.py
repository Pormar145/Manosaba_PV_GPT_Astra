import subprocess,sys,os,cv2 as cv,numpy as np
from pathlib import Path
from lib import ff
path=Path('../Manosaba_PV.mp4')
print(path.resolve(),path.stat().st_size)
q=subprocess.run([ff,'-hide_banner','-i',str(path),'-map','0:v','-map','0:a','-af','ebur128=peak=true','-f','null','-'],capture_output=True,encoding='utf8',errors='replace',check=True)
Path('work/final.log').write_text(q.stderr,encoding='utf8')
print(q.stderr[:950],q.stderr[-610:])
v=cv.VideoCapture(str(path))
assert v.get(3)==1920 and v.get(4)==1080 and v.get(5)==30
frame=0
shots=[]
dark=[]
while True:
 ok,img=v.read()
 if not ok:break
 if frame in [5,94,182,281,389,504,625,712,818,976,1037,1038,1089,1202,1335,1403,1439,1476,1516,1612,1690,1739,1788,1856,1917,1981,2004,2076,2168,2229]:shots.append(cv.resize(img,(360,203),interpolation=cv.INTER_AREA))
 if img[80:-80:15,::15].mean()<3:dark.append(frame)
 frame+=1
print('Frames',frame,'black samples',dark[:60])
assert frame==2235
cv.imwrite('work/validation.jpg',np.vstack([np.hstack(shots[i:i+5]) for i in range(0,len(shots),5)]))

