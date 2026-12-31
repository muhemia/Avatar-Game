def coat(P,stars=1.):
    """Sand gold with a dark flank band, rust flames on shoulder and haunch, black and white mask."""
    P=np.asarray(P,float); x,y,z=P.T; s=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1)); n1=lattice(P*.09,3); n2=lattice(P*.35,5); C=lambda *c:np.array(c,float)[None]/255.; mix=lambda a,b,w:a*(1-w[:,None])+b*w[:,None]; ay=np.abs(y)
    back=s(104,134,z+7*(n1-.5)); col=mix(C(222,176,112),C(196,138,76),back); col=mix(col,C(236,196,138),s(.45,.9,n1)*.35); dark=C(58,32,24); rust=C(150,62,32); pale=C(250,238,214)
    col=mix(col,C(120,62,34),s(3.8,.8,ay)*s(118,126,z)*(x<74)*.8)
    under=np.interp(x,[-60,-30,0,40,60],[92,99,97,89,96])+1.5; belly=s(-40,-22,x)*s(3,-5,z-under+3*(n2-.5))*(ay<15.8)*s(80,86,z); col=mix(col,pale,belly*.96); band=np.exp(-((z-under-5.2-2.2*(n1-.5))/2.7)**2)*s(-44,-30,x)*(1-s(40,52,x)); col=mix(col,dark,np.clip(band*1.25,0,1)*.95)
    # flames: slanting bands that fade upwards, with a thin golden rim as on the hunters
    f=(x*.62+z*.55+9*(n1-.5)); w=np.abs(((f/11.5)%1)-.5)*2; where=np.clip(s(-66,-60,x)*(1-s(-30,-22,x))*s(84,94,z)+s(30,36,x)*(1-s(50,58,x))*s(88,98,z)*(1-s(126,134,z)),0,1)*(ay>5); col=mix(col,C(246,190,84),where*s(.40,.50,w)*.7); col=mix(col,rust,where*s(.52,.62,w)*.95)
    inner=(1-s(70,86,z))*s(1.2,-1.2,ay-13+1.2*(n2-.5)); col=mix(col,pale,inner*.8); lower=1-s(20,58,z); col=mix(col,pale,lower*.8); knee=np.exp(-((z-np.where(x>0,47,50))/6.)**2)*(1-s(66,80,z)); col=mix(col,dark,np.clip(knee*1.3,0,1)*.9); col=mix(col,dark,(1-s(10,14,z))*.9)
    line=np.interp(z,[96,108,122,134,146,157],[55,60,60.5,66.5,73.5,80]); throat=s(-4.5,3.5,x-line+6*(n2-.5)-.18*ay)*s(90,98,z)*(1-s(156,161,z))*(x>46)*(x<86); col=mix(col,pale,throat*.9); mirror=s(-61,-68,x)*s(94,104,z)*(ay<9); col=mix(col,pale,mirror*.85)
    hd=s(73,80,x)*(z>146); col=mix(col,pale,hd*.85); bridge=hd*s(4.6,1.6,ay)*s(.2,2.0,z-(163.0-(x-86)*.56))*(x<101); col=mix(col,dark,bridge*.95); ax=(x-88)*.873+(z-163)*-.488; stripe=hd*(ay>3)*s(2.4,1.,np.abs((z-162.4)+.72*(x-89)))*(1-s(98,102,x))*s(81,84,x); col=mix(col,dark,stripe*.92)
    e=np.sqrt(((x-89)/4.6)**2+((z-162.9)/3.5)**2); eye=(ay>4)*hd; col=mix(col,dark,eye*s(1.45,1.0,e)); nose=s(105.4,106.8,x+.25*(z-152)); col=mix(col,C(40,24,20),nose*s(150.0,150.8,z)); col=mix(col,C(18,10,8),s(1.9,1.0,np.sqrt((x-107.8)**2+(ay-2.45)**2+(z-153.4)**2))); return np.clip(col,0,1)
