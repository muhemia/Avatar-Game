"""Imports Glutmaehne and Kronengnu with their materials. Tools/Wueste/Unreal.ps1 Wildimport [-Extra '-stoffe -nur=kronengnu']
Uses the importer of the mountain animals with the folder Art/Wueste/Tiere."""
from pathlib import Path
root=Path(__file__).resolve().parents[2]; p=root/'Tools/Berge/Tierimport.py'; s=p.read_text(encoding='utf8').replace('s.index("for name,make in((")','s.index("ALLE=[")'); a="SRC=root/'Art/Berge/Tiere'"; assert a in s
exec(compile(s.replace(a,"SRC=root/'Art/Wueste/Tiere'"),str(p),'exec'),dict(__file__=str(p),__name__='wueste'))
