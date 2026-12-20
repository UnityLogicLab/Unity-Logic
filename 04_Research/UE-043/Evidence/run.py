from pathlib import Path
import subprocess,sys,shutil
root=Path(__file__).resolve().parent
out=root/'verification'
out.mkdir(exist_ok=True)
for script in ['experiment.py','memory.py','check.py']:
 shutil.copy(root/script,out/script)
 subprocess.run([sys.executable,script],cwd=out,check=True)
for f in sorted((root/'data').glob('*.csv')):
 if f.read_bytes()!=(out/f.name).read_bytes(): raise ValueError(f.name)
 print(f.name,'OK')
