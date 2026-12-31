// Included in GroveArt::Forest after Populate. Leave the existing random
// stream and all forest anchor indices intact for the old input replays.
{
    const C amber=Dye(0xffbf57,.54), jade=Dye(0x5cedca,.48);
    auto solid=[&](Mesh& mesh,V centre,V size,C tint,bool beam=false)
    {
        g.Box(centre,size,beam);
        const V half=size*.5;
        for(const V& n:{Up,-Up,East,-East,Right,-Right})
        {
            const V vertical=n.Z==0.?Up:East;
            const V across=vertical.Cross(n);
            const V p=centre+half*n;
            const C color=Shade(tint,n.Z>.5?1.:n.X!=0.?.73:.87);
            const int corner=mesh.Add(p-(vertical+across)*half,n,color);
            mesh.Add(p+(vertical-across)*half,n,color);
            mesh.Add(p+(vertical+across)*half,n,color);
            mesh.Add(p+(across-vertical)*half,n,color);
            mesh.Quad(corner,corner+1,corner+2,corner+3);
        }
    };
    auto mark=[&](V tip,V dir,V side,C tint)
    {
        for(double sign:{-1.,1.})
            g.bloom.Rod(tip-dir*54+side*(sign*29),tip,4.,7.,tint,6);
    };

    // The inside edge runs beside the starting log. Continuous collision
    // along the entire run prevents the tangent probe catching a seam.
    solid(g.stone,V(-6770,-444,235),V(2140,308,570),Dye(0x3e4655));
    for(int i=0;i<10;i++)
    {
        const double x=-7730.+i*211;
        const V top(x,-460,520);
        g.stone.Oval(V(x,-582,220),V(176,126,287),Dye(0x303443),8,5);
        g.foliage.Oval(top,V(151,115,10),g.moss,9,4);
        if(i%2==0)mark(V(x,-282,207),East,Up,i>=6?amber:jade);
        g.bloom.Rod(V(x-64,-287,478),V(x+64,-287,478),3.,3.,amber);
    }
    for(double x:{-8590.,-8400.,-7590.})
        mark(V(x,-214,Height(x,-214)+7),East,Right,jade);

    // A branch forks from the walkable landing at (-4530,0). The short
    // hanging knee only spans this fork; both banks remain open on foot.
    constexpr double axisX=-4670.;
    solid(g.wood,V(axisX,922.5,309),V(310,1255,60),Dye(0x684436),true);
    solid(g.wood,V(axisX,565,205),V(310,156,148),g.bark,true);
    for(double side:{-1.,1.})
    {
        const V base(axisX+side*142,295,301);
        g.wood.Rod(base,base+Right*1255,34,26,g.bark,9);
        g.bloom.Rod(base+Right*64+Up*39,base+Right*1190+Up*39,3,3,amber);
        g.bloom.Rod(V(axisX+side*120,483,224),V(axisX+side*120,483,149),7,3,jade);
    }
    mark(V(axisX,174,348),Right,East,jade);
    mark(V(axisX,733,348),Right,East,jade);
    mark(V(axisX,1440,348),Right,East,amber);

    // Vine carried by the existing tree at (-4100,3410). The overhead
    // branch is decorative like the mounts in Trail; the game owns grips.
    g.wood.Tube({{V(-4100,3410,856),117,129,g.bark},
        {V(-4240,2690,1095),92,103,g.bark},{V(axisX,2110,1211),68,48,g.moss},
        {V(-4920,1890,1225),14,22,g.moss}},10,East);
    g.Lamp(V(axisX,2110,439),490,530);

    // Rejoin Velis above the fork before the outer ring. The deck is open
    // on all sides for an early drop, an aimed shot or a climb from below.
    solid(g.wood,V(axisX,3720,415),V(684,1020,70),Dye(0x624935),true);
    for(double side:{-1.,1.})
    {
        const V start(axisX+side*323,3210,404);
        g.wood.Rod(start,start+Right*1020,38,28,g.bark,9);
        g.bloom.Rod(start+Right*40+Up*48,start+Right*985+Up*48,4,4,jade);
    }
    g.wood.Rod(V(-4100,3410,341),V(axisX,3500,380),88,61,g.bark,10);
    mark(V(axisX-213,3720,459),-East,Right,amber);
    mark(V(axisX,4100,459),Right,East,amber);
}
