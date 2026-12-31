// Included after GroveCourseClimb.inl. Coordinates below are local to t.y.
// Gold marks an entry lip and turquoise marks the far end of a branch.
static void BranchRope(Track& t,TArray<FGroveVine>& anchors,V top,double length)
{
    anchors.Add(FGroveVine{top+Right*t.y,length});
    t.Block(top+Up*35.,V(65,1510,70),t.gold,true);
    t.Block(top+Right*720.+Up*(-top.Z*.5),V(70,70,top.Z),t.edge,true);
}

static void BuildBranches(Track& t,TArray<FGroveVine>& anchors)
{
    t.y=Lane(22);
    for(int i=0;i<10;++i)
    {
        const double b=i*30000.;
        const bool cross=(i%2)==0;
        const double high=cross?2100.:1490.;
        const double drift=(i%3-1)*300.;
        auto span=[&](double x,double end,double z,double width,double side)
        {
            Platform(t,b+x,b+end,z,width,side,z-84.);
        };

        // The inner fork is low enough to enter directly from the ground.
        // Its outer bypass climbs to the landing from the other direction.
        Platform(t,b+1050,b+3060,190,1150,2230);
        Platform(t,b+3520,b+6100,410,1060,2420);
        span(6100,9100,410,390,2630);
        Trunk(t,{b+7750,4090,0},{b+7870,4020,1030},390);
        span(7780,8700,985,1140,3460);
        Platform(t,b+9360,b+11700,690,1580,3190);
        if(i%3==0)
        {
            // Same-height wall crossing with a short fallback on the inside.
            span(11700,13700,690,720,3180);
            t.Block({b+14600,3320,1110},{3120,140,840},Dye(0x176370),true);
            t.Block({b+14600,3249,870},{3120,3,14},t.sea);
            span(14350,15850,490,560,2110);
        }
        else if(i%3==1)
        {
            span(12300,14400,765,570,2920);
            span(15050,15750,740,490,3510);
            span(11350,14950,1020,350,4400);
        }
        else
        {
            BranchRope(t,anchors,{b+12200,3140,1660},800);
            BranchRope(t,anchors,{b+13900,3260,1780},885);
            span(12550,15900,470,330,1830);
        }
        Platform(t,b+16300,b+18100,650,1480,3190);
        span(18100,22100,650,270+40*(i%4),3360+drift);
        Platform(t,b+22600,b+23750,955,1440,3350);
        Platform(t,b+23750,b+25400,high-370.,1050,3610);
        Platform(t,b+25400,b+26600,high,1150,3450);

        // The far side alternates between exposed crowns and a raised vine jump.
        // Entry towers remain climbable after a missed landing.
        Platform(t,b+1520,b+4210,940,1270,-3600);
        span(4210,7360,940,440,-3610+drift);
        Platform(t,b+8040,b+11200,1440,1090,-3560);
        if(i%4==0)
        {
            BranchRope(t,anchors,{b+11750,-3500,2410},800);
            BranchRope(t,anchors,{b+13500,-3620,2540},850);
            BranchRope(t,anchors,{b+15200,-3520,2410},800);
        }
        else
        {
            span(11800,13500,1470,690,-3680-drift);
            const double radius=300.+50.*(i%3);
            Trunk(t,{b+14900,-3600,0},{b+14800,-3550,1570},radius);
            span(11000,16700,1080,330,-4430);
        }
        Platform(t,b+16300,b+19500,1380,1340,-3580);
        span(19500,23300,1380,220+60*(i%3),-3540-drift);
        Platform(t,b+23900,b+26600,high,1200,-3450);
        if(cross)
        {
            span(26600,27800,high,8100,0.);
            t.Block({b+27200,0,high+2.},{28,8100,2},t.sea);
        }
        else
        {
            for(double sign:{-1.,1.})span(26600,27800,high,580,3450.*sign);
        }
        // Descending pads lead to the next module or a drop to the free floor.
        span(27800,29300,740,1200,3020);
        span(27800,30000,1090,1060,-3550);
        if(i<9)span(30000,31520,940,450,-3600);
    }
}

static void BuildCanopyLab(Track& t,TArray<FGroveVine>& anchors)
{
    t.y=Lane(23);
    t.Pad(-1100,28200,0.,8800.);
    t.Mark(1220,t.gold);
    // Keep the first height constant to isolate the effect of branch width.
    Trunk(t,{1800,0,0},{1800,0,630},320);
    double x=2118.;
    for(double width:{320.,240.,180.,120.})
    {
        Platform(t,x,x+2030.,630.,width,0.,555.);
        x+=2030.;
        Platform(t,x,x+610.,630.,790.);
        x+=610.;
    }
    // Offset trunks flank the three consecutive swings. The middle grip is
    // higher and shorter than the first, the last leads down onto a crown.
    for(int i=0;i<3;++i)
    {
        const double centre=x+480.+i*1720.;
        const double sign=i==1?-1.:1.;
        const double y=sign*1110.;
        const double top=i==1?1780.:1600.;
        Trunk(t,{centre,y,0},{centre,y,top+95.},205.+i*48.);
        t.Block({centre,y*.5,top+38.},{100,1410,76},t.gold,true);
        anchors.Add(FGroveVine{{centre,t.y+(i==1?-96.:0.),top},i==1?765.:800.});
    }
    Platform(t,17500,19400,565,1250);
    Platform(t,19400,22000,565,250,0,480);
    Trunk(t,{22600,0,0},{22500,0,880},435);
    Platform(t,22930,24900,810,780,0,720);
    Platform(t,25300,26600,370,1160);

    // Rock steps on the left, widening and tightening passes on the right.
    Platform(t,1450,2540,165,1250,-1800);
    Platform(t,2750,3980,330,970,-2090);
    Platform(t,4350,5190,530,840,-1700);
    Platform(t,4620,4920,595,1110,-995,515);
    Trunk(t,{6890,-2340,0},{7100,-2460,1250},420);
    Platform(t,7490,10460,1140,245,-2450,1050);
    Trunk(t,{10900,-2490,0},{10900,-2490,1150},465);
    Platform(t,10600,11200,970,1650,-1370,880);
    for(int i=0;i<4;++i)
    {
        const double at=3000.+i*2460.;
        const double r=175.+55.*i;
        const double gap=900.-200.*i;
        for(double sign:{-1.,1.})
        {
            const double side=2370.+sign*(gap*.5+r);
            Trunk(t,{at,side,0},{at,side,830.+i*235.},r);
        }
    }
    Platform(t,13800,16600,350,910,2600);
    Platform(t,17200,19400,640,760,2100);
    Platform(t,18300,18600,610,1100,1175,520);
    t.Block({27700,0,2},{55,8360,3},t.gold);
}
