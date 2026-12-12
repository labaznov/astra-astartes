#pragma once
#include "shape.hpp"
void skull(F,double,V);

// Curved armour with a common object-space chart for channels, dents and edge wear.
template<class Surface>
void patch(F f,int w,int h,Surface shape,V paint,double code){
    auto vertex=[&](int i,int j){
        double u=double(i)/w,v=double(j)/h;
        V a=shape(u,v);
        V x=shape(u+.0002,v)-shape(u-.0002,v);
        V y=shape(u,v+.0002)-shape(u,v-.0002);
        return Vertex(f(a),f.dir(unit(cross(x,y))),paint,a,code);
    };
    for(int j=0;j<h;j++){
        Vertex a=vertex(0,j),b=vertex(0,j+1);
        for(int i=1;i<=w;i++){
            auto c=vertex(i,j),d=vertex(i,j+1);
            mesh.insert(mesh.end(),{a,c,d,a,d,b});a=c;b=d;
        }
    }
}
double brow(double a){
    double t=sat(abs(a)/.865);
    return -.018+.068*pow(t,1.58)-.04*smooth(.88,1.64,abs(a));
}
V dome(double a,double v,double thick){
    double y=mix(brow(a),.247,sin(v*pi/2));
    double r=sqrt(max(.0000001,1-pow((y-.016)/.234,2)));
    return {(.209*r+thick)*sin(a),y+thick*max(.0,v),(.223*r+thick)*cos(a)-.009};
}
void crown(F h){
    patch(h,88,22,[](double u,double v){return dome((u-.5)*tau,v,0);},blue,.21);
    patch(h,88,2,[](double u,double v){return dome((u-.5)*tau,.012*v,.0065*(1-v));},edge,.22);
    patch(h,88,2,[](double u,double v){V a=dome((u-.5)*tau,0,.0065);return a+V{-a.x*.129,-.006,-a.z*.12}*v;},iron,.21);
    // The brow rolls to a point at the bridge, with a black lower return.
    for(int k=0;k<3;k++){
        patch(h,60,3,[&](double u,double v){
            double a=2.12*(u-.5);
            double w=(1.-smooth(.81,1.06,abs(a)))*(.68+.32*exp(-abs(a)*7));
            double level[]={.029,.002,-.004,-.008};
            double lip[]={.001,.023,.021,-.012};
            auto p=dome(a,0,w*mix(lip[k],lip[k+1],v));
            return p+Y*(w*mix(level[k],level[k+1],v));
        },k==0?blue:k==1?iron:black*.41,.213);
    }
    patch(h,72,8,[](double u,double v){
        double a=u*tau;
        double radius=(1.-v)*.03;
        return V{sin(a)*radius,.247+.003*v,-.009+cos(a)*radius};
    },blue,.21);
    auto top=[](double u,double v){
        double t=mix(.404,2.38,v);
        double x=(u-.5)*.126;
        double r=sqrt(1.-pow(x/.212,2));
        double rim=.011+.011*smooth(.5,.4,abs(u-.5));
        return V{x,.014+(.236*r+rim)*sin(t),(.225*r+rim)*cos(t)-.009};
    };
    patch(h,16,46,top,blue,.23);
    patch(h,16,3,[&](double u,double v){return top(u,.0)-Z*(v*.031)-Y*(v*.004);},iron,.23);
    for(double j:{-1.,1.}){
        patch(h,5,39,[&](double u,double v){
            auto a=top(.5+j*.5,v);return a+V{u*j*.005,-u*.01,-u*.008};
        },steel,.21);
        patch(h,6,40,[&](double u,double v){
            double angle=j*(.242+.047*u);
            return dome(angle,.56*v,.002);
        },V{.36,.397,.39},.23);
        auto boss=h.at(dome(.76*j,.212,.0)).ry(j*.76).rx(-.51);
        cyl(boss.o,boss({0,0,.008}),.017,iron,0,16);
        bolt(boss.at({0,0,.008}),.012,brass);
    }
    skull(h.at({0,.028,.218}).rx(-.081),.039,brass);
}
void visor(F h,double j){
    auto glass=[&](double u,double v,double push){
        double a=j*(.136+.734*u);
        double b=pow(max(.00001,sin(pi*sat(u))),.66);
        double y=brow(a)-.015-.006*b+.027*(v-.5)*b;
        return V{(.202+push)*sin(a),y,(.216+push)*cos(a)-.009};
    };
    patch(h,42,6,[&](double u,double v){return glass(u,v*2.7-.85,-.002);},black*.29,.21);
    patch(h,42,4,[&](double u,double v){
        return glass(u,-.19-.24*v,.002+.006*sin(pi*v))-Y*(.004*v);
    },iron,.213);
    patch(h,42,5,[&](double u,double v){return glass(u,v*1.35-.175,0);},V{.47,.002,.001},1.);
    patch(h,42,4,[&](double u,double v){return glass(.098+.857*u,v*.83+.03,.0015);},V{3.12,.017,.002},1.);
    patch(h,36,3,[&](double u,double v){return glass(.202+.451*u,v*.32+.31,.003);},V{4.7,.157,.012},1.);
}
V respirator(double a,double t){
    double w=.697+.231*t;
    double y=mix(-.214+.058*a*a,brow(a*w)-.047+.012*a*a,t);
    double z=.259-.038*t+.013*sin(pi*t);
    return {(.182+.052*t)*sin(a*w),y,z*cos(a*w)-.005*abs(a)};
}
void vent(F h,double j,int k){
    auto outline=[&](double u,double v,double width,double push){
        double s=u*tau;
        double x=.398+(.19*(cos(s)>0?1:-1)*pow(abs(cos(s)),.45))*v;
        double y=.252+.206*k+width*v*(sin(s)>0?1:-1)*pow(abs(sin(s)),.64)-.203*(x-.45);
        V a=respirator(j*x,y);
        return a+unit(V{a.x*2.481,.046,a.z})*push;
    };
    patch(h,28,2,[&](double u,double v){return outline(u,.91+v*.154,.071,.003*(1-v));},steel,.25);
    patch(h,28,2,[&](double u,double v){return outline(u,.82+v*.121,.069,.001+.002*v);},iron,.25);
    patch(h,28,4,[&](double u,double v){return outline(u,.002+.86*v,.068,.0014);},black*.14,.25);
}
void helmet(F h){
    h=h.at({0,.011,.008});
    lathe(h,{{-.181,.13,.14},{-.138,.18,.18},{.015,.198,.197},{.1,.139,.161}},black,52);
    crown(h);
    for(double j:{-1.,1.}){
        visor(h,j);
        // A projecting blue keystone interrupts the halo between the lenses.
        auto keystone=[&](double u,double v){
            double span=mix(.034,.007,v);
            return V{j*span*u,-.011-.049*v,.242-.006*v-.011*u};
        };
        patch(h,4,8,keystone,blue*.72,.217);
        patch(h,8,3,[&](double u,double v){
            return keystone(1,u)-Z*(.026*v);
        },deep,.217);
        patch(h,30,18,[&](double u,double v){return respirator(j*u,v);},blue,.24);
        patch(h,32,2,[&](double u,double v){
            V a=respirator(j*u,1.);
            return a+V{-a.x*.108,.004,-.026}*v;
        },iron,.25);
        patch(h,20,3,[&](double u,double v){
            V a=respirator(j,u);
            return a+V{-j*.03,-.008,-.037}*v;
        },deep,.24);
        patch(h,20,4,[&](double u,double v){
            V a=respirator(j*.989,u);
            return a+V{j*.006,.0,-.013}*v;
        },steel,.24);
        for(int k=0;k<3;k++)vent(h,j,k);
        auto ear=h.at({j*.177,-.022,-.039}).ry(j*pi/2);
        for(auto part:array<Ring,6>{{{0,.094,.034},{.034,.093,.01},{.044,.078,.007},{.051,.071,.01},{.061,.058,.006},{.067,.048,.004}}}){
            cyl(ear({0,0,part.h}),ear({0,0,part.h+part.z}),part.x,part.h==.044||part.h==.061?iron:blue,0,32);
        }
        bolt(ear.at({0,0,.072}),.023,iron);
        for(int k=0;k<8;k++)bolt(ear.rz(k*pi*.25).at({0,.082,.043}),.006,steel);
        patch(h,19,10,[&](double u,double v){
            double a=j*mix(.882,1.53,u);
            auto p=dome(a,.0,.001);
            double t=.144-.096*exp(-pow((u-.31)*4.,2));
            return p+V{-p.x*.115,-t,-p.z*.14}*v;
        },blue,.21);
        auto conduit=[&](double u){return V{j*(.101+.114*sin(pi*.53*u)),-.134+.049*u-.024*sin(pi*u),.185-.217*u};};
        for(int k=0;k<27;k++){
            double t=k/27.;
            V p=conduit(t),q=conduit((k+1)/27.);
            double r=(k==0||k==26)?.038:.032;
            cyl(h(p),h(q),r,black,0,20);
            cyl(h(p),h(mix(p,q,.41)),r*1.099,k==0||k==26?brass:iron,0,20);
        }
        auto end=conduit(.031);
        bolt(h.at(end+V{j*.019,.041,.016}),.006,steel);
    }
    // Split planes on the respirator meet at the nose. The lower lip
    // recedes into a shadow between the two banks of cheek vents.
    for(double j:{-1.,1.}){
        auto ridge=[&](double u,double v){
            V a=respirator(j*(.111+.087*v)*u,.13+.87*v);
            return a+V{0,.008*v,.001+.023*(1.-u)*(.83+.17*sin(pi*v))};
        };
        patch(h,4,16,ridge,blue,.244);
        patch(h,6,6,[&](double u,double v){
            return mix(ridge(u,1.),V{j*.024*u,-.019,.219-.008*u},v);
        },deep,.244);
        patch(h,6,4,[&](double u,double v){
            return ridge(u,0)+V{0,-.017,-.022}*v;
        },black*.35,.244);
        patch(h,4,20,[&](double u,double v){
            V p=respirator(j*(.716+.102*u),v);
            return p+unit(V{j*.67,0,.77})*(.002+.008*sin(pi*u));
        },blue,.244);
    }
    plate(h.at({0,-.204,.259}).rx(.28),{.036,.013,.012},black,.007);
}
