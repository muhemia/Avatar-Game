"""Runs an animal script of the forest with a list of exact changes, so that skeleton, hit volumes and export stay in one place."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[3]; T=root/'Tools/Tiere'; sys.path.insert(0,str(T))
def run(name,*changes):
    s=(T/(name+'.py')).read_text(encoding='utf8')
    for a,b in changes: assert a in s,(name,a[:70]); s=s.replace(a,b)
    exec(compile(s,name,'exec'),dict(__file__=str(T/(name+'.py')),__name__='wueste'))
