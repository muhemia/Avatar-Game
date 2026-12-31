"""Imports Sahir, Dornpanzer and Glutgeier with their materials. Tools/Wueste/Unreal.ps1 Import [-Extra '-nur=sahir']
Uses the importers of the forest animals with other folders and colours."""
import unreal as u
from pathlib import Path
root=Path(__file__).resolve().parents[2]; cl=u.SystemLibrary.get_command_line().lower()
def run(path,*changes):
    s=(root/path).read_text(encoding='utf8')
    for a,b in changes: assert a in s,(path,a[:70]); s=s.replace(a,b)
    exec(compile(s,path,'exec'),dict(__file__=str(root/path),__name__='wueste'))
want=lambda n: '-nur=' not in cl or '-nur='+n in cl
if want('sahir'):
    run('Tools/Velis/Import.py',("assert root.name in ('Mondhain_V1_ClaudeKopie','Mondhain_V1_Berge') and '-velisimport' in u.SystemLibrary.get_command_line().lower()","pass"),("'/Game/Characters/Velis'","'/Game/Characters/Sahir'"),("'Art/Velis'","'Art/Sahir'"),("SK_Velis","SK_Sahir"),
     ("g.v(.10,.11,.26)","g.v(.16,.10,.04)"),("g.v(.60,.50,.56)","g.v(.115,.070,.045)"),("g.v(.72,1.05,1.1)","g.v(1.1,.92,.70)"),("g.v(1.15,.72,1.35)","g.v(1.25,.62,.40)"),("g.v(.018,.015,.024)","g.v(.030,.020,.014)"))
if want('laufvogel_sand') or want('kleintier_sandfuchs'):
    run('Tools/Tiere/Import.py',("assert root.name in ('Mondhain_V1_ClaudeKopie','Mondhain_V1_Wald','Mondhain_V1_Berge') and '-tiereimport' in cl","pass"),("D='/Game/Characters/'+art; src=root/'Art'/art/form;","D='/Game/Characters/Wuestentiere'; src=root/'Art/Wuestentiere'/form;"),("first=form in('Flamme','Hase')","first=True"),("form=='Fuchs'","form=='Sandfuchs'"),
     ("ALLE=[('Keiler',keiler),('Vogel',vogel)]","ALLE=[('Laufvogel_Sand',lambda:waldtier('Laufvogel','Sand',True,True)),('Kleintier_Sandfuchs',lambda:waldtier('Kleintier','Sandfuchs',False,True))]; ALT=[('Keiler',keiler),('Vogel',vogel)]"))
if want('dornpanzer') or want('glutgeier'):
    run('Tools/Tiere/Import.py',("assert root.name in ('Mondhain_V1_ClaudeKopie','Mondhain_V1_Wald','Mondhain_V1_Berge') and '-tiereimport' in cl","pass"),("'/Game/Characters/Keiler'","'/Game/Characters/Dornpanzer'"),("'Art/Keiler'","'Art/Dornpanzer'"),("'/Game/Characters/Vogel'","'/Game/Characters/Glutgeier'"),("'Art/Vogel'","'Art/Glutgeier'"),("ALLE=[('Keiler',keiler),('Vogel',vogel)]","ALLE=[('Dornpanzer',keiler),('Glutgeier',vogel)]; ALT=[]"),("g.v(.02,.10,.11)","g.v(.10,.05,.02)"))
