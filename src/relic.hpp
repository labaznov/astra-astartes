#pragma once
// The silhouette in plate 05. Closed stage sculpture, all coordinates local
// to the painted surface. The cue marker only positions light in the shot.
const V beacon{0,.146,1.254};
namespace portrait {
const V carbon{.025,.032,.036}, graphite{.051,.063,.071}, inlay{.104,.119,.124};
const V alloy{.239,.266,.263}, oxide{.016,.02,.022};
void insignia(F f){
    for(double j:{-1.,1.}){
        for(int i=0;i<5;i++){
            double span=.154-.024*i;
            auto feather=f.at({j*(.043+span*.49),.04-.0195*i,.009}).rz(j*(.227-.024*i));
            plate(feather,{span*.5,.010,.009},brass,.004);
            plate(feather.at({0,.004,.008}),{span*.47,.004,.002},gold,.001);
        }
    }
    skull(f.at({0,.009,.021}),.073,gold);
}
// A cast outline with a raised chamfer catching light around the enamel.
void casting(F f,initializer_list<V> points,V paint,double radius){
    V center;
    for(V p:points)center=center+p;
    center=center*(1./points.size());
    auto rim=[&](V p){return f(p+unit(center-p)*radius+Z*.009);};
    V a=*(points.end()-1);
    for(V b:points){
        quad(f(a-Z*.024),f(b-Z*.024),f(b),f(a),carbon);
        quad(f(a),f(b),rim(b),rim(a),inlay);
        tri(rim(a),rim(b),rim(center),paint);
        a=b;
    }
}
// Faded XIII-784 on the side, small enough to disappear in the distance.
void legend(F f){
    const int tiles[][5]={{5,5,2,5,5},{7,2,2,2,7},{7,2,2,2,7},{7,2,2,2,7},{0,0,7,0,0},{7,1,2,2,2},{7,5,7,5,7},{5,5,7,1,1}};
    for(int i=0;i<8;i++)for(int j=0;j<5;j++)for(int k=0;k<3;k++){
        if(!(tiles[i][j]&(4>>k)))continue;
        V a{(i*4.2+k-16.)*.0074,(2-j)*.009,0},b{.00381,0,0},c{0,.00461,0};
        quad(f(a-b-c),f(a+b-c),f(a+b+c),f(a-b+c),brass*.68);
    }
}
void emboss(F p,double j){
    auto side=p.at({j*.104,0,0}).ry(j*pi/2);
    auto chart=[&](double z,double h,double thickness=0.){return side.at({-j*z,h,thickness});};
    casting(chart(.225,.151),{{-.292,.128},{.274,.128},{.298,.095},{.298,-.106},
            {.184,-.138},{-.152,-.138},{-.288,-.07}},carbon,.015);
    insignia(chart(.225,.166,.012));
    casting(chart(.812,.156),{{-.293,.122},{.279,.122},{.292,.1},{.292,-.125},
            {.05,-.125},{-.046,-.057},{-.293,-.057}},carbon,.012);
    legend(chart(.691,.171,.011));
    for(auto pt:{V{-.26,.235},V{-.26,.066},V{-.085,.21},V{.026,.061},V{.405,.058},
                V{.489,.232},V{.585,.226},V{.912,.237},V{1.051,.045},V{1.046,.241}}){
        auto place=chart(pt.x,pt.y,.009);
        bolt(place,.009,inlay);
    }
    auto rear=chart(-.208,.142,.003);
    plate(rear,{.091,.108,.012},graphite,.008);
    for(int k=0;k<5;k++)plate(rear.at({-.063+.031*k,.004,.012}),{.007,.064,.006},oxide,.004);
    plate(chart(.188,.007,.003),{.091,.019,.011},graphite,.005);
    plate(chart(.668,.067,-.005),{.126,.033,.007},inlay,.006);
    for(int i=0;i<4;i++)bolt(chart(.571+.048*i,.069,.004),.008,carbon);
}
void relief(F p){
    // Curved underslung trapezoid, fluted like the breastplate.
    for(int i=0;i<10;i++){
        double t=(i+.5)/10.;
        auto fold=p.at({0,-.013-.307*t,.338+.062*t*t}).rx(-.38*t);
        plate(fold,{.073,.022,.143},graphite,.006);
        for(double j:{-1.,1.})for(int k=0;k<4;k++){
            plate(fold.at({j*.075,0,-.091+.061*k}),{.005,.019,.016},oxide,.003);
        }
    }
    auto end=p.at({0,-.323,.401}).rx(-.34);
    plate(end,{.086,.024,.159},carbon,.007);
    plate(end.at({0,-.016,0}),{.085,.004,.153},inlay,.003);
}
void silhouette(F p){
    plate(p.at({0,.145,.384}),{.096,.131,.74},graphite,.018);
    plate(p.at({0,.146,-.291}),{.107,.12,.081},carbon,.013);
    plate(p.at({0,.138,1.096}),{.107,.133,.037},carbon,.009);
    plate(p.at({0,.138,1.13}),{.092,.116,.009},graphite,.006);
    plate(p.at({0,.284,.351}),{.057,.011,.641},oxide,.006);
    for(int i=0;i<37;i++){
        auto trim=p.at({0,.297,-.241+.033*i});
        plate(trim,{.061,.007,.011},graphite,.004);
    }
    plate(p.at({0,.309,-.145}),{.057,.022,.072},carbon,.007);
    plate(p.at({0,.004,.826}),{.084,.038,.268},oxide,.009);
    for(int k=0;k<11;k++)
        plate(p.at({0,-.013,.598+.044*k}),{.089,.031,.019},graphite,.004);
    plate(p.at({0,-.038,.015}).rx(-.18),{.058,.096,.071},carbon,.01);
    auto curve=p.at({0,.29,.989});
    for(int i=0;i<22;i++){
        auto stone=curve.rz((i-10.5)*.167);
        plate(stone.at({0,.051,0}),{.006,.013,.018},graphite,.002);
    }
    for(double j:{-1.,1.})plate(curve.at({j*.062,-.002,0}),{.026,.017,.024},graphite,.007);
    // Closed, non-emissive dark inset and a narrow rim. No internal geometry.
    F facing=p.at(beacon).rx(pi*.5);
    lathe(facing,{{-.134,.072,.072},{-.115,.074,.074},{-.112,.068,.068},
        {-.015,.068,.068},{-.011,.069,.069},{-.005,.069,.069},{0,.064,.064},
        {0,.051,.051},{-.006,.048,.048}},graphite,40);
    lathe(facing,{{-.006,.048,.048},{-.024,.046,.046},{-.024,0,0}},black*.09,40);
    lathe(facing,{{-.006,.069,.069},{.001,.064,.064},{.001,.061,.061}},alloy,40);
}
}
void prop(F p){
    auto start=mesh.size();
    portrait::silhouette(p);
    for(double j:{-1.,1.})portrait::emboss(p,j);
    portrait::relief(p);
    for(size_t k=start;k<mesh.size();++k){
        auto &v=mesh[k].data;
        V local=V{v[0],v[1],v[2]}-p.o;
        double across=dot(local,p.x);
        double inset=max(0.,abs(across)-.116)*.57*(across<0?-1.:1.);
        v[0]-=float(p.x.x*inset);
        v[1]-=float(p.x.y*inset);
        v[2]-=float(p.x.z*inset);
        v[9]=across-inset;
        v[10]=dot(local,p.y);
        v[11]=dot(local,p.z);
        v[12]=1.72f;
    }
}
