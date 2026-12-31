// The continuous deck catches misses. The long gold ribbon on the left
// weaves between the technical line and the elevated crossings.
static void BuildTour(Track& t,TArray<FGroveVine>& anchors)
{
    const double centre=Lane(22);
    t.y=centre;
    t.Pad(-1100,304000,0.,10600.);
    auto path=[&](double x){return V(x,centre-1810.+365.*sin(x*.00046)+195.*sin(x*.00023),4.);};
    for(double x=0.;x<300000.;x+=275.)
        for(double sign:{-1.,1.})
        {
            const V offset=Right*sign*300.;
            t.geometry.Rod(path(x)+offset,path(x+275.)+offset,6.,6.,t.gold,4);
        }
    for(int i=0;i<10;++i)
    {
        const double b=i*30000.;
        t.y=centre;
        for(int j=0;j<15;++j)
        {
            const double x=b+j*2000.+450.;
            for(double s:{-1.,1.})t.Block({x,s*690.,2.},{180.,16.,2.},t.sea);
        }
        // Alternate short hurdles and sprinting double jumps.
        const double height=i%2?184.:96.;
        t.Block({b+3700.,0,height*.5},{130,1170,height},t.gold,true);
        t.Mark(b+(i%2?2880.:3150.),t.gold);
        t.Gate(b+8200.);
        const double sign=i%2?-1.:1.;
        t.Wall(b+11100.,b+16200.,sign*61.);
        if(i%3!=1)t.Wall(b+11300.,b+15900.,-sign*(415.+45.*(i%4)));
        t.Mark(b+11900.,t.sea);
        const double lip=350.+70.*(i%4);
        Platform(t,b+18300.,b+20200.,lip,1350.);
        t.Mark(b+17700.,t.gold);
        for(int j=0;j<2;++j)
        {
            const double x=b+22800.+j*(1610.+(i%3)*130.);
            const double z=970.+(i%3)*65.+j*60.;
            anchors.Add(FGroveVine{V(x,centre,z),z-175.});
            t.Block({x,0,z+25.},{50,1830,50},t.gold);
            for(double s:{-1.,1.})t.Block({x,s*900.,z*.5},{42,42,z},t.edge,true);
        }
        // The entire width counts at the finish. Orange and teal posts mark splits.
        const double end=b+30000.;
        t.Block({end,0,2.},{i==9?225.:36.,10500.,3.},i==9?t.gold:t.sea);
        for(double side:{-1.,1.})
        {
            t.Block({end,side*5120.,1180.},{95,95,2360},t.sea);
            t.Block({end,side*5120.,2370.},{190,190,90},t.gold);
        }
    }
}
