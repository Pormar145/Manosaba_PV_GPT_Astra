from lib import *
import subprocess
Path('work/join.txt').write_text("file 'v0.mp4'\nfile 'v1038.mp4'\n",encoding='ascii')
subprocess.run([ff,'-v','warning','-y','-f','concat','-safe','0','-i','work/join.txt','-i','work/mix.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','320k','-ar','48000','-movflags','+faststart','-metadata','title=魔法少女的魔女审判  |  这一票，你投给谁？','-metadata','comment=Unofficial fan-made promotional film','../Manosaba_PV.mp4'],check=True)

