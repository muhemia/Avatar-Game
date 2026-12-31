"""Gleicht die oeffentliche GitHub-Kopie mit dem letzten Commit dieses Projekts ab.

  git clone https://github.com/muhemia/Avatar-Game.git <Ziel>
  python Tools/GitHub.py <Ziel>          # abgleichen und pruefen, danach dort von Hand committen und pushen

Weggelassen wird, was nicht oeffentlich sein darf (MetaHuman, Epic-Figuren, ungeklaerte Klaenge).
Benutzerpfade werden gleich lang ersetzt, damit uasset und fbx gueltig bleiben.
"""
import re, subprocess, sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
ziel = Path(sys.argv[1]).resolve()
assert (ziel / '.git').exists() and ziel != root
name = Path.home().name.encode()
ersatz = (b'spiel' * 9)[:len(name)]
u16 = lambda b: b.decode().encode('utf-16-le')
PFADE = [(re.compile(re.escape(e(b'Users')) + b'(' + t + b')' + re.escape(e(name)), re.I), e)
         for e, t in ((bytes, rb'[\\/]{1,2}'), (u16, rb'(?:[\\/]\x00){1,2}'))]
WEG = ('Content/Characters/Mannequins/', 'Content/Wayfarer/', 'Content/Sounds/', 'Art/Wayfarer/', 'Art/AshenNeu/', 'Art/Helden/')
# Der alte Ashen auf MakeHuman-Basis bleibt, die Fassungen mit MetaHuman-Koerper nicht.
NUR_GITHUB = ('.gitattributes', 'README.md', 'Documentation/Bilder/', 'Documentation/Lizenzen/', 'Documentation/Quellen_Wald.md')


def git(ort, *a):
    return subprocess.run(['git', '-C', str(ort), *a], capture_output=True, check=True).stdout


def liste(ort, stand='HEAD'):
    z = git(ort, 'ls-tree', '-r', '-z', stand).decode('utf8').split('\0')
    return {p: i.split()[2] for i, p in (x.split('\t', 1) for x in z if x)}


def neutral(b):
    for r, e in PFADE:
        b = r.sub(lambda m: e(b'Users') + m.group(1) + e(ersatz), b)
    return b


alt_stand = sys.argv[2] if len(sys.argv) > 2 else None   # Stand, aus dem die Kopie zuletzt entstand
neu, da = liste(root), liste(ziel)
alt = liste(root, alt_stand) if alt_stand else {}
aus = lambda p: p.startswith(WEG) or (p in alt and p not in da) or (p.startswith('Content/Characters/Ashen/') and p not in da)

kopiert = entfernt = 0
for p, blob in neu.items():
    if aus(p) or p in NUR_GITHUB:
        continue
    if p in da and alt.get(p) == blob:
        continue                       # seit dem letzten Abgleich unveraendert
    b = git(root, 'cat-file', 'blob', blob)
    if p.endswith('.blend') and b[:4] == b'\x28\xb5\x2f\xfd':
        sys.exit(f'{p}: gepackte Blender-Datei, bitte zuerst ungepackt speichern und Pfade pruefen')
    if b'\0' not in b[:4000] and b'\r\n' not in b:
        b = b.replace(b'\n', b'\r\n')  # wie im Arbeitsordner unter Windows
    f = ziel / p
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(neutral(b))
    kopiert += 1
for p in da:
    if p not in neu and not p.startswith(NUR_GITHUB):
        (ziel / p).unlink(missing_ok=True)
        entfernt += 1
print('kopiert', kopiert, 'entfernt', entfernt)

# Pruefung aller Dateien, die jetzt in der Kopie liegen
ini = (root / 'Config/DefaultEngine.ini').read_bytes()
geheim = [m for m in re.findall(rb'(?:Token|Secret|ApiKey|Password)\w*=(\S{8,})', ini, re.I)]
mail = git(root, 'config', 'user.email').strip()
such = [x for g in geheim + [mail] if g for x in (g, u16(g))]
muster = re.compile(rb'gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{30,}|sk-[A-Za-z0-9_-]{30,}|AKIA[A-Z0-9]{16}|-----BEGIN [A-Z ]*PRIVATE KEY')
fund, gross = [], []
for f in ziel.rglob('*'):
    if '.git' in f.relative_to(ziel).parts or not f.is_file():
        continue
    b = f.read_bytes(); q = f.relative_to(ziel).as_posix()
    if any(s in b for s in such) or muster.search(b): fund.append(('GEHEIM', q))
    if any(r.search(b) for r, _ in PFADE): fund.append(('PFAD', q))
    if len(b) > 95e6: gross.append(q)
print('geprueft, Geheimnisse bekannt:', len(geheim), '| Funde:', fund or 'keine', '| zu gross:', gross or 'keine')
sys.exit(bool(fund or gross))
