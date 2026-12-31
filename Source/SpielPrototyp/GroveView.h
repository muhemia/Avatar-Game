#pragma once
#include "GroveMotion.h"

namespace GroveView
{
    inline constexpr double AimFov = 56., ReturnRate = 11., FollowRate = 32.;
    inline constexpr double MaxTrail = 35., ProbeRadius = 12.;
    inline constexpr double RestLength = 388., SpeedPullback = 34., AimZoom = 184.;

    // Exact first-order follower for a pivot moving linearly over this interval.
    inline double TrailWeight(double dt)
    {
        const double t = FollowRate*dt;
        return t > 0. ? -std::expm1(-t)/t : 1.;
    }

    struct Framing
    {
        double flow = 0., fov = 79., lean = 0.;
        void Update(double speed, double turnRate, double aim, double dt)
        {
            using GroveMotion::Blend;
            const double pace = std::fmin(1.,std::fmax(0.,(speed-650.)/(GroveMotion::Sprint-650.)));
            flow = Blend(flow,pace,12.,dt);
            lean = Blend(lean,std::fmin(1.,std::fmax(-1.,turnRate/125.))*pace,8.,dt);
            const double wide = GroveMotion::FieldOfView(speed);
            fov = Blend(fov,wide+(AimFov-wide)*aim,10.,dt);
        }
        double Length(double aim, double drive) const
        {
            return RestLength + SpeedPullback*flow + 14.*drive*(1.-aim) - AimZoom*aim;
        }
    };

    // Fraction of this frame's swept ray. Never interpolate through a corner in world space.
    inline double SafeReach(double previous, double clear, double dt)
    {
        if (clear <= previous || clear-previous < .001) return clear;
        return GroveMotion::Blend(previous,clear,ReturnRate,dt);
    }
}
