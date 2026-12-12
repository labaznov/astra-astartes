#pragma once
#include "shape.hpp"
#include "runoff.hpp"
V basalt{.035,.04,.043},ash{.075,.078,.073},ember{3,.32,.022},acid{.27,1.34,.009};
// Broken volcanic prisms, with stratified rubble around their bases.
void shard(V origin,double w,double h,double lean,int n,V pigment){
    V ring[16],next[16];
    double angle=rnd(),b=rnd(.45,1.52);
    for(int k=0;k<4;k++){
        double t=k==0?-.21:k==1?.36:k==2?.846:1.04;
        for(int i=0;i<n;i++){
            double a=angle+tau*i/n;
            double radius=w*rnd(.76,1.1)*(k==3?.29:k==2?.64:1);
            next[i]=origin+V{sin(a)*radius+t*lean,h*(t+rnd(-.122,.095)),cos(a)*radius*b+t*.076*h};
        }
        if(k)for(int i=0;i<n;i++){
            int u=(i+1)%n;
            quad(ring[i],ring[u],next[u],next[i],pigment*rnd(.67,1.27),3);
        }
        copy(next,next+n,ring);
    }
    for(int i=2;i<n;i++)tri(ring[0],ring[i-1],ring[i],pigment,3);
}
// Blast furnaces and fractured refinery stacks on the rim of the caldera.
void foundry(F f,double w,double h){
    V rust{.082,.054,.04};
    int steps=8+int(rnd(2,7));
    for(int k=0;k<steps;k++){
        double y=h*k/steps;
        double r=w*(.98-.36*k/steps);
        plate(f.at({0,y,0}),{r,h*.54/steps,r*.83},k%3?iron:rust,.092,3);
        plate(f.at({0,y+h*.418/steps,0}),{r*1.11,h*.063/steps,r},basalt,.031,3);
        for(int i=0;i<6;i++)if(rnd()<.42){
            plate(f.at({r*(i-2.5)*.298,y,.84*r}),{r*rnd(.031,.099),h*.071/steps,.022},ember*rnd(.077,1.42),.012,1.25);
        }
    }
    for(int k=0;k<6;k++){
        V o=f({w*rnd(-.62,.62),h*.81,w*rnd(-.46,.46)});
        double l=rnd(.16,.55)*h,r=rnd(.047,.14)*w;
        cyl(o,o+f.y*l,r,iron,3,9,r*.68);
        for(int i=0;i<3;i++)cyl(o+f.y*(l*(.52+i*.19)),o+f.y*(l*(.54+i*.19)),r,rust,3,9);
    }
    for(double j:{-1.,1.}){
        double x=.89*j*w;
        cyl(f({x,0,0}),f({x,h*.84,0}),w*.219,basalt,3,10);
        cyl(f({x,h*.83,0}),f({x*1.77,h*.83,0}),w*.191,rust,3,10);
        for(int k=0;k<7;k++){
            double y=k*h*.117;
            cyl(f({x,y,.39*w}),f({x*.669,y+h*.12,.91*w}),w*.047,iron,3,7);
        }
    }
}
void ruin(F f,double w){
    for(int k=0;k<6;k++){
        auto g=f.at({k*.36*w,0,0});
        plate(g.at({0,0,0}),{.18*w,.21*w,.081*w},iron,.045,3);
        for(double j:{-1.,1.}){
            plate(g.at({0,j*.199*w,0}),{.181*w,.027*w,.122*w},basalt,.013,3);
            cyl(g({-.157*w,-.165*j*w,.09*w}),g({.157*w,.165*j*w,.09*w}),.011*w,steel,3,5);
        }
    }
}
void land(){
    engine.seed(12683);
    for(int i=0;i<410;i++){
        double x=rnd(-115,115),z=rnd(-163,-44);
        double h=(rnd(7,28)+12*sin(x*.103)+5*sin(x*.44))*(x>0&&x<43?.237:.46);
        shard({x,-3,z},rnd(2,12),h,-h*rnd(.05,.46),8,basalt);
    }
    for(double j:{-1.,1.}){
        for(int i=0;i<180;i++){
            double x=rnd(7,73),z=rnd(-63,51);
            double h=x*rnd(.053,.43)*(j>0&&z<0?.59:1.);
            shard({j*x,-.5,z},rnd(1.3,4.2),h,-h*rnd(.04,.48),7,basalt);
        }
        for(int k=0;k<29;k++){
            double z=rnd(-79,39);
            double distance=rnd(13,42);
            auto f=F{{j*distance,-1.69,z}}.ry(rnd(-.78,.78)).rz(rnd(-.18,.18));
            foundry(f,rnd(1.11,4.1),distance*rnd(.25,.68));
        }
        for(int k=0;k<340;k++){
            double x=rnd(2.56,13),z=rnd(-34,49);
            double h=(x-2)*rnd(.042,.461);
            shard({j*x,-.14,z},rnd(.28,1.5),h,-h*rnd(.09,.49),7,basalt);
        }
        for(int k=0;k<1500;k++){
            double x=rnd(1.3,7),r=rnd(.038,.41)*min(1.,x-1.09);
            shard({j*x,-r*.31,rnd(-18,50)},r,r*rnd(.55,2.15),-r*.41,6,ash);
        }
        for(int k=0;k<25;k++){
            auto beam=F{{j*rnd(3.43,8.25),rnd(-.45,.42),rnd(-27,52)}}.ry(rnd(-1.5,1.5)).rz(j*rnd(-1.94,1.51));
            if(j<0&&beam.o.z>7)beam.o.x-=5.8;
            ruin(beam,rnd(.67,1.61));
        }
    }
    for(int k=0;k<34;k++){
        double x=rnd(-41,29);
        auto f=F{{x,-.75,rnd(-69,-41)}}.ry(rnd(-.52,.62)).rz(rnd(-.16,.22));
        foundry(f,rnd(.92,3.54),rnd(3,10.3)+(x<0?abs(x)*.28:0.));
    }
    for(int k=0;k<1150;k++){
        double x=rnd(-2,2);
        if(abs(x)<.57)continue;
        shard({x,-.013,rnd(-14,50)},rnd(.025,.119),rnd(.031,.126),.015,5,basalt);
    }
}
void streak(V a,V b,V eye,double radius,V color,double mode=4){
    V tangent=unit(cross(b-a,a-eye))*radius;
    auto vertex=[&](V p,double u,double v){return Vertex(p,Y,color,{u,v,0},mode);};
    auto p=vertex(a-tangent,-1,0),q=vertex(a+tangent,1,0);
    auto r=vertex(b+tangent,1,1),s=vertex(b-tangent,-1,1);
    mesh.insert(mesh.end(),{p,q,r,p,r,s});
}
void lightning(V a,V b,double r,V eye,double light,int depth){
    V last=a;
    for(int i=1;i<=16;i++){
        V p=mix(a,b,i/16.)+V{rnd(-r,r),rnd(-.43*r,.43*r),0};
        streak(last,p,eye,r*.054,V{1.46,2.21,2.86}*light);
        if(depth&&i%5==1)lightning(last,last+V{rnd(-7,7),rnd(-9,-4),0},r*.456,eye,light*.41,depth-1);
        last=p;
    }
}
float tracks[2048];
// Tiny low sheets break out from either edge of a landing sole.
void spray(Shot &s){
    for(int i=0;i<2;++i){
        double age=frac((s.phase-i)*.5)*2.;
        if(age>.51)continue;
        engine.seed(675+i+int(s.frame/39.));
        for(int k=0;k<216;k++){
            double angle=rnd(-pi,pi);
            double u=(age-rnd(0,.086))/.4;
            if(u<=0||u>=1)continue;
            double radius=rnd(.081,.324);
            V start{s.feet[i].x+.17*sin(angle),.003,s.feet[i].z+.072+.31*cos(angle)};
            V slope{sin(angle)*radius,0,cos(angle)*radius};
            V p=start+slope*sqrt(u)+Y*(u*(1-u)*rnd(.091,.423));
            streak(p,p+slope*.036+Y*(.006*(1.-2*u)),s.eye,rnd(.0007,.0024),V{.392,.515,.281}*(1-u),4);
        }
    }
}
void atmosphere(Shot &s,double storm,double region){
    engine.seed(341);
    // Perspective streaks travel in a repeating volume, depth tested against the scene.
    for(int i=0;i<25700;i++){
        double x=rnd(-12,12),h=rnd(),z=rnd(0,24),v=rnd(7,14);
        double y=frac(h-s.time*v/11)*11;
        double d=frac((z+s.eye.z)/24)*24;
        double wind=rnd(.81,1.72);
        V p={x-y*wind/v,y,s.eye.z-d};
        if(i<2048)tracks[i]=x;
        double size=min(.00068*d,rnd(.00035,.00119)+d*.000146);
        double power=rnd(.046,.342)*(.3+.7*smooth(.22,1.26,d))*(1-smooth(5,24,d)*.78);
        double shutter=min(rnd(.006,.013),.078*d/v);
        if(abs(x-s.eye.x)>d*1.44+3||d<.26)continue;
        streak(p,p+V{-wind,v,0}*shutter,s.eye,size,acid*power,5);
    }
    for(int i=0;i<2610;i++){
        double u=frac(rnd()+s.time*rnd(1.88,3.6)),x=rnd(-5,5);
        double z=s.eye.z-frac((s.eye.z+rnd(0,14))/14)*14;
        V a{x,.002,z};
        double h=rnd(.004,.033)*sin(pi*u);
        V p=a+V{u*.031,h,0};
        streak(p,p+V{.003,.011,0},s.eye,.002,acid*(.281*(1-u)),4);
    }
    // Smaller mist catches cool backlight between the brighter green threads.
    engine.seed(9043);
    for(int i=0;i<12700;++i){
        double x=rnd(-9,9),z=rnd(0,19),v=rnd(4.1,8.9),wind=rnd(.96,1.57);
        double y=frac(rnd()-s.time*v/8)*8;
        double d=frac((z+s.eye.z)/19)*19;
        double size=min(.00043*d,.00036+.000099*d);
        double glow=rnd(.019,.104)*smooth(.46,2.,d)*(1.-smooth(8.,19.,d));
        double shutter=rnd(.0032,.0087);
        V p{x-y*wind/v,y,s.eye.z-d};
        if(d<.49||abs(p.x-s.eye.x)>d*1.52+1.)continue;
        streak(p,p+V{-wind,v,0}*shutter,s.eye,size,V{.45,1.,.79}*glow,5);
    }
    if(storm>.01){
        engine.seed(651+int(region)*211);
        V a{region*16+4,29,-48};
        lightning(a,a+V{-8,-28,0},1.24,s.eye,storm*5,2);
    }
    spray(s);
    if(s.age<0||s.age>12)return;
    V fire{1,.302,.042},whitehot{1,.73,.384};
    if(s.age<=4.49){
        V start=s.trace-s.ray*.82;
        streak(start,s.trace,s.eye,.014,fire*5.2,6);
        streak(start+s.ray*.31,s.trace,s.eye,.0058,whitehot*4.2,6);
        streak(start-s.ray*.53,s.trace,s.eye,.035,fire*.63,6);
    }
    // Two feathered halves meet at the bright ridge of each tongue of light.
    engine.seed(2753+lround(s.frame-s.age));
    auto view=forward(s.muzzle,s.eye);
    V lean=view.x*rnd(-.098,.098)+view.y*rnd(-.055,.097);
    V centre=s.muzzle+s.ray*.093+lean*.24;
    if(s.age<2.1){
        auto lobe=[&](V p,V axis,double width,V tint){
            streak(p-axis,p,s.eye,width,tint*s.blast,6);
            streak(p+axis*.78,p,s.eye,width,tint*s.blast,6);
        };
        double scale=(.57+.43*s.blast)*rnd(.79,1.09);
        lobe(centre,(view.y*.098+lean*.42)*scale,.168*scale,fire*1.84);
        for(int i=0;i<8;i++){
            double u=rnd(.22,1.33);
            V edge=lean*u+view.y*rnd(-.058,.061)+view.x*rnd(-.046,.043);
            V drift=edge*(scale+.38*s.age)+view.y*(.018*s.age);
            V axis=(view.y*rnd(.019,.065)+lean*rnd(.13,.41))*scale;
            lobe(centre+drift,axis,rnd(.029,.081)*scale,fire*rnd(.78,2.06));
        }
        lobe(centre,(view.y*.046+lean*.27)*scale,.089*scale,whitehot*5.6);
    }
    // Each spark keeps its original curve for every shutter sample. Consume all
    // random draws before culling so the other trails never jump as one expires.
    engine.seed(8317+lround(s.frame-s.age));
    int count=int(rnd(12,23));
    for(int i=0;i<count;i++){
        double life=rnd(2.4,5.94),age=s.age+rnd(.02,.73);
        double span=rnd(.18,.67),radius=rnd(.0023,.0054);
        double glow=rnd(1.43,4.38),flicker=rnd(0,tau);
        V scatter=view.x*rnd(-.175,.175)+view.y*rnd(-.11,.173);
        V motion=scatter+lean*.87+s.ray*rnd(.048,.184);
        if(age>=life)continue;
        auto arc=[&](double t){
            return centre+motion*(t/(1.+.103*t))+V{.003,-.009,0}*(t*t);
        };
        double fade=1.-smooth(.28,1.,age/life);
        double light=glow*fade*(.81+.19*sin(flicker+age*3.1));
        V tip=arc(age);
        V tail=arc(max(0.,age-span*(.37+.63*fade)));
        streak(tail,tip,s.eye,radius*fade,fire*light,6);
        streak(mix(tail,tip,.71),tip,s.eye,radius*.61*fade,whitehot*(light*.65),6);
    }
}
