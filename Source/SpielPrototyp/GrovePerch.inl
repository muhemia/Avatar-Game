    // Side limb on the mushroom tree, clear of the main running lane.
    {
        const C limb=Dye(0x573d30),tipColor=Dye(0x6a7645);
        g.wood.Tube({{V(-9030,-725,316),78,72,limb},{V(-8960,-485,396),62,53,limb},
            {V(-8910,-300,420),55,34,tipColor},{V(-8900,-172,432),42,21,tipColor}},12,East);
        g.Box(V(-8910,-292,424),V(96,216,58),true);
        g.wood.Rod(V(-8930,-355,406),V(-8770,-253,483),19,3,limb);
        for(int i=0;i<5;++i)
            g.bloom.Oval(V(-8860+i*21,-308+i*13,442+i*10),V(7,6,6),Dye(0x8bf7cd,.6),5,3);
    }
