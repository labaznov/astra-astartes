#pragma once
#include "armour.hpp"
#include "relic.hpp"
// The elbow overlaps both moving shells, covering the armature.
void vambrace(F upper,F lower,double j){
    lathe(upper,{{.031,.163,.161},{.082,.182,.171},{.177,.179,.172},{.328,.202,.191},{.441,.183,.182}},blue);
    band(upper,.098,.184,.174,.017,deep);
    auto elbow=upper.at({j*.133,.021,.012}).ry(j*pi/2);
    cyl(elbow.o,elbow({0,0,.053}),.139,deep,0,26);
    cyl(elbow({0,0,.053}),elbow({0,0,.067}),.118,blue,0,26);
    bolt(elbow.at({0,0,.068}),.041,steel);
    band(lower,.316,.187,.186,.011,iron);
    band(lower,.089,.161,.158,.016,deep);
    for(double k:{-1.,1.}){
        auto rim=lower.ry(k*.74).at({0,.199,.166}).rx(.127);
        plate(rim,{.008,.105,.007},deep,.004);
        for(double s:{-1.,1.})bolt(rim.at({0,s*.081,.008}),.011);
    }
}
// Two cloth panels trail the buckle. The advancing thigh lifts the hem.
void tabard(F body,V hip,V *knees,double time){
    V start=body({0,-.441,.312});
    for(int i=0;i<2;i++){
        double j=i*2-1;
        V knee=knees[i];
        double kick=max(0.,knee.z-hip.z);
        double height=i?.624:.756;
        auto fold=[&](double u,double v){
            double edge=.016*sin(u*51.)+.024*sin(u*14.+j)+.006*sin(247.*u);
            double lag=sin(4.21*time-v*2.6);
            double x=j*(.008+.159*u+.074*v*u)+(.063*lag-.036)*v*v;
            double y=-height*v+edge*pow(max(0.,v),7.)+.118*kick*v*v;
            double z=(.048+.74*kick)*v+.032*sin(3.21*time-4.*v)*v;
            z+=.032*sin(11.*u+.81*lag*v)+.012*sin(22.*u+v*lag)+.047*(1-u);
            return V{x,y,z};
        };
        F anchor=F{start}.ry(atan2(body.z.x,body.z.z)*.57);
        patch(anchor,40,18,fold,V{.168,.021,.012},.33);
        for(double edge:{.026,.916}){
            patch(anchor,4,19,[&](double u,double v){return fold(edge+.029*u,v)+Z*.0018;},V{.36,.175,.057},.33);
        }
        for(int k=0;k<2;k++)
            patch(anchor,40,3,[&](double u,double v){return fold(u,.857+k*.046+.012*v)+Z*.0018;},brass,.33);
    }
}
V hinge(V shoulder,V wrist,double j){
    return bend(shoulder,wrist,{j*.56,-.63,-1.},.54,.59);
}
// Segmented knuckles with dark flexible gaps. The palm rolls beneath the
// casting in one continuous motion, retaining the original wrist centres.
void gauntlet(F hand,double j,double curl){
    auto start=mesh.size();
    auto palm=hand.at({-.022*curl,-.016*curl,.006});
    orb(palm,{.093,.099,.098},black,0,18);
    orb(palm.at({j*.044,-.009,-.038}),{.076,.113,.083},deep,0,16);
    auto back=palm.at({j*.093,-.012,-.039}).ry(j*1.72);
    plate(back,{.068,.095,.025},blue,.018);
    plate(back.at({0,.003,.022}),{.049,.081,.008},blue*.84,.006);
    for(double d:{-1.,1.})bolt(back.at({-.029,.065*d,.029}),.008,iron);
    for(int k=0;k<4;k++){
        double h=.076-.05*k;
        double taper=1.-abs(1.3-k)*.084;
        auto fist=palm.at({-.069,-.007,.043}).rx(.089);
        if(j>0){
            fist=palm.at({.069-.21*curl,.039*curl,.053-.055*curl})
                .rx(-1.57*curl).ry(-.12*curl);
        }
        auto finger=fist.at({0,h,.009*taper}).rx(.042*(k-1));
        double side=j>0?1.-2.*curl:-1.;
        for(int i=0;i<3;i++){
            double w=(.0315-.003*i)*taper;
            V armour=i==0?blue:blue*(1.12-.13*i);
            orb(finger,{.036*taper,.024,.039},black,0,10);
            plate(finger.at({side*.012,.0,.004}),{.028*taper,.023,w},armour,.011);
            plate(finger.at({side*.039*taper,0,.005}),{.003,.016,.017*taper},armour*.91,.002);
            if(i==0)bolt(finger.at({side*.042*taper,0,.002}).ry(side*pi/2),.006,iron);
            auto joint=finger.at({0,0,w});
            finger=joint.ry(-side*(i==0?.56:.85)).at({0,0,w-.002});
        }
    }
    auto thumb=palm.at({-j*.053,.081,.003}).rz(.38*j).ry(-.45*j);
    orb(thumb,{.039,.034,.078},iron,0,12);
    plate(thumb,{.04,.031,.061},blue,.017);
    plate(thumb.at({-.012*j,-.015,.078}).rx(.56),{.032,.029,.035},deep,.013);
    for(size_t k=start;k<mesh.size();++k)mesh[k].data[12]=j<0?1.81f:1.82f;
}
void arm(V shoulder,F grip,double j,double curl){
    auto wrist=grip({j*.064,-.037,-.043});
    auto elbow=hinge(shoulder,wrist,j);
    auto a=upright(elbow,shoulder),b=upright(wrist,elbow);
    vambrace(a,b,j);
    cyl(elbow,shoulder,.127,black);
    band(a,.225,.153,.157,.148,deep);
    for(int k=0;k<4;k++)band(a,.043+.026*k,.14,.136,.008,steel);
    orb(a,{.156,.146,.146},iron);
    cyl(elbow,wrist,.117,black);
    lathe(b,{{.013,.117,.117},{.061,.144,.144},{.289,.178,.174},{.349,.155,.16},{.365,.116,.121}},blue);
    band(b,.308,.181,.18,.023,deep);
    band(b,.037,.139,.139,.015,steel);
    for(int k=0;k<4;k++)band(b,.375+.019*k,.133,.134,.006,iron);
    auto hand=grip.at({j*.049,-.015,0});
    gauntlet(hand,j,curl);
}
// The last and following heel contacts set the phase. Each foothold is in world space.
struct Stride{
    double cycle=0,roll=0;
    // Integrated linear and cosine speed ramps. The boot coasts briefly at mid-pass.
    static double travel(double t){
        double ramp=.332;
        double v=1./(1.-ramp);
        if(t>.5)return 1.-travel(1.-t);
        if(t>=ramp)return v*(t-.5*ramp);
        return .5*v*mix(t*t/ramp,t-ramp/pi*sin(pi*t/ramp),.36);
    }
    V ankle;
    Stride(double f,double start,double next,double end,double side){
        cycle=f<next?(f-start)/(next-start):1.+(f-next)/(end-next);
        double h=cycle;
        double swing=travel(sat((h-1.012)/.988));
        double leave=smooth(.84,1.217,h)*(1.-smooth(1.217,1.698,h));
        double arrive=1.-smooth(.0,.219,h)+smooth(1.478,1.891,h);
        roll=.251*leave-.123*arrive;
        double pivot=roll>0?.382:-.241;
        double sole=.245;
        double fore=sole*sin(roll)+pivot*(1.-cos(roll));
        double rise=sole*cos(roll)+pivot*sin(roll);
        double air=pow(sin(pi*sat((h-1.074)/.926)),2);
        // Dorsiflex after the legs pass, then settle on the heel without moving the plant.
        double clearance=.033*smooth(1.404,1.661,h)*(1.-smooth(1.7,2.,h));
        double track=(mix(start,end,swing)-6.)*.046+.415;
        ankle={side*(.229+.013*air+fore*.099),rise+.071*air+clearance,track+fore*cos(.099)};
    }
};

// A continuous Hermite track keeps camera velocity through the shoulder pass.
struct Key{double t,p,v;};
double track(double t,initializer_list<Key> keys){
    auto a=keys.begin();
    for(auto b=a+1;b!=keys.end();++a,++b){
        if(t>b->t)continue;
        double dt=b->t-a->t,u=sat((t-a->t)/dt);
        return mix(a->p,b->p,u*u*(3-2*u))+dt*u*(1-u)*((1-u)*a->v-u*b->v);
    }
    return a->p;
}

// Pose of the skeleton, carried object and lens for one exposure.
struct Shot{
    double frame,time,phase,raise,blast,kick,age,z,tilt,tanhalf;
    V eye,aim,feet[2],muzzle,ray,trace,hip,joints[2];
    F body,weapon,head,wrists[2],pads[2];
    double rolls[2],hand,stature[7]={};
    Shot(double f,double lift,double since,double pass,double side,double level,float* steps):
        frame(f),time(f/24),raise(lift),age(since),z((f-6)*.046){
        double t=time;
        for(int i=0;i<2;++i){
            Stride leg(f,steps[i*3],steps[i*3+1],steps[i*3+2],i*2-1);
            feet[i]=leg.ankle;
            rolls[i]=leg.roll;
            if(!i)phase=leg.cycle;
        }
        double gait=phase*pi,u=frac(phase);
        double carry=sin(gait+.093);
        double stride=cos(gait);
        double absorption=exp(-pow((u-.135)/.174,2))+exp(-pow((u-1.135)/.174,2));
        double pulse=.5-.5*cos(tau*(u-.075));
        double wind=.004*sin(3.41*t)+.0027*sin(5.62*t);
        blast=age<0?0:exp(-age*1.54);
        kick=age<0?0:exp(-age*.53)*(1+sin(age*1.53-.93));
        double settle=.037*raise;
        hip={-.051*carry+wind,1.673+.038*pulse-.007*absorption-settle+wind,z};
        double twist=.094*stride+.008*sin(1.56*t);
        F pelvis=F{hip}.ry(twist).rz(-.023*carry);
        double advance=1.-.56*raise;
        double sway=sin(gait-.21);
        double bend=.115+.009*cos(gait*2-.92)+.077*raise-.076*kick;
        double lag=.006*sin(2.17*t)-.008*absorption;
        // A small turn follows the look over the shoulder, then comes back to centre.
        double attention=-.038*exp(-pow((f-104)/17.,2));
        body=F{hip+V{.005*sway,.563+lag,.044+.026*raise-.057*kick}}
            .ry(-.067*cos(gait+.039)*advance-.32*raise+.012*sin(t*1.74)+attention)
            .rz(.014*sway*advance-.037*raise+.017*kick).rx(bend);
        double reveal=smooth(2.82,3.8,t)*(1-smooth(4.08,4.68,t));
        double clearance=.013+.008*reveal;
        double glance=-.49*exp(-pow((f-97)/16.,2))+.198*exp(-pow((f-166)/23.,2));
        double alert=smooth(161,187,f);
        head=body.at({0,.657+clearance,.015})
            .ry(glance+.052*cos(gait-.056)*advance+alert*(.311+side*.4)+.04*sin(3.1*t))
            .rz(-.013*sway*advance)
            .rx(.037+.023*sin(gait*2+.57)-.082*smooth(3.61,5.48,t)+.084*alert-.034*kick);
        double retreat=track(t,{{0,-5.64,1.73},{2.8,0,1.94},{3.59,1.245,1.08},
            {4.43,2.053,1.12},{5.45,3.471,1.5},{7.26,4.995,.262},{8.5,5.249,.14},
            {10.5,5.382,.03},{12.7,5.323,-.079},{13.6,5.38,-.371},{15.1,4.13,-.78},
            {15.9,3.762,-.244},{17.98,3.282,-.135}});
        double x=track(t,{{0,1.33,-.09},{2.8,.622,-.126},{3.9,.347,-.36},
            {5.14,-.27,-.78},{7.34,-2.16,-.28},{8.37,-2.19,.25},
            {10.6,.096,.93},{12.25,1.01,.028},{15.1,-.347,-.58},
            {16.28,-.866,-.292},{17.98,-1.147,-.082}});
        double y=track(t,{{0,3.893,-.16},{2.76,3.208,-.046},{3.947,3.052,-.15},
            {4.91,2.657,-.77},{7.45,1.224,-.172},{9.52,.979,.052},
            {12.4,1.033,.089},{15.1,1.387,.254},
            {16.3,1.566,.076},{17.98,1.662,.046}});
        double tremor=.0017+.009*kick;
        eye={x+tremor*sin(t*37),y+.008*cos(t*2.7)+tremor*sin(t*53)-.012*absorption,z+retreat};
        double wide=smooth(4.43,7.23,t);
        tanhalf=.357+.038*wide+.067*(1-smooth(.39,3.28,t));
        double portrait=smooth(108.,131.,f)*(1.-smooth(132.,172.,f));
        tanhalf-=.076*portrait;
        double pitch=.253-.542*smooth(.52,2.98,t);
        V horizon{-.046+sin(.46*t)*.052,pitch,-1};
        double centre=track(t,{{0,2.785,0},{3.4,2.791,-.008},{4.32,2.744,-.174},
            {5.5,2.285,-.564},{7.22,1.57,-.03},{9.,1.56,.014},{12.8,1.615,.035},{15.1,1.98,.33},
            {16.,2.15,.095},{17.98,2.273,.041}});
        centre+=.011*portrait;
        V sight{-.022+.051*cos(1.08*t)-.088*raise,centre+.007*sin(4.7*t),z+.061};
        aim=unit(mix(unit(horizon),unit(sight-eye),smooth(2.75,3.81,t)));
        tilt=.013*sin(.873*t)+.039*sin(2.8*(t-2.89))*exp(-pow((t-3.23)/1.07,2))+.008*kick*sin(f);
        // Pelvis leads, shoulder counters, glove settles just after the opposite heel.
        double arc=cos(gait-.145);
        double pendulum=cos(gait-.216);
        double quiet=1.-smooth(182.,211.,f);
        double cradle=smooth(98.,129.,f);
        V rest=body({-.457-.008*sway,-.57+.293*cradle-.073*smooth(150.,191.,f)-.012*arc+.007*carry,.388-.054*pendulum*quiet+.018*cradle});
        V raised=body({-.187,.154,.423});
        double carryUp=smooth(.0,.84,raise);
        V handle=mix(rest,raised,carryUp)+V{-.012,.067,.088}*(4*carryUp*(1.-carryUp));
        V target=eye+V{side,level,0};
        double finish=smooth(347.,359.,f);
        V dir=unit(mix(body.dir({.913,-.221+.015*arc*quiet,.32}),unit(target-(handle+Y*.146)),raise));
        dir=F{}.ry(-.301*finish).rx(.128*finish).dir(dir);
        weapon=forward(handle-dir*(.086*kick),handle+dir).rx(-.059*kick).rz(-.116+.132*raise);
        muzzle=weapon(beacon);
        ray=unit(target-muzzle);
        trace=muzzle+ray*((eye.z-muzzle.z)/ray.z*(age+.26)/pass);
        // The gaze finds the threat before the shoulders turn to follow.
        V gaze=unit(target+Y*.236-head.o);
        V sightline=unit(mix(head.z,gaze,alert*.94));
        head=forward(head.o,head.o+sightline).rz((1.-alert)*.014*sway+.022*raise);
        wrists[0]=weapon.at({-.014,-.022,0});
        F support=weapon.at({.025,-.073+.018*raise,.837-.43*raise});
        hand=.206+.157*pendulum*quiet;
        V free=body({.646+.009*carry,-.688+quiet*(.026*arc+.016*arc*arc),hand});
        double reach=cradle;
        double crossing=4.*reach*(1.-reach);
        V pos=mix(free,support.o,reach)+V{.005,.087,.102}*crossing;
        wrists[1]=F{pos}.ry(-.23*(1-reach)+atan2(weapon.z.x,weapon.z.z)*reach)
            .rx((1.-reach)*(.89-.102*arc*quiet)-asin(weapon.z.y)*reach).rz(-.14+.024*reach+.132*raise);
        for(int i=0;i<2;i++){
            double j=i*2-1;
            joints[i]=pelvis({j*.204,0,0});
            double lean=i?cradle*(1.-raise):0.;
            pads[i]=body.at({j*.523-.023*lean,.301+j*.008*sway-.053*lean,.004+.054*raise-j*.009*arc+.143*lean})
                .rz(j*(-.062-.071*raise-.011*sway)).rx(.081+.081*raise+j*.023*arc);
        }
    }
    void actor(){
        double left=1e5,right=-1e5;
        V knees[2];
        for(int i=0;i<2;i++){
            double j=i*2-1;
            V knee=leg(joints[i],feet[i],j,rolls[i]);
            knees[i]=knee;
            if(!i)stature[4]=knee.y;
            arm(pads[i].o,wrists[i],j,i?smooth(98.,129.,frame):0.);
            auto first=mesh.size();
            pad(pads[i],j);
            umbilical(body,pads[i],j);
            for(auto k=first;k<mesh.size();++k){
                left=min(left,double(mesh[k].data[0]));right=max(right,double(mesh[k].data[0]));
            }
        }
        stature[1]=right-left;
        stature[3]=body({0,-.39,.297}).y;
        auto shoulder=mesh.size();
        torso(body);
        for(auto k=shoulder;k<mesh.size();++k)stature[5]=max(stature[5],double(mesh[k].data[1]));
        tabard(body,hip,knees,time);
        pack(body.at({0,.282,-.376}));
        auto first=mesh.size();
        helmet(head);
        resize(first,head,{.789,.862,.875});
        double bottom=1e5;
        left=1e5;right=-1e5;
        for(auto k=first;k<mesh.size();++k){
            double y=mesh[k].data[1];
            stature[0]=max(stature[0],y);
            bottom=min(bottom,y);
            auto &v=mesh[k].data;
            double local=dot(V{v[0],v[1],v[2]}-head.o,head.x);
            left=min(left,local);right=max(right,local);
        }
        stature[6]=right-left;
        stature[2]=stature[0]-bottom;
        prop(weapon);
    }
};
