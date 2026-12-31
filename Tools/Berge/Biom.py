"""Writes the row of the mountains in Source/SpielPrototyp/GroveBiom.cpp from the layout: lessons, blossom, curve of the first path. Plain Python, after every change of the first stage in Plan.py."""
import sys,re; sys.path.insert(0,str(__import__('pathlib').Path(__file__).parent))
from Plan import *
D=[p[1] for p in ROUTES['Ga'].parts if p[0]=='deck']; N=NEEDLES[next(p[1] for p in ROUTES['Ga'].parts if p[0]=='climb')]; V_=[p for n,p in VINES.items() if n.startswith('Ga')][0]
def at(n,back=None,fwd=None):
    """Point and direction on a deck, measured from its end or its start."""
    c,w=deck(n); i=len(c)-1-int(back/25) if back is not None else int(fwd/25); i=min(max(i,1),len(c)-2); v=c[i+1]-c[i-1]; return c[i],math.degrees(math.atan2(v[1],v[0]))
P=lambda p,dz=0: '{%.0f,%.0f,%.0f}'%(p[0],p[1],p[2]+dz)
def les(key,text,more,praise,stand,goal=None): p,y=stand; return '        {TEXT("%s"),TEXT("%s"),TEXT("%s"),TEXT("%s"),%s,%.0f,%s},'%(key,text,more,praise,P(p),y,goal or '{}')
S=np.array([*START,ground(*START)]); a0=deck(D[0])[0][0]; foot=(a0+(a0-deck(D[0])[0][6])*A(1,1,0)*2); foot[2]=ground(*foot[:2]); sy=math.degrees(math.atan2(a0[1]-S[1],a0[0]-S[0])); top=(np.array([N[0],N[1],N[3]]),at(D[4],fwd=200)[1]); bl=at(D[4],fwd=1350)[0]; g=gate('Ga1_Tor'); E=lambda n: deck(n)[0][-1]; B=lambda n: deck(n)[0][0]
L=[les('Maus','Sieh dich um','Dort oben auf dem Gipfel endet der Pfad','Gut',(S,sy)),
 les('W + Shift','Lauf die Felsrippe hinauf','Shift gedrückt halten, mit der Maus lenken','Schnell wie der Bergwind',(foot,at(D[0],fwd=100)[1]),P(at(D[0],fwd=1100)[0],80)),
 les('C','Rutsch unter dem Felsbogen durch','Im vollen Lauf kurz vor dem Bogen antippen','Sauber durch',at(D[0],fwd=500),P((g[0],g[1],g[3]),70)),
 les('Leertaste','Spring zwischen den goldenen Kristallen ab','Shift halten. In der Luft geht ein zweiter Sprung','Guter Sprung',at(D[0],back=700),P(at(D[1],fwd=100)[0],80)),
 les('Leertaste, dann W + Shift','Lauf an der Felswand entlang','An der Kante abspringen und nah an der Wand bleiben','Die Wand trägt dich',at(D[1],back=1185),P((E(D[1])+B(D[2]))/2,165)),
 les('E halten','Greif im Sprung das Seil','Im Aufschwung nach vorn mit der Leertaste abspringen','Weit geflogen',at(D[2],back=1335),P(V_['at'],-688)),
 les('Q, dann W','Kletter auf die Felsnadel','Anlaufen, am Fels Q drücken und W halten','Jetzt bist du über dem Pfad',at(D[3],back=1240),P(top[0],-140)),
 les('Maus rechts, dann links','Triff die leuchtende Blüte','Rechts zielen, links gedrückt halten, bei voller Spannung loslassen','Ruhige Hand',top)]
# stations 0, 2800, 3400, 5200, 6350, 8000, 9195, 11400 of GroveBiom.h: edges of the walkways and the foot of the needle. z is the height the lessons count from.
K=[(a0,-200),(E(D[0]),-390),(B(D[1]),-390),(E(D[1]),-390),(B(D[2]),-390),(E(D[2]),-390),(B(D[3]),-390),(np.array([N[0],N[1],N[3]]),-1150)]; K='{'+','.join(P(p,z) for p,z in K)+'}'
T=(Path(__file__).parent/'Biomtext.inl').read_text(encoding='utf8'); row='    {TEXT("Violettgrat"),TEXT("Violettgrat"),{%.0f,%.0f},%.0f,\n        {\n%s},\n        %s,\n%s,\n        %s}\n'%(a0[0],a0[1],at(D[0],fwd=100)[1],'\n'.join(L).rstrip(','),P(bl),T.rstrip().rstrip(','),K)
f=ROOT/'Source/SpielPrototyp/GroveBiom.cpp'; s=f.read_text(encoding='utf8'); s=re.sub(r',\n    \{TEXT\("Violettgrat"\).*?\n    \};','\n    };',s,flags=re.S); i=s.index('\n    };\n    const FString map'); s=s[:i]+',\n'+row.rstrip()+s[i:]; f.write_text(s,encoding='utf8',newline='\n'); print(row[:2600]); print(K)
