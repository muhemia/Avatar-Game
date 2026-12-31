# The wider forest: meadows (Auen) in the north, fern gorge (Schlucht) in the south, the passes. Run by Streuung.py with its helpers and own dice.
R=np.random.default_rng(2027); u=R.uniform; GRAS='/Game/Leuchtwald/Formen/Gras'
def inside(n,x,y,lo=-9e9,hi=0): d=region(n,x,y); return (d>lo)&(d<hi)
def box(n,count,grow=1.12): cx,cy,a,b=LAND[n]; return u(cx-a*grow,cx+a*grow,count),u(cy-b*grow,cy+b*grow,count)
def dry(x,y,room=60): return pond(x,y)>room
FEETA=np.array([p[:2] for p in DECKS['A1'][0][:1]])
# ---- giants with their roots and mushrooms
for i,(x,y,s,yaw) in enumerate(GIANTS2,len(GIANTS)):
    static('tree_Urwald',x,y,foot(i),s,yaw,group='Riesen'); static('/Game/Leuchtwald/Formen/Stammhuelle',x,y,foot(i),s,yaw,solid=True,group='Riesen',mat='HIDDEN')
    for k in range(6):
        a=math.radians(k*60+u(-18,18)+yaw); r=(girth(i,foot(i)+130,math.degrees(a)) or 400)+u(60,190); px,py=x+math.cos(a)*r,y+math.sin(a)*r
        if lanes(np.array([px]),np.array([py]),150)[0] and dry(px,py): static('root_cluster_010' if k%2 else 'root_cluster_020',px,py,hz(px,py)-22,u(1.3,2.2),math.degrees(a)+12,group='Wurzeln')
    a=u(0,360); z=foot(i)+u(330,420)
    for k in range(int(u(8,13))):
        r=girth(i,z,a)
        if r is None: break
        q=math.radians(a); sc=u(.42,.85); static('/Game/Leuchtwald/Formen/Kappe',x+math.cos(q)*(r+70*sc),y+math.sin(q)*(r+70*sc),z-128*sc,sc,u(0,360),u(-4,4),u(-4,4),solid=True,group='Pilze'); a+=math.degrees(210*sc/r)*1.25; z+=u(70,125)
# ---- the northern line: plants on the wood as on the old lines
for name in NEW:
    c,w,_=deck(name,30.); s=np.gradient(c,axis=0)[:,:2]; s/=np.linalg.norm(s,axis=1)[:,None]; nrm=np.stack([-s[:,1],s[:,0]],1); n=int(len(c)*1.5); i=R.integers(2,len(c)-2,n); o=u(.70,.97,n)*R.choice([-1,1],n)*w/2; p=c[i,:2]+nrm[i]*o[:,None]; kind=R.integers(0,3,n)
    for j in range(3): q=kind==j; scatter('fern_02%d'%j,['Amethyst','Azur','fern_02'][(j+ord(name[1]))%3],p[q,0],p[q,1],c[i[q],2]-7,u(.42,.95,q.sum()),u(0,360,q.sum()),u(-12,12,q.sum()),u(-12,12,q.sum()),cull=4600)
    n=int(len(c)*7); i=R.integers(0,len(c),n); o=np.sign(u(-1,1,n))*u(.05,1,n)**.45*w/2*.99; p=c[i,:2]+nrm[i]*o[:,None]; kind=R.integers(0,3,n)
    for j in range(3): q=kind==j; scatter('moss_01%d'%j,None,p[q,0],p[q,1],c[i[q],2]-3.5,u(4.,9.,q.sum()),u(0,360,q.sum()),cull=2600)
    for e in (0,len(c)-1):
        if DECKS[name][0][0 if e==0 else -1][2] is None: continue
        for sg in (-1,1): f=c[e,:2]+nrm[e]*sg*w*.40+s[e]*(45 if e==0 else -45); scatter('fern_02%d'%(2 if sg>0 else 1),'Goldfarn',f[0],f[1],c[e,2]-6,u(.85,1.15),u(0,360),cull=9000)
    p=c[len(c)//2]; glow(p[0],p[1],p[2]+420,1.5,1500,(96,140,255),.05)
sx,sy,r,top=STUMPS['H5']; a=u(0,math.tau,46); rr=u(.80,.97,46)*r
for k,mat in ((0,'Azur'),(1,'Amethyst')): q=slice(k*23,k*23+23); scatter('fern_02%d'%k,mat,sx+np.cos(a[q])*rr[q],sy+np.sin(a[q])*rr[q],top-7,u(.5,1.1,23),u(0,360,23))
tx,ty=MOVE[0]+1500,MOVE[1]-4740; static('jacaranda_tree0',tx,ty,2180,1.0,40,group='Bäume')
# ---- meadows: tall grass in drifts with open ground between, so that a herd can be seen and stalked
n=30000; x,y=box('Auen',n); drift=clumps(x,y,820,3.3)*.65+clumps(x,y,310,6.1)*.35; k=inside('Auen',x,y,hi=250)&dry(x,y,40)&(u(0,1,n)<smooth(.42,.62,drift))&lanes(x,y,-40)&(distance(FEETA,x,y)>260); x,y=x[k],y[k]; k=bole_gap(x,y,150)>-20; x,y=x[k],y[k]
scatter(GRAS,None,x,y,hz(x,y)-2,u(.75,1.35,len(x)),u(0,360,len(x)),u(-4,4,len(x)),u(-4,4,len(x)),cull=7000); wiese=len(x)
n=9000; x,y=box('Auen',n); k=inside('Auen',x,y,hi=600)&dry(x,y,30)&(u(0,1,n)<clumps(x,y,520,9.2)*1.1-.15)&lanes(x,y,-60); x,y=x[k],y[k]; kind=R.integers(0,3,len(x)); tone=clumps(x,y,1300,2.)+u(-.2,.2,len(x))
for j in range(3):
    for mat,sel in (('Goldfarn',tone>.72),('Azur',(tone<=.72)&(tone>.46)),('fern_02',tone<=.46)): q=(kind==j)&sel; scatter('fern_02%d'%j,mat,x[q],y[q],hz(x[q],y[q])-4,u(1.,2.,q.sum()),u(0,360,q.sum()),u(-6,6,q.sum()),u(-6,6,q.sum()),cull=6000)
a=u(0,math.tau,420); q=u(1.0,1.16,420); cx,cy,pa,pb=POND; x=cx+np.cos(a)*pa*q; y=cy+np.sin(a)*pb*q; k=(pond(x,y)>-60)&(pond(x,y)<420); x,y=x[k],y[k]; scatter(GRAS,None,x,y,hz(x,y)-4,u(1.1,1.7,len(x)),u(0,360,len(x)),cull=7000)
n=260; a=u(0,math.tau,n); q=u(.92,1.12,n); x=cx+np.cos(a)*pa*q; y=cy+np.sin(a)*pb*q; kind=R.integers(0,6,n); s=u(.10,.6,n)
for j in range(6): q=kind==j; scatter('rock_moss_set_01%d'%j,None,x[q],y[q],hz(x[q],y[q])-10*s[q],s[q],u(0,360,q.sum()),u(-14,14,q.sum()),cull=7000)
# ---- gorge: ferns as high as a hunter, dense and dark, with glowing cups
n=30000; x,y=box('Schlucht',n); k=inside('Schlucht',x,y,hi=500)&(u(0,1,n)<np.clip(clumps(x,y,460,5.7)*1.7-.10,.08,1)); x,y=x[k],y[k]; k=bole_gap(x,y,150)>-30; x,y=x[k],y[k]; kind=R.integers(0,3,len(x)); tone=clumps(x,y,1000,7.4)+u(-.2,.2,len(x)); size=u(1.4,3.1,len(x))
for j in range(3):
    for mat,sel in (('Amethyst',tone>.42),('Azur',(tone<=.42)&(tone>.22)),('fern_02',tone<=.22)): q=(kind==j)&sel; scatter('fern_02%d'%j,mat,x[q],y[q],hz(x[q],y[q])-5,size[q],u(0,360,q.sum()),u(-6,6,q.sum()),u(-6,6,q.sum()))
farne=len(x)
# ---- passes and nettles everywhere
for a_,b_,w in PASS:
    n=900; t=u(-.05,1.05,n); o=np.sign(u(-1,1,n))*u(.45,1.5,n)*w; d=np.subtract(b_,a_)/np.hypot(*np.subtract(b_,a_)); x=a_[0]+(b_[0]-a_[0])*t-d[1]*o; y=a_[1]+(b_[1]-a_[1])*t+d[0]*o; k=(edge(x,y)>.99)&(bank(x,y)>35); x,y=x[k],y[k]; kind=R.integers(0,3,len(x))
    for j in range(3): q=kind==j; scatter('fern_02%d'%j,('Azur','Amethyst','fern_02')[j],x[q],y[q],hz(x[q],y[q])-5,u(1.1,2.6,q.sum()),u(0,360,q.sum()))
    # golden ferns lead the way through
    for m in range(11):
        t=(m+.5)/11; sg=1 if m%2 else -1; px=a_[0]+(b_[0]-a_[0])*t-d[1]*sg*430; py=a_[1]+(b_[1]-a_[1])*t+d[0]*sg*430; scatter('fern_02%d'%(m%3),'Goldfarn',px,py,hz(px,py)-3,u(1.1,1.8),u(0,360),cull=9000)
    for t in (.12,.5,.9): px=a_[0]+(b_[0]-a_[0])*t; py=a_[1]+(b_[1]-a_[1])*t; glow(px,py,hz(px,py)+330,2.2,1500,(255,176,96),.08)
n=9000
for name in LAND:
    x,y=box(name,n//2); k=inside(name,x,y,hi=200)&dry(x,y,20)&(u(0,1,len(x))<clumps(x,y,300,8.)*1.1-.1); x,y=x[k],y[k]; kind=R.integers(0,3,len(x))
    for j in range(3): q=kind==j; scatter('nettle_plant%d'%j,None,x[q],y[q],hz(x[q],y[q])-3,u(3.4,7.5,q.sum()),u(0,360,q.sum()),cull=3800)
# ---- trees, rocks, dead wood. d: distance to the rim, negative inside
def gross(name,count,lo,hi,size,room,mesh,group,solid=True,sink=22,tilt=False,apart=0):
    x,y=box(name,count*30,1.2); d=region(name,x,y); k=(d>lo)&(d<hi)&lanes(x,y,room)&dry(x,y,260)&(passes(x,y)>380)&(rimmed(x,y)>lo)&(edge(x,y)>1.03); x,y=x[k],y[k]; k=bole_gap(x,y)>90; x,y=x[k],y[k]; done=[]
    for px,py in zip(x,y):
        if len(done)>=count: break
        if apart and any(math.hypot(px-a,py-b)<apart for a,b in done): continue
        s=u(*size); static(mesh%(len(done)%6) if '%' in mesh else mesh,px,py,hz(px,py)-sink*s,s,u(0,360),u(-9,9) if tilt else 0,u(-9,9) if tilt else 0,solid=solid,group=group); done.append((px,py))
gross('Auen',46,-6800,-200,(.8,2.4),200,'rock_moss_set_01%d','Felsen',tilt=True,apart=700); gross('Auen',60,0,900,(2.,5.),300,'rock_moss_set_01%d','Felsen',tilt=True,sink=40)
gross('Auen',12,-5200,-500,(1.1,1.5),900,'jacaranda_tree0','Bäume',sink=45,apart=2600); gross('Auen',52,-300,1500,(1.2,2.1),700,'jacaranda_tree0','Bäume',sink=45,apart=500)
gross('Auen',22,-6000,-300,(1.4,2.7),420,'island_tree_010','Bäume',sink=16,apart=1500); gross('Auen',30,0,1800,(2.2,4.),500,'island_tree_020','Bäume',sink=20,apart=500); gross('Auen',10,-5000,-300,(1.6,2.6),350,'dead_tree_trunk_020','Totholz',apart=1800)
gross('Schlucht',62,-5400,-100,(.9,3.),200,'rock_moss_set_01%d','Felsen',tilt=True,apart=600); gross('Schlucht',56,0,900,(2.2,5.4),300,'rock_moss_set_01%d','Felsen',tilt=True,sink=40)
gross('Schlucht',26,-5000,-300,(1.,1.6),500,'jacaranda_tree0','Bäume',sink=45,apart=1300); gross('Schlucht',44,-200,1400,(1.2,2.1),600,'jacaranda_tree0','Bäume',sink=45,apart=500)
gross('Schlucht',34,-5200,-200,(1.4,3.),400,'island_tree_020','Bäume',sink=16,apart=900); gross('Schlucht',26,-5000,-200,(1.6,2.8),300,'dead_tree_trunk_020','Totholz',apart=900); gross('Schlucht',26,-5200,-100,(.9,2.),200,'tree_stump_010','Totholz',sink=12,apart=700)
# ---- light: glowing cups in the gorge and along the pond, faint moon fill
for k in range(26):
    a=u(0,math.tau); q=u(.15,.88)**.5; cx,cy,aa,bb=LAND['Schlucht']; bed(cx+math.cos(a)*aa*q,cy+math.sin(a)*bb*q,5,3.4,400+k)
for k in range(9): a=k*math.tau/9+.2; bed(POND[0]+math.cos(a)*POND[2]*1.13,POND[1]+math.sin(a)*POND[3]*1.18,4,2.8,440+k)
for x,y in ((-9000,18500),(-3500,21500),(2500,22500),(10500,18200),(-6500,-16500),(1800,-14500),(6200,-17200)): glow(x,y,620,1.4,1900,(96,140,255),.05)
n=700
for name in LAND: x,y=box(name,n); k=inside(name,x,y); x,y=x[k],y[k]; scatter('PLANE','Sporen',x,y,hz(x,y)+u(30,700,len(x)),u(.018,.06,len(x)),u(0,360,len(x)),u(42,128,len(x)),cull=6500)
def zaun(level=1300.,cell=400.):
    """Invisible walls along the contour outside all walkable land: straight runs of the border between cells."""
    n=int(60480/cell); c=(np.arange(n)+.5)*cell-30240; X_,Y_=np.meshgrid(c,c); m=(rimmed(X_,Y_)<level); m[[0,-1]]=False; m[:,[0,-1]]=False; out=[]
    for ax in (0,1):
        d=np.diff(m.astype(int),axis=ax)!=0; d=d if ax==0 else d.T
        for i in range(d.shape[0]):
            j=0
            while j<d.shape[1]:
                if d[i,j]:
                    k=j
                    while k<d.shape[1] and d[i,k]: k+=1
                    along=((j+k)/2)*cell-30240; across=(i+1)*cell-30240; out.append([along,across,0.,(k-j)*cell] if ax==0 else [across,along,90.,(k-j)*cell]); j=k
                else: j+=1
    return out
print('WEITE gras',wiese,'farne',farne)
