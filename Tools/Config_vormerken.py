"""Stages Config/DefaultEngine.ini without the local Android section, which holds a token. Run from the project folder, then commit as usual."""
import subprocess, re
from pathlib import Path
s=Path('Config/DefaultEngine.ini').read_text(encoding='utf8')
s=re.sub(r'\n\[/Script/AndroidFileServerEditor\.AndroidFileServerRuntimeSettings\][^\[]*(?=\[|\Z)','\n',s)
assert 'Token' not in s and 'AndroidFileServer' not in s
h=subprocess.run(['git','hash-object','-w','--stdin'],input=s.encode(),capture_output=True,check=True).stdout.decode().strip()
subprocess.run(['git','update-index','--cacheinfo','100644,%s,Config/DefaultEngine.ini'%h],check=True); print('staged without token')
