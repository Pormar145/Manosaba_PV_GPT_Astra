"""Run from the Project directory. All graphics and sound are rendered locally."""
from pathlib import Path
import subprocess,os,sys
os.chdir(Path(__file__).resolve().parent)
for a in [['mix.py'],['film.py','0','1038'],['film.py','1038','2235'],['assemble.py'],['validate.py']]:
 subprocess.run([sys.executable,*a],check=True)

