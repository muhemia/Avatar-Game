// Included in GroveCourse.cpp after Track. Keep all obstacle positions in the course.
// The player discovers each surface through collision queries.

static void Platform(Track& t,double x,double end,double z,double width,double side=0.,double base=0.)
{
    const double height=z-base;
    t.Block({(x+end)*.5,side,z-height*.5},{end-x,width,height},Dye(0x245567),true);
    t.Block({x-1,side,z-9},{2,width,15},t.gold);
    t.Block({x+16,side,z+1},{32,width,2},t.gold);
    t.Block({end-13,side,z+1},{26,width,2},t.sea);
    for(double s:{-1.,1.})
    {
        t.Block({(x+end)*.5,side+s*(width*.5-10),z+1},{end-x,10,2},t.edge);
        for(double h=base+110;h<z-45;h+=175)
            t.geometry.Rod({x-2,t.y+side+s*48,h-30},{x-2,t.y+side,h},5,5,t.sea,6);
    }
}

// Each section is a sheared prism with horizontal end caps. The same vertices
// define the visible facets and one convex body. Adjacent sections share a rim.
static void Trunk(Track& t,V foot,V top,double radius)
{
    const V axis=top-foot;
    constexpr int sides=32;
    const double step=2.*UE_PI/sides;
    const double outer=radius/cos(step*.5);
    const C bark=Dye(0x62584d);
    Mesh skin;
    TArray<V> hull;
    for(int i=0;i<sides;++i)
    {
        const V v=Dir(step*(i-.5))*outer;
        const V w=Dir(step*(i+.5))*outer;
        hull.Add(v);hull.Add(v+axis);
        const V dir=Dir(i*step);
        const V n=(dir-Up*(dir.Dot(axis)/axis.Z)).GetSafeNormal();
        const C color=Shade(bark,i%4==0?.64:i%2?.85:1.);
        const int k=skin.Add(v,n,color);
        skin.Add(v+axis,n,color);
        skin.Add(w+axis,n,color);
        skin.Add(w,n,color);
        skin.Quad(k,k+1,k+2,k+3);
        const int a=skin.Add(axis,Up,t.deck);
        skin.Add(axis+w,Up,t.deck);
        skin.Add(axis+v,Up,t.deck);
        skin.Face(a,a+1,a+2);
        const int b=skin.Add(V::ZeroVector,-Up,bark);
        skin.Add(v,-Up,bark);
        skin.Add(w,-Up,bark);
        skin.Face(b,b+1,b+2);
        const V rim=top+Right*t.y;
        t.geometry.Rod(rim+v,rim+w,5,5,t.gold,5);
    }
    auto* body=NewMesh(t.actor,t.material,true);
    body->SetRelativeLocation(foot+Right*t.y);
    body->bUseComplexAsSimpleCollision=false;
    skin.Commit(body);
    body->AddCollisionConvexMesh(MoveTemp(hull));
}

static void BuildClimbLanes(Track& t,TArray<FGroveVine>& anchors)
{
    t.y=Lane(12);
    t.Pad(-1100,8100);
    Platform(t,900,3000,650,1600);
    Platform(t,3000,3450,970,950,240);
    Platform(t,3450,4500,1180,210,460);
    Platform(t,4570,5900,1310,710,150);
    Platform(t,5900,6700,810,550,-125);

    t.y=Lane(13);
    t.Pad(-1100,8500);
    t.Mark(1900,t.gold);
    Platform(t,2400,4600,530,1370);
    Platform(t,4600,6500,1370,1370);
    Platform(t,6500,7500,750,980);

    t.y=Lane(14);
    t.Pad(-1100,9900);
    Platform(t,1250,1370,98,920);
    Platform(t,3000,4210,280,860);
    Platform(t,4250,5230,450,780,150);
    Platform(t,5320,6640,685,620,-150);
    Platform(t,7380,7490,115,900);

    t.y=Lane(15);
    t.Pad(-1100,8300,0.,3400.);
    Trunk(t,{1300,0,0},{1300,0,1150},300);
    Trunk(t,{3350,0,0},{3350,0,880},165);
    Trunk(t,{5950,0,0},{5950,0,1590},480);
    Platform(t,1170,1430,720,1050,710,650);
    Platform(t,1350,2900,780,210,1040,710);
    Platform(t,2890,3460,880,1220,690,810);
    // Broad collar on the last trunk. Climb the outer lip or jump onto the rim.
    Trunk(t,{5950,0,720},{5950,0,810},680);
    Platform(t,4220,5550,680,200,600,610);

    t.y=Lane(16);
    t.Pad(-1100,7600,0.,3450.);
    Trunk(t,{1300,0,0},{1410,0,650},310);
    Trunk(t,{1410,0,650},{1440,105,1260},310);
    Trunk(t,{1440,105,1260},{1360,135,1800},310);
    Platform(t,1280,1570,950,1090,835,875);
    Platform(t,1300,2770,1070,250,1240,990);
    Trunk(t,{3240,1040,0},{3110,1030,1040},235);
    Platform(t,2740,3480,1100,700,1050,1040);
    Trunk(t,{4490,0,0},{4390,-130,1010},325);
    Trunk(t,{4390,-130,1010},{4620,105,2210},190);
    Trunk(t,{4390,-130,1010},{4210,-410,1880},160);
    Platform(t,4140,4360,1450,980,-800,1385);

    t.y=Lane(17);
    t.Pad(-1100,12800,0.,2260.);
    Platform(t,10050,12200,125,1240);

    t.y=Lane(18);
    t.Pad(-4600,2800);
    Platform(t,1100,2350,1200,1370);
    t.Block({1099,0,520},{2,1370,20},t.gold);
    Platform(t,-4500,-1900,180,1580);

    t.y=Lane(19);
    t.Pad(-1100,8000);
    t.Wall(2580,3720,61.);
    Platform(t,4090,6390,540,1400,-285);

    t.y=Lane(20);
    t.Pad(-1100,11200);
    t.Gate(1850);
    t.Mark(2230,t.gold);
    t.Mark(2650,t.sea);
    t.Wall(3060,7400,61.);
    Platform(t,8100,9550,145,920);

    t.y=Lane(21);
    t.Pad(-1100,3100);
    Platform(t,950,2630,400,1650);
    t.Block({1210,-290,595},{640,1020,80},t.orange,true);
    t.Block({1210,-290,554},{640,1020,2},t.ink);
    t.Pad(4050,5490,40.,260.);
    t.Pad(5960,9700,0.,1750.);
    t.Wall(6800,8280,132.);
    t.Wall(6800,8280,-132.);
    t.Gate(8760);

    // IDs follow the six original training anchors. The beam underside is
    // exactly at the anchor. Its supports sit outside the central swing arc.
    auto rope=[&](int lane,double x,double side,double z,double length)
    {
        t.y=Lane(lane);
        const V top(x,t.y+side,z);
        anchors.Add(FGroveVine{top,length});
        t.Block({x,0,z+37},{50,1840,74},t.gold);
        for(double s:{-1.,1.})
            t.Block({x,s*895,z*.5},{50,50,z},t.edge,true);
    };
    rope(17,2300,0,970,800);
    rope(17,3900,110,1130,830);
    rope(17,5550,0,1310,875);
    rope(17,7250,-120,1130,805);
    rope(17,9050,0,970,760);
    rope(18,320,0,1320,885);
    rope(18,-1100,0,1250,935);
    rope(19,2000,0,970,800);
}
