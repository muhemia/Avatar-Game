{
    using namespace GroveMotion;
    assert(VineCost(180.,40.,1.,1.)<VineCost(-70.,0.,-1.,-1.));
    assert(VineCost(120.,25.,1.,1.)<VineCost(120.,25.,0.,0.));
    for(int hz:{30,60,120})
    for(double rope:{400.,680.,800.,1120.,1450.})
    {
        Swing vine;
        const double top=rope+900.;
        assert(vine.Catch(290.,90.,950.,Sprint,top,rope));
        assert(!vine.Catch(0.,0.,610.,Sprint,top,rope));
        assert(!vine.Catch(0.,0.,top-220.,Sprint,top,rope));
        assert(std::abs(top-vine.radius*std::cos(vine.angle)-950.)<1.e-6);
        assert(vine.Release(true).y>vine.Release().y);
        assert(vine.Release(true).x<vine.Release().x);
        for(int tick=0;tick<6*hz;++tick)vine.Step(1./hz,0.,1.);
        assert(vine.radius==248.);
        for(int tick=0;tick<6*hz;++tick)vine.Step(1./hz,0.,-1.);
        assert(vine.radius==rope-133.);
        vine.speed=-450.;
        assert(vine.Release().x<0.);
        assert(std::abs(vine.Release().x)<=Sprint);
    }
    std::puts("PASS: anchor scoring, variable heights and lengths, reeling, upward and reverse release.");
}
