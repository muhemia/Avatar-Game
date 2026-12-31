#include <initializer_list>
#include "../Source/SpielPrototyp/GroveMotion.h"
#include "../Source/SpielPrototyp/GroveView.h"
#include "../Source/SpielPrototyp/GroveParkour.h"
#include <cassert>
#include <cstdio>

int main()
{
    using namespace GroveMotion;
    using namespace Parkour;
#include "Vines.inl"
    assert(Flip(1.,0.)==Front && Flip(-1.,0.)==Back && Flip(0.,-1.)==Side && Flip(.707,.707)==Diagonal);
    assert(!RollLanding(100.,1500.) && !RollLanding(157.,920.) && RollLanding(300.,1250.) && RollLanding(440.,1540.));
    assert(RiseHeight(625.)==0. && RiseHeight(Peak)<=425.);
    Flight flight;
    assert(flight.Jump() && !flight.Jump());
    flight.Kick();
    assert(flight.Jump() && !flight.Jump());
    flight.Kick();
    assert(!flight.Jump() && flight.CanKick());
    flight.Kick();
    assert(!flight.CanKick());
    for(int angle=-90;angle<=90;++angle)
    {
        const double a=angle*.017453292519943295;
        const bool ok=CanRun(Peak,std::sin(a),std::cos(a),0.,true);
        if(angle>=-10 && angle<=41)assert(ok);
        if(angle>=45 || angle< -15)assert(!ok);
    }
    assert(CanRun(Peak,.71,.70,0.,true,true) && !CanRun(Peak,.71,.70,0.,true));
    assert(!CanRun(Peak,.98,.15,0.,true,true));
    assert(!CanRun(Run,0.,1.,0.,true) && !CanRun(Sprint,0.,1.,0.,false));
    for(int hz:{30,60,120})
    {
        Rhythm chain;
        double v=chain.Earn(Link::Roll,Sprint);
        assert(v>Sprint && chain.Earn(Link::Wall,v)==v);
        for(int i=0;i<hz;++i)chain.Tick(1./hz,v,false);
        assert(chain.Earn(Link::Roll,v)==v);
        for(Link link:{Link::Wall,Link::Transfer,Link::Vine,Link::Slide})
        {
            v=chain.Earn(link,v);
            assert(v<=Peak);
            for(int i=0;i<hz;++i)chain.Tick(1./hz,v,false);
        }
        assert(v==Peak && chain.count==5);
        chain.Tick(.01,v,true);
        assert(!chain.count);
        Swing pendulum;
        assert(pendulum.Catch(280,0,180,Peak));
        assert(pendulum.Release().x==Peak);
    }
    std::puts("PASS: double jump, recharge limit, 181 wall angles, flips, chain cap and vine carry.");
    assert(FieldOfView(0) == 79 && FieldOfView(Run) == 79);
    assert(FieldOfView(Sprint) == 103 && FieldOfView(3 * Sprint) == 103);
    for (int p = 1; p < 4000; ++p)
        assert(FieldOfView(p-1) <= FieldOfView(p));

    for (int Hz : {30, 60, 120, 144, 240})
    {
        double fov = 79;
        for (int i = 0; i < Hz; ++i) fov = Blend(fov, 103, 5, 1.0 / Hz);
        assert(std::abs(fov - Blend(79, 103, 5, 1)) < 1.e-9);
    }
    const double fullTime=Run/2130.+(FastRun-Run)/900.+(LongSprint-FastRun)/103.+(Sprint-LongSprint)/63.;
    assert(Accelerate(0.,Run,2.)==Run && Accelerate(Sprint,Run,1.)==Sprint);
    assert(std::abs(Accelerate(0.,Sprint,fullTime)-Sprint)<1.e-8);
    assert(Accelerate(0.,Sprint,fullTime-.001)<Sprint);
    assert(Accelerate(0.,Sprint,0.)==0.);
    for(int hz : {24,30,50,60,90,120,144,240})
    {
        const double dt=1./hz;
        GroveView::Framing view;
        double speed=0., coast=0., trail=0., reach=1.;
        for(int i=0;i<hz;++i)
        {
            speed=Accelerate(speed,Sprint,dt);
            view.Update(Sprint,125.,0.,dt);
            trail=trail*std::exp(-GroveView::FollowRate*dt)-600.*dt*GroveView::TrailWeight(dt);
            if(i==0) reach=GroveView::SafeReach(reach,.2,dt);
            assert(reach>=.2 && reach<=1.);
            if(i==1) assert(reach>.2 && reach<.5);
            reach=GroveView::SafeReach(reach,1.,dt);
        }
        assert(reach==1. && GroveView::SafeReach(reach,.1,dt)==.1);
        assert(std::abs(speed-Accelerate(0.,Sprint,1.))<1.e-8);
        assert(std::abs(trail+600./GroveView::FollowRate)<1.e-8);
        assert(std::abs(view.fov-Blend(79.,103.,10.,1.))<1.e-8);
        assert(view.lean>.99 && view.Length(0.,0.)>421.);
        coast=speed;
        for(int i=0;i<hz;++i)
        {
            view.Update(0.,0.,1.,dt);
            coast=Steer(coast,coast,0.,1.,true,false,2150.,dt).speed;
        }
        assert(std::abs(coast-speed)<1.e-8 && std::abs(view.fov-56.)<.01);
    }
    const auto turn=[](double inertia){return Steer(Sprint,Sprint,1.57,inertia,true,false,2150.,SimulationStep);};
    assert(turn(0.).angle>turn(1.).angle && turn(1.).angle>turn(1.25).angle);
    assert(turn(1.).speed<Sprint && turn(0.).speed==Sprint);
    assert(Brake(Sprint,0.,.1)<Brake(Sprint,1.,.1) && Brake(Sprint,1.,.1)<Brake(Sprint,1.25,.1));
    assert(Brake(15.,1.,.1)==0.);
    assert(Steer(Sprint,Sprint,.04,1.,true,false,2150.,.02).speed==Sprint);
    assert(Steer(Sprint,Run,.9,1.,false,false,2150.,.02).speed==Sprint);
    assert(Steer(1255.,Run,-1.,1.,true,true,2150.,.02).speed==1255.);
    for(double inertia : {0.,1.,1.25})
    {
        double reference=0.;
        for(int hz : {30,60,120,144,240})
        {
            double speed=Sprint;
            for(int i=0;i<hz;++i)
            {
                double remaining=1./hz;
                while(remaining>1.e-10)
                {
                    double step=std::fmin(SimulationStep,remaining);
                    speed=Brake(speed,inertia,step);
                    remaining-=step;
                }
                if(i==hz/3-1 && hz==30) reference=speed;
                if(i==hz/3-1) assert(std::abs(speed-reference)<.2);
            }
            assert(speed==0.);
        }
    }
    Planar k{}, right{}, left{};
    assert(!TryKick({Sprint,0}, {1,0}, {-1,0}, k));
    assert(!TryKick({0,0}, {1,0}, {-1,0}, k));
    assert(!TryKick({0,500}, {1,0}, {-1,0}, k));
    assert(!TryKick({Sprint,120}, {0,0}, {-1,0}, k));
    assert(TryKick({Sprint,0}, {1,0}, {0,1}, right));
    assert(TryKick({Sprint,0}, {1,0}, {0,-1}, left));
    assert(right.x == left.x && right.y == -left.y && right.x > 0 && right.y > 0);
    assert(!TryKick({12,15}, {1,0}, {0,0}, k));

    int samples = 0;
    for (int i = 0; i < 360; ++i)
    for (int j = 0; j < 360; j += 5)
    {
        const double a = i * 0.017453292519943295;
        const double b = j * 0.017453292519943295;
        const Planar n{std::cos(a), std::sin(a)};
        const Planar v{Sprint*std::cos(b), Sprint*std::sin(b)};
        const bool valid = TryKick(v,{std::cos(b),std::sin(b)},n,k);
        if (std::abs(std::sin(b-a)) < .49) assert(!valid);
        if (std::abs(std::sin(b-a)) > .55) assert(valid);
        if (!valid) continue;
        assert(std::abs(std::hypot(k.x,k.y)-Sprint) < 1.e-8);
        assert(k.x*n.x + k.y*n.y > 0);
        ++samples;
    }
    const double g = 980. * GravityScale;
    const double apex = JumpSpeed*JumpSpeed/(2*g);
    const double airTime = 2*JumpSpeed/g;
    // Ballistic approximation. Clearance at both edges of the fallen log,
    // with an allowance for capsule radius and one frame at 30 Hz.
    for (double d : {440.-45.-38.-Sprint/30., 440.+45.+38.})
    {
        const double t = d / Sprint;
        assert(JumpSpeed*t - .5*g*t*t > 72.);
    }
    Swing arc;
    assert(!arc.Catch(500,0,240,Sprint));
    assert(!arc.Catch(300,280,240,Sprint));
    assert(arc.Catch(300,0,94,Sprint));
    assert(arc.Catch(0,0,94,0));
    for(int hz : {30,60,120,240})
    {
        double speed=0.;
        int count=0,fast=0;
        while(speed < Sprint && count < 14*hz)
        {
            speed=Accelerate(speed,Sprint,1./hz);
            ++count; if(speed>=1250. && fast==0)fast=count;
        }
        assert(fast/double(hz)>.85 && fast/double(hz)<1.1);
        assert(count/double(hz) > 9. && count/double(hz)<10.3);
    }
    for (int i=0;i<1200;i++)arc.Step(1./120.);
    assert(arc.speed==0 && arc.angle==0);
    for(int i=0;i<300;i++)arc.Step(1./120.,0.,1.);
    assert(arc.radius==248.);
    Swing high;
    assert(high.Catch(0.,0.,670.,Sprint));
    for(int tick=0;tick<200;++tick)
    {
        const double before=high.speed;
        high.Step(1./120.,1.);
        assert(std::abs(high.angle)<1.53);
        if(before>0 && high.speed<0)assert(before<45.);
    }
    for(int i=0;i<300;i++)arc.Step(1./120.,0.,-1.);
    assert(arc.radius==AnchorZ-303.);
    for (double z : {110., 240., 365.})
    for (double speed : {0., Run, 1020., Sprint})
    for (double offset : {-100., 0., 250., GripRange})
    {
        assert(arc.Catch(offset,40,z,speed));
        assert(std::abs(arc.radius*std::sin(arc.angle)+offset) < 1.e-6);
        assert(std::abs(AnchorZ-arc.radius*std::cos(arc.angle)-z) < 1.e-6);
        // A grab from rest does not launch by itself. Pump before departure.
        for(int i=0;i<360 && arc.angle<.28;++i)
        {
            arc.Step(1./120.,1.);
            assert(AnchorZ-arc.radius*std::cos(arc.angle)>99.);
        }
        assert(arc.angle>=.28);
        const auto exit = arc.Release();
        assert(std::abs(exit.x) >= speed && exit.y > 0 && exit.y <= JumpSpeed);
    }
    assert(Sprint * airTime < 2600.);
    assert(airTime < 0.7 && apex > 150 && apex < 165);
    std::printf("PASS: acceleration, brake, turns, coasting, camera recovery. 1s %.3f km/h, sprint %.3f s.\n",Accelerate(0.,Sprint,1.)*.036,fullTime);
    std::printf("PASS: %d side kicks, frontal rejection, manual grip, climb, swing, FOV, clearance. Apex %.1f cm, flight %.3f s.\n",
                samples, apex, airTime);
}
