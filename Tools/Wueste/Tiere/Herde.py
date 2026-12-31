"""Sandlaeufer and Sandfuchs, the desert forms of the runner and the fox of the forest. Same bone names, so GroveWaldtiere.cpp moves them.
blender -b --factory-startup -P Tools/Wueste/Tiere/Herde.py -- form=Sand | form=Sandfuchs [bilder=<folder>] [schnell] -> Art/Wuestentiere/<form>"""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Anpassen import run
R=lambda a,b: ('rgb(%s)'%a,'rgb(%s)'%b)
if 'form=Sand' in sys.argv:
    run('Laufvogel',("ROOT/'Art/Laufvogel'","ROOT/'Art/Wuestentiere'"),("F_=dict(","F_=dict(\n Sand=dict(leg=1.34,neck=1.26,thick=.86,body=.88,head=.94,tail=(6,96),mane=(26,560),ear=1.7,band=1,pal=((222,180,122),(252,234,202),(178,116,80),(58,36,28),(74,36,26),(232,126,52),(168,72,40),(150,104,86))),"),("dict(Flamme=(120,62,24)","dict(Sand=(206,120,34),Flamme=(120,62,24)"))
else:
    run('Kleintier',("ROOT/'Art/Kleintier'","ROOT/'Art/Wuestentiere'"),("EL=30; PLUMES=1; PL=112","EL=39; PLUMES=1; PL=92"),R('66,60,86','204,152,94'),R('98,92,120','232,190,134'),R('172,166,186','252,238,214'),R('70,86,104','176,112,64'),R('150,206,176','250,196,118'),R('74,66,96','200,146,92'),R('214,232,190','255,232,180'),R('60,150,128','196,84,34'),R('186,255,196','255,214,120'),R('26,30,48','60,26,20'))
