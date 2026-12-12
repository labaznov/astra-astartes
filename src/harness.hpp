#pragma once
// The outer shoulder is a swept plate: vaulted fore-to-aft and falling across the arm.
V pauldron(double u,double v,double j,double offset=0){
    double t=(v-.5)*3.29,b=abs(2*v-1);
    double r=1-cos(t);
    double x=-.219+.567*u+.023*sin(pi*u)-.015*pow(b,3);
    double y=.535-.051*u-.325*pow(max(u,0.),2.36)-(.497-.215*u)*r-.137*pow(b,8);
    y+=(.052*sin(pi*u)-.007*u)*pow(b,6);
    double z=(.393-.067*u+.027*sin(pi*u))*sin(t);
    V outward=unit(V{j*(.098+1.5*pow(max(u,0.),2)),cos(t),sin(t)});
    return V{j*x,y,z}+outward*offset;
}
F saddle(F p,double j,double u,double v,double d){
    auto z=unit(p.dir(pauldron(u,v,j,1)-pauldron(u,v,j)));
    V x=unit(p.dir(pauldron(u+.002,v,j)-pauldron(u-.002,v,j)))*j;
    V y=unit(cross(z,x));
    return {p(pauldron(u,v,j,d)),cross(y,z),y,z};
}
// Layered stepped edging, with independent thin bare metal lips.
void fillet(F p,double j,double a,double w,double r,V metal){
    for(int k=0;k<5;k++){
        double edge[]={-.003,0.,.079,.911,1.,1.003};
        double height[]={-.023,.54*r,r,r,.57*r,-.023};
        patch(p,3,44,[&](double u,double v){
            return pauldron(a+w*mix(edge[k],edge[k+1],u),v,j,mix(height[k],height[k+1],u));
        },k==2?metal:k==1||k==3?steel:iron,.34);
    }
    for(int k=0;k<12;k++)bolt(saddle(p,j,a+w*.5,(k+.5)/12,r+.002),.0105,iron);
}
// Relief cast into each plate. Compact Latin strokes follow the curvature.
void inscription(F p,double j,double row,const char* text){
    for(int i=0;text[i];i++){
        auto f=saddle(p,j,.455+j*(i-2.5)*.084,row,.0031);
        auto stroke=[&](double x,double y,double u,double v,double width=.002){
            auto center=f.at({(x+u-1)*.0125,(y+v-1)*.021,0});
            double dx=.025*(u-x),dy=.042*(v-y);
            plate(center.rz(atan2(dy,dx)),{.5*sqrt(dx*dx+dy*dy)+.00082,width,.0025},
                V{.374,.278,.154},.00085);
        };
        auto serif=[&](double x,double y){stroke(x-.175,y,x+.175,y,.00115);};
        auto stem=[&](){stroke(.09,0,.09,1,.0026);serif(.09,0);};
        switch(text[i]){
            case 'A':
                stroke(0,0,.49,1,.00141);stroke(.49,1,1,0,.0027);
                stroke(.19,.36,.83,.36,.00122);serif(0,0);serif(1,0);break;
            case 'F':case 'E':
                stem();stroke(.02,1,1,1);stroke(.98,.89,1,1,.0013);
                stroke(.12,.52,.76,.52,.0016);
                if(text[i]=='E')stroke(.07,0,1,0);break;
            case 'I':
                stroke(.5,0,.5,1,.0027);stroke(.16,1,.84,1,.0013);stroke(.16,0,.84,0,.0013);break;
            case 'R':
                stem();stroke(.0,1,.77,1,.0015);stroke(.77,1,1,.87);stroke(1,.87,.96,.63);
                stroke(.96,.63,.66,.5);stroke(.66,.5,.09,.5,.0016);
                stroke(.46,.51,1,0,.0025);serif(1,0);break;
            case 'S':
                stroke(.96,.89,.73,1);stroke(.73,1,.26,.98);stroke(.26,.98,.04,.81);
                stroke(.04,.81,.11,.64);stroke(.11,.64,.91,.38,.0027);stroke(.91,.38,.98,.2);
                stroke(.98,.2,.76,.028);stroke(.76,.028,.23,0);stroke(.23,0,.015,.1);break;
            case 'T':
                stroke(.50,0,.50,1,.00265);serif(.5,0);stroke(.0,1,1,1,.00151);
                stroke(0,1,0,.89,.0013);stroke(1,1,1,.89,.0013);break;
            case 'V':
                stroke(.0,1,.53,0,.0026);stroke(.53,0,1,1,.0014);serif(0,1);serif(1,1);break;
            case 'O':case 'U':
                stroke(.03,.20,.03,.80,.0026);stroke(.97,.20,.97,.8);
                stroke(.03,.20,.28,0);stroke(.28,0,.72,0,.0016);stroke(.72,0,.97,.20);
                if(text[i]=='O'){
                    stroke(.03,.8,.28,1);stroke(.28,1,.72,1,.0016);stroke(.72,1,.97,.8);
                }else{
                    stroke(.03,.8,.03,1,.0026);stroke(.97,.8,.97,1);serif(0,1);serif(1,1);
                }
                break;
        }
    }
}
void leaflet(F f,double k){
    for(double j:{-1.,1.}){
        patch(f,3,7,[&](double u,double v){
            double w=pow(max(0.,sin(pi*(.01+.98*v))),.79);
            return V{j*.0122*w*u+k*.0077*v*v,.048*v,.003+.011*w*(1.-u*.81)};
        },j<0?gold:brass,.34);
    }
}
void pad(F p,double j){
    double metal=j>0?2.1:2.2;
    patch(p,36,52,[&](double u,double v){return pauldron(u,v,j);},blue,metal);
    patch(p,24,36,[&](double u,double v){return pauldron(u,v,j,-.059);},deep,.32);
    for(double a:{0.,1.}){
        patch(p,30,4,[&](double u,double v){return pauldron(u,a,j,-.059*v);},iron,.32);
        patch(p,7,48,[&](double u,double v){return pauldron(a,v,j,-.059*u);},iron,.32);
        // The skirt thickens towards the free edge. A thin burnished
        // reveal catches the rim along the arch and returns underneath.
        auto skirt=[&](double u,double v,double lift){
            double t=.073+.014*sin(pi*u);
            return pauldron(u,a+(a>.5?-1:1)*v*t,j,lift);
        };
        patch(p,38,7,[&](double u,double v){
            return skirt(u,v,.005+.011*sin(pi*v));
        },mix(brass,gold,.46),.343);
        patch(p,38,4,[&](double u,double v){
            return skirt(u,.012+.05*v,.009+.003*sin(pi*v));
        },gold,.343);
        patch(p,38,3,[&](double u,double v){
            return skirt(u,0,.005-.044*v);
        },iron,.343);
        patch(p,38,3,[&](double u,double v){
            return skirt(u,1,.005-.009*v);
        },brass,.343);
        for(int i=0;i<6;i++){
            double u=.19+.106*i;
            bolt(saddle(p,j,u,a+(a>.5?-.013:.013),.011),.0085,iron);
        }
    }
    fillet(p,j,.002,.121,.046,brass);
    // Engraved channels just inside the two edges of the wide brass band.
    for(double a:{.025,.099}){
        patch(p,2,65,[&](double u,double v){
            return pauldron(a+.008*(u-.5),v,j,.0473);
        },iron,.34);
        patch(p,4,65,[&](double u,double v){
            return pauldron(a+.006+.006*(u-.5),v,j,.047+.0024*sin(pi*u));
        },gold,.34);
    }
    fillet(p,j,.799,.191,.026,deep);
    fillet(p,j,.761,.033,.009,steel);
    fillet(p,j,.136,.021,.011,steel);
    for(int i=0;i<8;i++){
        auto stud=saddle(p,j,.185,.084+i*.119,.003);
        bolt(stud,.012,brass);
    }
    if(j>0){
        inscription(p,j,.696," ASTRA");
        inscription(p,j,.755,"FORTIS");
        inscription(p,j,.814,"VIRTUS");
        inscription(p,j,.873," FERRI");
    }else{
        auto crest=saddle(p,j,.456,.80,.018);
        skull(crest,.091,gold);
        for(double k:{-1.,1.}){
            for(int i=0;i<8;i++){
                double a=(i+.10)*.272;
                auto sprig=saddle(p,j,.456+j*k*.203*sin(a),.793+.10*cos(a),.008);
                auto branch=sprig.rz(-k*(1.46-a));
                cyl(branch.o,branch({0,.042,.0}),.0038,brass,0,8);
                for(double b:{-1.,1.})leaflet(branch.rz(b*.48),b);
            }
        }
    }
    for(int k=0;k<3;k++){
        auto join=saddle(p,j,.92,.35+.136*k,.033);
        plate(join,{.061,.049,.016},iron,.009);
        bolt(join.at({0,0,.016}),.025,steel);
    }
}
// A vaulted shroud descends from the pack into a double gorget.
void mantle(F f){
    auto arch=[&](double u,double v,double lift){
        double a=pi*(u-.5);
        double x=.31*sin(a);
        double y=.643+.325*cos(a);
        double z=-.476+.556*v;
        return V{x+lift*sin(a),y+lift*cos(a)-.064*(1.-v),z};
    };
    patch(f,56,12,[&](double u,double v){return arch(u,v,.056);},deep,.36);
    patch(f,56,12,[&](double u,double v){return arch(u,v,-.014);},iron,.36);
    patch(f,56,7,[&](double u,double v){return arch(u,1.,-.015+.078*v);},blue,.37);
    for(double b:{.002,.048}){
        patch(f,56,6,[&](double u,double v){return arch(u,1.001,b+.012*v)+Z*(.006*sin(pi*v));},b<.01?steel:brass,.37);
    }
    for(int k=0;k<15;k++)bolt(f.at(arch((k+.5)/15,1.,.026)),.009,iron);
    for(double j:{-1.,1.}){
        F side=f.at({j*.328,.535,-.133}).rz(-j*.084);
        plate(side,{.071,.207,.218},deep,.032);
        plate(side.at({0,.021,.185}),{.078,.164,.061},blue,.024);
        for(int k=0;k<3;k++){
            plate(side.at({0,.079-k*.044,.247}),{.044,.009,.006},iron,.004);
        }
        plate(f.at({j*.238,.751,-.317}).rx(-.11),{.134,.163,.15},black,.032);
        for(int k=0;k<8;k++){
            auto brace=f.at({j*.365,.522+k*.034,-.164+k*.004});
            plate(brace,{.033,.013,.222},steel,.008);
        }
    }
    plate(f.at({0,.65,-.345}),{.273,.274,.087},black,.055);
    // Bolt-on laminated yoke continuing down from the hood.
    auto arc=[&](double u,double v,double out){
        double a=(u-.5)*3.58;
        double radius=.373+.066*v;
        return V{sin(a)*radius,.507-.103*v-.035*cos(a),cos(a)*(.326+.023*v)+out};
    };
    patch(f,60,10,[&](double u,double v){return arc(u,v,.009*sin(v*pi));},deep,.33);
    for(double v:{.13,.91})
        patch(f,60,5,[&](double u,double w){return arc(u,v+w*.064,.015+.004*sin(pi*w));},steel,.34);
    for(int k=0;k<12;k++)bolt(f.at(arc((k+.5)/12,.56,.014)).ry((k-5.5)*.298),.014,brass);
}
void umbilical(F f,F pad,double j){
    V start=f({j*.351,.008,-.301}),end=pad({j*.218,-.141,-.043});
    V mid=f({j*.968,-.318,-.121});
    for(int k=0;k<30;k++){
        auto point=[&](double t){return mix(mix(start,mid,t),mix(mid,end,t),t);};
        V p=point(k/30.),q=point((k+1)/30.);
        cyl(p,q,.036,black,0,14);
        cyl(p,mix(p,q,.49),.042,k%7==0?brass:iron,0,14);
    }
}
