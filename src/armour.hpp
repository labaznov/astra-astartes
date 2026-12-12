#pragma once
#include "shape.hpp"
#include "helm.hpp"

void skull(F f,double s,V metal){
    auto part=[&](V p,V d,V c){orb(f.at(p*s),d*s,c,0,16);};
    lathe(f,{{-.48*s,.31*s,.19*s},{-.23*s,.51*s,.298*s},{.026*s,.64*s,.363*s},{.283*s,.671*s,.43*s},{.53*s,.62*s,.401*s},{.719*s,.474*s,.317*s},{.84*s,.278*s,.187*s},{.89*s,0,0}},metal,28);
    part({0,-.324,.092},{.356,.291,.298},metal);
    for(double j:{-1.,1.}){
        // A deep socket under a heavier supraorbital arch. The rim rolls
        // towards the cheekbone instead of sitting flat against the casting.
        for(int k=0;k<4;k++){
            patch(f,24,2,[&](double u,double v){
                double a=tau*u;
                double radius[]={.001,.79,.92,1.04,1.29};
                double height[]={.398,.419,.516,.53,.285};
                double r=mix(radius[k],radius[k+1],v);
                double x=.319+.254*r*cos(a);
                double y=-.052+.186*r*sin(a)+.21*(x-.319);
                double z=mix(height[k],height[k+1],v)-.32*x*x;
                return V{j*x,y,z+.064*max(0.,sin(a))*r}*s;
            },k==0?black*.14:k==1?metal*.19:k==2?metal*1.09:metal,.313);
        }
        orb(f.at(V{j*.305,.175,.369}*s).rz(j*.307),V{.316,.088,.128}*s,metal,0,14);
        part({j*.526,-.243,.293},{.131,.087,.121},metal);
        orb(f.at(V{j*.367,-.333,.285}*s).rz(j*.614),V{.087,.171,.118}*s,metal,0,12);
        orb(f.at(V{j*.056,-.311,.392}*s).rz(-j*.267),V{.053,.136,.021}*s,black*.15,0,12);
    }
    for(int k=-3;k<=3;k++){
        auto tooth=f.at(V{k*.102,-.559-.008*(k%2),.289-.011*k*k}*s).ry(k*.126);
        plate(tooth,V{.044,.123-.009*abs(k),.088}*s,metal,.023*s);
    }
}
void wings(F chest){
    for(double j:{-1.,1.}){
        auto f=chest.at({j*.105,.228,.325}).ry(j*.36);
        // Splayed flight feathers with a raised keel and a second tier of
        // shorter coverts. Follow the front of the curved breastplate.
        for(int k=0;k<8;k++){
            for(int tier=0;tier<2;tier++){
                auto feather=[&](double u,double v){
                    double t=k/7.;
                    double along=tier?.48*u:u;
                    double angle=mix(.077,-.89,pow(t,1.56));
                    double width=(.016-.002*t)*(1.-.19*pow(u,7));
                    double x=mix(.059+.016*sin(t*pi),.373-.091*t-.147*t*t,along);
                    double y=mix(.302-.126*t,.338-.223*t,along)-.009*sin(pi*along);
                    // Across the shaft, rotate the bevel with the feather
                    // so the down-swept tips keep their thickness.
                    x-=sin(angle)*width*v;
                    y+=cos(angle)*width*v;
                    double z=.369-.51*x*x+.014*tier+.006*sin(u*pi);
                    return V{j*x,y,z-.005*v*v-.006*abs(v)};
                };
                patch(chest,10,5,[&](double u,double v){
                    return feather(u,2*v-1);
                },tier?gold*.89:gold,.314);
                patch(chest,10,2,[&](double u,double v){
                    return feather(u,-1)+V{0,-.003,-.028}*v;
                },brass*.67,.314);
                patch(chest,2,4,[&](double u,double v){
                    return feather(1.,2*v-1)-Z*(.026*u);
                },brass,.314);
            }
        }
        cable(f,{-.022*j,-.126,.015},{.068*j,-.091,.011},{.027*j,.078,.022},.014,brass);
    }
    skull(chest.at({0,.237,.371}),.131,gold);
}
#include "harness.hpp"
void pack(F f){
    plate(f,{.369,.417,.16},deep,.068);
    plate(f.at({0,.087,-.085}),{.33,.366,.15},blue,.058);
    for(int k=-3;k<=3;k++)plate(f.at({0,.29+k*.033,-.237}),{.188,.009,.012},black,.006);
    for(double j:{-1.,1.}){
        auto pod=f.at({j*.365,.247,-.091}).rx(-.72);
        orb(pod,{.181,.194,.186},blue,0,32);
        cyl(pod.o,pod({0,-.173,0}),.161,edge,0,32);
        cyl(pod({0,-.174,0}),pod({0,-.209,0}),.161,steel,0,32);
        cyl(pod({0,-.21,0}),pod({0,-.218,0}),.137,black,0,32);
        for(int l=0;l<16;l++)plate(pod.ry(l*tau/16).at({0,-.219,.093}),{.007,.009,.033},iron,.005);
        for(int k=0;k<6;k++)plate(f.at({j*.302,-.256+.047*k,-.162}),{.049,.016,.067},steel);
    }
    skull(f.at({0,-.035,-.239}).ry(pi),.135,gold);
}
void torso(F f){
    lathe(f,{{-.468,.264,.217},{-.275,.291,.22},{.21,.375,.264}},black);
    lathe(f,{{-.326,.344,.261},{-.233,.346,.251},{-.059,.397,.258},{.042,.41,.275}},deep);
    for(int k=0;k<9;k++)band(f,-.318+k*.035,.309+.003*k,.24,.012,iron);
    // Overlapping plackart. The lower return of each course casts onto
    // the one below, with the overlap increasing towards the centre.
    for(int k=0;k<3;k++){
        auto shell=[&](double u,double v){
            double a=2*u-1;
            double x=(.232+.018*k+.009*v)*a;
            double y=-.307+.097*k+.117*v-.039*a*a;
            double z=.291+.017*k-.024*v-.073*pow(abs(a),3);
            return V{x,y,z};
        };
        patch(f,24,7,shell,blue,.315);
        patch(f,24,4,[&](double u,double v){
            return shell(u,.062*v)+Z*(.003*sin(pi*v));
        },edge,.315);
        patch(f,24,3,[&](double u,double v){
            return shell(u,0)+V{0,-.008,-.048}*v;
        },deep,.315);
        for(double a:{0.,1.}){
            patch(f,7,3,[&](double u,double v){
                return shell(a,u)-Z*(.071*v);
            },iron,.315);
        }
    }
    lathe(f,{{-.065,.298,.25},{-.036,.376,.266},{.09,.506,.312},{.217,.55,.343},{.328,.511,.311},{.396,.413,.264},{.414,.304,.23}},blue,48,.31);
    band(f,.404,.37,.295,.042,deep);
    band(f,.443,.361,.286,.018,steel);
    band(f,.465,.332,.265,.022,blue);
    lathe(f,{{.47,.324,.26},{.47,.10,.10}},black);
    lathe(f,{{.47,.214,.198},{.615,.183,.16}},black,44);
    for(int k=0;k<8;k++)band(f,.478+k*.015,.204,.186,.004,iron);
    band(f,.431,.385,.31,.028,black);
    band(f,.461,.389,.317,.025,brass);
    band(f,.489,.384,.31,.011,gold);
    lathe(f,{{.499,.38,.31},{.499,.354,.286},{.487,.348,.279},{.487,.314,.248},{.454,.302,.232}},iron,64);
    band(f,.492,.361,.289,.004,brass);
    for(int k=-6;k<=6;k++){
        double a=k*.231;
        auto tab=f.at({sin(a)*.387,.46,cos(a)*.315}).ry(a);
        if(k%3==0)plate(tab,{.024,.037,.012},iron,.006);
        bolt(tab.at({0,.0,.009}),.008,steel);
    }
    wings(f);
    mantle(f);
    for(double j:{-1.,1.}){
        auto trim=f.at({j*.342,.046,.218}).ry(j*.57).rz(j*.48);
        for(int k=0;k<4;k++)plate(trim.at({k*.033-.052,.012,.04}),{.008,.033,.007},black,.005);
        for(int k=0;k<3;k++)bolt(f.at({j*(.228+.058*k),.054+.026*k,.269-.021*k}).ry(j*.61),.012);
        auto side=f.at({j*.332,-.386,0});
        for(int k=-1;k<=1;k++)plate(side.at({0,0,k*.128}),{.063,.093,.058},iron,.017);
        auto guard=f.at({j*.357,-.541,0}).rz(j*.237);
        plate(guard,{.081,.179,.214},blue,.036);
        plate(guard.at({j*.072,0,0}),{.022,.127,.178},deep,.012);
        for(int k=-1;k<=1;k++)plate(guard.at({j*.094,.049*k,0}),{.008,.009,.085},iron,.005);
    }
    band(f,-.384,.398,.303,.089,black);
    for(double j:{-1.,1.}){
        F pouch=f.at({j*.258,-.416,.266}).ry(j*.46).rz(j*.037);
        V hide{.091,.045,.024};
        plate(pouch,{.096,.127,.067},hide,.018);
        plate(pouch.at({0,.058,.068}).rx(.076),{.098,.058,.009},hide*1.53,.009);
        plate(pouch.at({.009,-.015,.077}),{.027,.058,.009},hide*.68,.009);
        bolt(pouch.at({.009,-.012,.087}),.016,brass);
        for(int k=-3;k<=3;k++)bolt(pouch.at({.024*k,.101,.079}),.003,brass);
    }
    for(int j=-6;j<=6;j++)plate(f.ry(j*.24).at({0,-.381,.29}),{.044,.068,.025},iron,.012);
    plate(f.at({0,-.39,.297}),{.134,.096,.033},blue,.022);
    cyl(f({0,-.39,.32}),f({0,-.39,.35}),.083,steel,0,32);
    cyl(f({0,-.39,.351}),f({0,-.39,.356}),.066,blue,0,32);
    skull(f.at({0,-.389,.36}),.048,gold);
    orb(f.at({0,-.538,.118}),{.188,.196,.154},deep);
    plate(f.at({0,-.52,.217}).rx(-.25),{.148,.133,.066},blue,.047);
    auto seal=f.at({-.32,.145,.286}).ry(-.45);
    for(double j:{-1.,1.})plate(seal.at({j*.016,-.143,.015}).rz(-.095+j*.10).rx(.21),{.028,.137,.005},{.61,.451,.221},.002);
    auto vellum=seal.at({-.016,-.143,.015}).rz(-.195).rx(.21);
    for(int k=0;k<16;k++){
        double y=.065-k*.011;
        plate(vellum.at({-.006,y,.0055}),{.013+.003*sin(k*2.7),.0014,.0005},iron,.0002);
    }
    cyl(seal.o,seal({0,0,.057}),.062,red,0,22);
    skull(seal.at({0,0,.059}),.034,red*1.4);
}
// Fit each rigid casting about its own pivot. Transform normals by inverse transpose.
void resize(size_t first,F origin,V factor){
    for(auto k=first;k<mesh.size();++k){
        auto &v=mesh[k].data;
        V a=V{v[0],v[1],v[2]}-origin.o,n{v[3],v[4],v[5]};
        V p=origin(V{dot(a,origin.x),dot(a,origin.y),dot(a,origin.z)}*factor);
        V q=unit(origin.dir({dot(n,origin.x)/factor.x,dot(n,origin.y)/factor.y,dot(n,origin.z)/factor.z}));
        v[0]=p.x;v[1]=p.y;v[2]=p.z;v[3]=q.x;v[4]=q.y;v[5]=q.z;
    }
}
// Raised fluted knee and wraparound upper shank. The rolled edge catches the rim light.
void greave(F shank,double side){
    auto f=shank.at({0,.637,.123});
    auto surface=[](double u,double v){
        double x=u*2.-1.,y=v*2.-1.;
        double r=1.-.24*pow(abs(y),3.);
        double h=.20*y+.031*(1.-abs(x))*(.4+.6*v);
        double z=.177-.104*pow(abs(x),1.53)-.061*y*y+.011*exp(-abs(x)*19.);
        return V{.21*x*r,h,z};
    };
    patch(f,28,19,surface,blue,.45);
    for(double j:{-1.,1.}){
        patch(f,22,4,[&](double u,double v){V p=surface(u,.5+.5*j);return p+V{0,j*.013*v,-.043*v};},deep,.42);
        patch(f,27,3,[&](double u,double v){return surface(u,.5+j*(.475+.016*v))+Z*.0014;},edge,.42);
        patch(f,23,4,[&](double u,double v){V p=surface(.5+.5*j,u);return p+V{j*.006*v,0,-.106*v};},deep,.45);
        for(double k:{.18,.79})bolt(f.at(surface(.5+j*.435,k)).ry(j*.61),.012,steel);
    }
    if(side>0)skull(f.at({0,.026,.186}),.054,gold);
    else for(int i=0;i<3;i++)
        patch(f,14,2,[&](double u,double v){return surface(.11+.226*u,.343-.066*i+.155*u+.036*v)+Z*.003;},i==1?brass:V{.57,.544,.398},.42);
    auto cuff=shank.at({side*.214,.084,.013}).ry(side*pi*.5);
    cyl(cuff.o,cuff({0,0,.052}),.122,deep,0,32);
    cyl(cuff({0,0,.053}),cuff({0,0,.067}),.093,blue,0,32);
    bolt(cuff.at({0,0,.068}),.041,steel);
}
V kneecap(V hip,V ankle,double j){
    return bend(hip,ankle,{j*.164,0,1},.749,.766);
}
V leg(V hip,V ankle,double j,double tilt){
    auto first=mesh.size();
    auto knee=kneecap(hip,ankle,j);
    auto h=upright(knee,hip),s=upright(ankle,knee);
    cyl(knee,h({0,.651,0}),.145,black);
    for(int i=0;i<5;i++)band(h,.028*i,.16,.154,.009,iron);
    lathe(h,{{.142,.156,.154},{.163,.185,.183},{.445,.215,.209},{.529,.177,.182},{.533,.139,.138}},blue);
    band(h,.163,.185,.184,.014,deep);
    plate(h.at({j*.176,.324,0}).rz(-j*.11),{.047,.17,.126},blue,.034);
    for(int k:{-1,1})bolt(h.at({j*.179,.336+k*.112,.114}),.013);
    band(h,.49,.207,.201,.014,deep);
    for(double side:{-1.,1.}){
        auto channel=h.ry(side*.568).at({0,.321,.197}).rx(.071);
        plate(channel,{.007,.145,.004},deep,.003);
    }
    resize(first,h,{1.037,len(hip-knee)/.651,1.061});
    first=mesh.size();
    cyl(ankle,s({0,.662,0}),.13,black);
    lathe(s,{{-.032,.252,.24},{.024,.265,.251},{.151,.249,.235},{.405,.207,.19},{.514,.191,.176},{.566,.169,.164}},blue,32,j>0?.41:.42);
    band(s,.007,.267,.255,.022,deep);
    band(s,.051,.264,.247,.009,edge);
    for(double k:{-1.,1.}){
        auto a=s.ry(k*1.01).at({0,.252,.217}).rx(-.186);
        plate(a,{.009,.193,.007},deep,.004);
        for(int l:{-1,1})bolt(a.at({0,l*.158,.012}),.012);
    }
    auto shin=s.at({0,.263,.215}).rx(-.17);
    for(double i:{-1.,1.}){
        auto join=shin.ry(i*.31).at({i*.108,0,-.002});
        plate(join,{.005,.183,.007},iron,.003);
        for(double k:{-1.,1.})bolt(join.at({0,k*.148,.008}),.011);
    }
    if(j<0)for(int k=0;k<4;k++)plate(shin.at({0,.066-k*.022,.003}),{.062,.006,.008},black,.003);
    orb(s.at({0,.624,.086}),{.204,.219,.156},deep);
    orb(s.at({0,.638,.127}),{.181,.20,.153},blue,0,32);
    greave(s,j);
    for(double i:{-1.,1.}){
        auto disc=s.at({i*.171,.582,.023}).ry(i*pi*.5);
        cyl(disc.o,disc({0,0,.042}),.105,steel);
        cyl(disc({0,0,.043}),disc({0,0,.052}),.09,deep);
        bolt(disc.at({0,0,.054}),.038);
    }
    band(s,.535,.194,.183,.013,deep);
    for(int k=0;k<4;k++){
        auto g=s.ry(j*.96).at({0,.147+.018*k,.240-.004*k});
        plate(g,{.042,.006,.007},iron,.003);
    }
    resize(first,s,{.957,len(knee-ankle)/.662,.975});
    first=mesh.size();
    auto shoe=F{ankle}.ry(j*.099).rx(tilt);
    plate(shoe.at({0,-.214,.073}),{.216,.045,.346},black,.033);
    plate(shoe.at({0,-.158,.085}),{.21,.048,.334},deep,.034);
    for(int k=-2;k<=2;k++)plate(shoe.at({k*.078,-.215,.41}),{.026,.03,.016},iron,.005);
    orb(shoe.at({0,-.113,.169}),{.207,.13,.242},blue,0,28);
    plate(shoe.at({0,-.099,-.064}),{.201,.118,.185},blue,.053);
    for(int k=0;k<3;k++)plate(shoe.at({0,-.021+.025*k,.241-.049*k}).rx(.41),{.145,.026,.037},k==2?deep:blue,.017);
    for(int i=-2;i<=3;i++)
        plate(shoe.at({0,-.238,i*.102+.028}),{.213,.021,.036},iron,.009);
    resize(first,shoe,{.859,.945,.913});
    return knee;
}
