#pragma once

// Runtime and tests share this small, engine-independent part of the controller.
// All distances in centimetres, time in seconds.
#include <cmath>

namespace GroveMotion
{
    inline constexpr double Run = 625.0;
    inline constexpr double Sprint = 1920.0;
    inline constexpr double Peak = 2700.; // 97.2 km/h, earned through parkour
    inline constexpr double JumpSpeed = 920.0;
    inline constexpr double GravityScale = 2.75;
    inline constexpr double FastRun = 1250., LongSprint = 1610.;
    inline constexpr double SimulationStep = 1. / 120.;
    inline constexpr double SlideMin = 355., SlideBufferSeconds = .25, SlideSteer = .25;
    inline constexpr double GripBufferSeconds = .55, ImpactWindow = .18;
    inline constexpr double AirThrust = .64, AirTurn = 2.78, SlideTurn = 2.45;
    inline constexpr double ReverseDot = -.56;
    inline double Acceleration(double speed)
    {
        return speed < Run ? 2130. : speed < FastRun ? 900. : speed < LongSprint ? 103. : 63.;
    }
    // Spend only the time up to each boundary at the old acceleration.
    inline double Accelerate(double speed, double limit, double dt)
    {
        while (dt > 0. && speed < limit)
        {
            const double edge = speed < Run ? Run : speed < FastRun ? FastRun : speed < LongSprint ? LongSprint : limit;
            const double end = std::fmin(edge, limit);
            const double a = Acceleration(speed);
            const double duration = (end - speed) / a;
            if (dt < duration) return speed + a * dt;
            speed = end;
            dt -= duration;
        }
        return speed;
    }

    inline double Smooth(double start, double end, double x)
    {
        const double t = std::fmax(0., std::fmin(1., (x-start)/(end-start)));
        return t*t*(3.-2.*t);
    }

    inline double Brake(double speed, double inertia, double dt)
    {
        const auto rate = [inertia](double v){return 3100.-800.*inertia*Smooth(650.,Sprint,v);};
        return std::fmax(0., speed - dt*rate(speed-.5*dt*rate(speed)));
    }

    struct Steering { double speed, angle; };
    // Called once per physics substep. Keep Unreal responsible for contacts and reversals.
    inline Steering Steer(double speed, double limit, double angle, double inertia,
                          bool ground, bool slide, double braking, double dt)
    {
        const double flow = inertia*Smooth(Run,Sprint,speed);
        const double maxTurn = (ground ? (slide ? SlideTurn : 8.6-5.3*flow) : AirTurn)*dt;
        const double turn = std::fmax(-maxTurn, std::fmin(maxTurn,angle));
        if (!slide)
        {
            if (speed < limit) speed = Accelerate(speed,limit,dt*(ground ? 1. : AirThrust));
            else if (ground) speed = std::fmax(limit,speed-dt*braking);
            if (ground)
                speed *= std::exp(-.28*flow*std::abs(turn)*Smooth(.08,1.,1.-std::cos(angle)));
        }
        return {speed,turn};
    }

    inline constexpr double JumpBuffer = 0.125;
    inline constexpr double KickLock = 0.22;
    inline constexpr double StartX = -10200.0;
    inline constexpr double StartHeight = 118.0;
    inline constexpr double ResetBelow = -950.0;
    inline constexpr double VineX[] = {-5600., -1250., 180., 5530., 6960., -7810., -6250., -4680., -5640., -4100., 2030., 3730.};
    inline constexpr double VineY[] = {0,0,0,0,0,-2270,-2270,-2270,2540,2540,2670,2670};
    inline constexpr double AnchorZ = 970.;
    inline constexpr double GripRange = 455.;
    inline constexpr double ReleaseAngle = 0.42;
    inline constexpr double SlideSeconds = 0.82;

    inline double Blend(double current, double target, double rate, double dt)
    {
        return dt <= 0.0 ? current : target + (current - target) * std::exp(-rate * dt);
    }

    inline double FieldOfView(double planarSpeed)
    {
        double t = (planarSpeed - Run) / (Sprint - Run);
        t = t < 0.0 ? 0.0 : (t > 1.0 ? 1.0 : t);
        return 79.0 + 24.0 * t * t * (3.0 - 2.0 * t);
    }

    struct Planar { double x, y; };

    // Test both intent and actual travel. Collision can already have removed
    // all inward velocity by the time the jump buffer is evaluated.
    inline bool TryKick(Planar velocity, Planar aim, Planar wallNormal, Planar& push)
    {
        const double n = std::sqrt(wallNormal.x*wallNormal.x + wallNormal.y*wallNormal.y);
        if (n < 1.e-6) return false;
        const double nx = wallNormal.x/n, ny = wallNormal.y/n;
        const double speed = std::sqrt(velocity.x*velocity.x + velocity.y*velocity.y);
        const double magnitude = speed < Run ? Run : speed;
        const double steering = -aim.x*ny + aim.y*nx;
        const double along = -velocity.x*ny + velocity.y*nx;
        if (std::abs(along) < 0.5 * magnitude || aim.x*nx + aim.y*ny < -0.86)
            return false;
        const double tangent = std::abs(steering) > 0.5
            ? std::copysign(0.83, steering) : std::copysign(0.83, along);
        const double out = std::sqrt(1.0 - tangent*tangent);
        push = { magnitude*(out*nx - tangent*ny), magnitude*(out*ny + tangent*nx) };
        return true;
    }

    // Lower wins. Lateral misses cost more than an anchor directly ahead.
    // Look and input alignment break ties even while the runner is coasting.
    inline double VineCost(double ahead,double side,double look,double wish)
    {
        return std::hypot(ahead,1.35*side)+std::fmax(0.,-ahead)*1.3-85.*look-95.*wish;
    }

    // Swing in the vertical plane of travel. The grip adapts to jump height
    // so attaching never teleports the character to a fixed point on the vine.
    struct Swing
    {
        double radius = 0., angle = 0., speed = 0., entry = 0.;
        double limit = 667.;

        bool Catch(double forward, double lateral, double height, double approach,
                   double top=AnchorZ,double length=800.)
        {
            const double drop=top-height;
            if (forward < -215. || forward > GripRange || std::abs(lateral) > 265.
                || length<400. || drop>length+260. || drop<235.)
                return false;
            radius = std::hypot(forward,drop);
            angle = std::atan2(-forward,drop);
            limit = length-133.;
            elapsed = 0.;
            speed = entry = std::fmin(Peak,approach);
            return true;
        }

        // A pendulum has no automatic dismount. A short catch takes up
        // slack, the player may then reel in or pay out the vine.
        double elapsed=0.;
        void Step(double dt,double pump=0.,double climb=0.)
        {
            elapsed+=dt;
            if(radius>limit)radius=Blend(radius,limit,14.,dt);
            if(climb>=0. || radius<limit)
            {
                radius-=dt*climb*258.;
                if(climb<0.)radius=std::fmin(radius,limit);
            }
            radius=std::fmax(radius,248.);
            speed+=(-980.*GravityScale*std::sin(angle)+pump*740.*std::cos(angle))*dt;
            speed*=std::exp(-.10*dt);
            speed=std::fmin(Sprint*1.12,std::fmax(-Sprint*1.12,speed));
            // Dissipate outward travel progressively as the vine approaches horizontal.
            if(angle*speed>0. && std::abs(angle)>.94)
            {
                const double room=std::fmax(.001,1.52-std::abs(angle));
                const double strain=std::abs(angle)-.94;
                speed*=std::exp(-dt*std::abs(speed)*strain/(.46*radius*room));
            }
            angle+=speed*dt/radius;
        }
        Planar Release(bool upward=false) const
        {
            // A well-timed first arc carries the take-off speed. Hanging for
            // several cycles gradually gives up this assistance.
            const double carry=entry*(1.-Smooth(1.7,4.7,elapsed));
            const double coast=std::fmax(890.,carry);
            const double forward=std::fmin(std::fmax(Sprint,carry),std::fmax(coast,std::abs(speed)*std::cos(angle)));
            const double rise=speed*std::sin(angle);
            const double boost=std::fmin(JumpSpeed,std::fmax(790.,rise+210.));
            const double signedSpeed=speed < -170.?-forward:forward;
            if(upward)return {signedSpeed*.69,boost+225.};
            return {signedSpeed,boost};
        }
    };
}
