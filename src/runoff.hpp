#pragma once

// A flattened wet cap uses local coordinates for its normal and specular rim.
// One six-slice orb is 108 vertices. The worst case is 310 caps and drops.
void bead(F surface,double radius,double aspect){
    orb(surface,{radius,radius*aspect,radius*.72},V{.36,.51,.52},1.87,6);
}

// Water gathers at the lip, detaches and leaves a smaller satellite behind.
void drip(V lip,double time,double phase,double period,double radius){
    double age=frac(time/period+phase)*period;
    double load=smooth(.03,period,age);
    double width=radius*(.54+.46*load);
    double length=width*(1.12+1.37*load);
    orb(F{lip-Y*(length*.71)},{width,length,width},V{.49,.62,.65},1.87,6);
    for(int k=0;k<2;k++){
        double t=age-k*.038;
        if(t<0||t>.315)continue;
        double r=radius*(k?.54:.86)*(1.-smooth(.212,.315,t));
        if(r<.00012)continue;
        V p=lip+V{.37,-4.905,0}*(t*t)-Y*(radius*2.35+.073*t);
        orb(F{p},{r,r*(1.21+6.6*t),r},V{.54,.68,.71},1.87,6);
    }
}

void runoff(Shot &s){
    engine.seed(731029);
    F cuffs[2];
    for(int i=0;i<2;++i){
        double j=i*2-1;
        F pad=s.pads[i];
        // Keep the scatter in the same curved coordinates as the stepped lip.
        for(int k=0;k<88;++k){
            double u=rnd(.191,.752),v=rnd(.21,.91),offset=0.;
            if(k<12){u=rnd(.018,.106);offset=.046;}
            else if(k<26){u=rnd(.823,.961);offset=.026;}
            double r=.00148+.00318*pow(rnd(),2);
            bead(saddle(pad,j,u,v,offset+.00016),r,1.+.63*abs(2*v-1));
        }
        // Interpolate the actual elliptical cuff rings along the elbow frame.
        V wrist=s.wrists[i]({j*.064,-.037,-.043});
        F cuff=upright(wrist,hinge(pad.o,wrist,j));
        cuffs[i]=cuff;
        for(int k=0;k<40;++k){
            double h=rnd(.109,.277),a=rnd(-pi,pi);
            double u=(h-.061)/(.289-.061);
            double rx=mix(.144,.178,u),rz=mix(.144,.174,u);
            F surface=cuff.ry(a);
            surface.o=cuff({rx*sin(a),h,rz*cos(a)});
            bead(surface,rnd(.00139,.00384),rnd(1.09,1.89));
        }
    }
    // Draw moving drops after fixed caps to preserve the stable mesh ordering.
    for(int i=0;i<2;++i){
        double j=i*2-1;
        for(int k=0;k<6;++k){
            double u=.224+.092*k+rnd(-.032,.032);
            V lip=s.pads[i](pauldron(u,1.,j,.005));
            drip(lip,s.time,rnd(),rnd(.86,1.83),rnd(.00237,.00424));
        }
        F cuff=cuffs[i];
        double bottom=atan2(-cuff.x.y,-cuff.z.y);
        for(int k=0;k<3;++k){
            double a=bottom+rnd(-.34,.34);
            V lip=cuff({.181*sin(a),.302,.18*cos(a)});
            drip(lip,s.time,rnd(),rnd(.87,1.56),rnd(.0023,.00389));
        }
    }
}
