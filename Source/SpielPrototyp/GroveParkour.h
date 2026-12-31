#pragma once
#include "GroveMotion.h"

namespace Parkour
{
    constexpr double AirImpulse=875., WallDuration=1.16, WallGravity=.145;
    constexpr double RunMin=810., ChainTime=4.5;
    enum class Link { None, Roll, Wall, Transfer, Vine, Slide };
    enum TrickId { Still, WallSpin, Vault, Cork, Twist, Front, Back, Side, Diagonal, Roll, Reach };
    inline int Flip(double forward, double side)
    {
        if(std::abs(side)>.9) return Side;
        if(std::abs(side)>.37) return Diagonal;
        return forward<-.4 ? Back : Front;
    }

    inline bool CanRun(double speed,double inward,double wishAlong,double vy,bool sprint,bool transfer=false)
    {
        return sprint && speed>=RunMin && inward>=-.22 && inward<=(transfer?.74:.69) &&
               wishAlong>.63 && vy<=450. && vy> -760.;
    }

    inline bool RollLanding(double drop,double impact)
    {
        return drop>=295. && impact>=1180.;
    }
    inline double RiseHeight(double approach)
    {
        return approach<940.?0.:std::fmin(425.,180.+.14*(approach-940.));
    }

    struct Flight
    {
        bool air=true, restored=false;
        int kicks=0;
        bool Jump()
        {
            if(!air) return false;
            air=false;
            return true;
        }
        bool CanKick() const { return kicks<3; }
        void Kick()
        {
            ++kicks;
            if(!air && !restored){air=true;restored=true;}
        }
    };

    // Boost is actual velocity. No hidden target speed can refill losses after an impact.
    struct Rhythm
    {
        int count=0;
        double time=0., flash=0., distance=0.;
        Link last=Link::None;
        void Tick(double dt,double speed,bool interrupted)
        {
            flash=std::fmax(0.,flash-dt);
            distance+=speed*dt;
            time-=dt;
            if(interrupted || time<=0.) { count=0; last=Link::None; time=0.; }
        }
        double Earn(Link kind,double speed)
        {
            if(speed<720. || kind==Link::None || (count && distance<300.))return speed;
            // Flat jump repetitions, repeated slides and the same wall cannot stack.
            if(last==kind && kind!=Link::Transfer && kind!=Link::Vine) return speed;
            const double reward=kind==Link::Transfer?255.:kind==Link::Wall?195.:
                kind==Link::Vine?180.:kind==Link::Slide?110.:125.;
            ++count;
            time=ChainTime; flash=.65; distance=0.; last=kind;
            return std::fmin(GroveMotion::Peak,speed+reward+std::fmin(55.,(count-1)*15.));
        }
    };
}
