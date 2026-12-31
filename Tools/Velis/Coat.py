# Shared by Model.py and Paint.py: coat colour (sRGB) and fur direction from the rest position in centimetres.
def lattice(P,seed=0):
    """value noise, 0..1"""
    P=np.asarray(P,np.float32); i=np.floor(P).astype(np.int64); f=P-i; f=f*f*(3-2*f); r=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):
                h=((i[...,0]+a)*73856093)^((i[...,1]+b)*19349663)^((i[...,2]+c)*83492791)^(seed*2654435761); h=(h^(h>>13))*1274126177; h=((h^(h>>16))&0xffff)/65535.
                r=r+h.astype(np.float32)*(f[...,0] if a else 1-f[...,0])*(f[...,1] if b else 1-f[...,1])*(f[...,2] if c else 1-f[...,2])
    return r
def flow(P):
    x,y,z=np.asarray(P,float).T; s=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1)); leg=1-s(62,96,z); head=s(74,84,x); neck=s(48,62,x)*s(118,134,z)*(1-head); F=np.array([-1,0,-.28])[None]*np.ones((len(x),1)); m=lambda F,w,d:F*(1-w[:,None])+w[:,None]*np.array(d)[None]
    F=m(F,leg,(-.12,0,-1)); F=m(F,neck,(-.50,0,-.86)); F=m(F,head,(-.93,0,.34)); return F/np.linalg.norm(F,axis=1,keepdims=True)
def coat(P,stars=1.):
    P=np.asarray(P,float); x,y,z=P.T; s=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1)); n1=lattice(P*.09,3); n2=lattice(P*.35,5); C=lambda *c:np.array(c,float)[None]/255.; mix=lambda a,b,w:a*(1-w[:,None])+b*w[:,None]; ay=np.abs(y)
    back=s(104,134,z+7*(n1-.5)); col=mix(C(68,62,106),C(35,32,70),back); col=mix(col,C(78,71,112),s(.45,.9,n1)*.35)
    # dark saddle along the spine, pale belly, inner legs, throat and rump mirror
    col=mix(col,C(19,17,38),s(4.6,1.0,ay)*s(118,126,z)*(x<74)*.75)
    pale=C(206,199,214); under=np.interp(x,[-60,-30,0,40,60],[92,99,97,89,96]); belly=s(-34,-16,x)*s(3,-7,z-under+3.5*(n2-.5))*(ay<15.5)*s(80,86,z); col=mix(col,pale,belly*.92)
    inner=(1-s(70,86,z))*s(1.2,-1.2,ay-13+1.2*(n2-.5))*(1-.35*s(50,20,z)); col=mix(col,C(182,175,196),inner*.80); lower=1-s(26,62,z); col=mix(col,C(150,142,172),lower*.62); col=mix(col,C(44,37,70),(1-s(11,15,z))*.85)
    line=np.interp(z,[96,108,122,134,146,157],[55,60,60.5,66.5,73.5,80]); throat=s(-4.5,3.5,x-line+6*(n2-.5)-.18*ay)*s(90,98,z)*(1-s(156,161,z))*(x>46)*(x<86); col=mix(col,pale,throat*.95)
    mirror=s(-61,-68,x)*s(94,104,z)*(ay<9); col=mix(col,C(214,206,232),mirror*.75)
    # face: dark bridge, pale cheek, muzzle ring, black nose, pale eye ring
    hd=s(73,80,x)*(z>146); col=mix(col,C(52,47,84),hd*.8); bridge=hd*s(4.2,1.2,ay)*s(.5,2.5,z-(163.5-(x-86)*.56)); col=mix(col,C(24,21,46),bridge*.8); ax=(x-88)*.873+(z-163)*-.488; jaw=(x-84)*.45+(z-157.4); col=mix(col,pale,hd*s(1.4,-1.8,jaw)*.9*(x<112)); ring=s(97.5,103,x+2.5*(n2-.5))*(1-s(105,106.5,x)); col=mix(col,C(236,228,240),ring*hd*.72)
    e=np.sqrt(((x-89)/4.6)**2+((z-162.9)/3.5)**2); eye=(ay>4)*hd; col=mix(col,C(232,224,240),eye*s(1.5,1.0,e)*.6); col=mix(col,C(18,14,30),eye*s(.98,.80,e)); nose=s(105.4,106.8,x+.25*(z-152)); col=mix(col,C(22,18,30),nose*s(150.0,150.8,z)); col=mix(col,C(18,14,30),s(1.9,1.0,np.sqrt((x-107.8)**2+(ay-2.45)**2+(z-153.4)**2)))
    # star spots: jittered cells over back, flank and haunch
    q=P[:,[0,2]]*np.array([1/5.1,1/4.7])+np.array([0,40.]); q=q+np.where(y>0,0,17.3)[:,None]*np.array([1,0]); g=np.floor(q); best=np.zeros(len(P))
    for a in(-1,0,1):
        for b in(-1,0,1):
            c=g+[a,b]; k=np.stack([c[:,0],c[:,1],0*c[:,0]],1); h=[lattice(k+.0,sd) for sd in(21,22,23)]; d=np.hypot(q[:,0]-c[:,0]-.18-.64*h[0],q[:,1]-c[:,1]-.18-.64*h[1]); r=.11+.13*h[2]**2; best=np.maximum(best,s(1.35,.75,d/r)*(h[2]>.30))
    where=s(-66,-58,x)*(1-s(48,60,x))*s(100,109,z)*(1-belly)*(1-s(5,3,ay)*s(124,130,z)*.4); return np.clip(mix(col,C(238,234,250),best*where*.93*stars),0,1)
