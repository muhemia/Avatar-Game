import subprocess,re,sys,pathlib,shutil,tempfile
root=pathlib.Path('.').resolve(); up=pathlib.Path.home()/'Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealPak.exe'
m=re.search(r'SecurityToken=(\S+)',(root/'Config/DefaultEngine.ini').read_text()); tok=m.group(1).encode() if m else None; print('Token vorhanden:',bool(tok))
out=pathlib.Path(sys.argv[1]); shutil.rmtree(out,ignore_errors=True); out.mkdir(parents=True)
for pak in (root/sys.argv[2]).rglob('*.pak'): subprocess.run([str(up),str(pak),'-Extract',str(out/pak.stem),'-Filter=*.ini'],capture_output=True)
files=[f for f in out.rglob('*') if f.is_file()]; print('ini Dateien',len(files)); hits=[f.name for f in files if tok and (tok in f.read_bytes() or tok.decode().encode('utf-16-le') in f.read_bytes())]
hits+=[f.name for f in (root/sys.argv[2]).rglob('*') if f.is_file() and f.stat().st_size<4e8 and tok and tok in f.read_bytes()]
print('Token gefunden in:',hits)
