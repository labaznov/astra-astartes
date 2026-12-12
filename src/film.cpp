#include "action.hpp"
#include "land.hpp"
#include "wear.hpp"
#include "skyline.hpp"

#define API extern "C" __declspec(dllexport)
API const unsigned char* wear(){return patina();}
API const Vertex* vertices(){return mesh.data();}
API const float* rainfall(){return tracks;}
API int terrain(){
    mesh.clear();land();skyline();
    return int(mesh.size());
}
void write(float *dest,V p){dest[0]=p.x;dest[1]=p.y;dest[2]=p.z;}
API int stage(float *clock,float *out,int mode){
    Shot s(clock[0],clock[1],clock[2],clock[3],clock[8],clock[9],clock+10);
    out[0]=s.eye.x;out[1]=s.eye.y;out[2]=s.eye.z-s.z;
    out[3]=s.z;out[4]=s.feet[0].z;out[5]=s.feet[1].z;out[6]=s.muzzle.y;out[7]=s.trace.z-s.eye.z;
    auto view=forward(s.eye,s.eye-s.aim).rz(s.tilt);
    write(out+8,s.eye);write(out+11,view.x);write(out+14,view.y);write(out+17,s.aim);
    write(out+20,s.muzzle);write(out+23,s.feet[0]);write(out+26,s.feet[1]);write(out+29,s.hip);
    out[35]=s.head.z.x;out[32]=s.tanhalf;out[33]=s.blast;
    out[36]=s.rolls[0];out[37]=s.rolls[1];out[38]=s.hand;
    if(!mode)return 0;
    mesh.clear();mesh.reserve(520000);
    s.actor();
    runoff(s);
    for(int i=0;i<7;i++)out[39+i]=s.stature[i];
    out[34]=mesh.size();
    atmosphere(s,clock[4],clock[5]);
    return int(mesh.size());
}
// The same joint centres used by the rendered plates, sampled without tessellation.
API void articulation(float *clock,float *out){
    Shot s(clock[0],clock[1],clock[2],clock[3],clock[8],clock[9],clock+10);
    for(int i=0;i<2;++i){
        double j=i*2-1;
        V wrist=s.wrists[i]({j*.064,-.037,-.043});
        write(out+18*i,s.feet[i]);
        write(out+18*i+3,kneecap(s.joints[i],s.feet[i],j));
        write(out+18*i+6,s.joints[i]);
        write(out+18*i+9,s.pads[i].o);
        write(out+18*i+12,hinge(s.pads[i].o,wrist,j));
        write(out+18*i+15,s.wrists[i]({j*.049,-.015,0}));
    }
    write(out+36,s.hip);
    write(out+39,s.body.o);
    write(out+42,s.head.o);
}
// Isolated silhouette for the offline image tests.
API int relief(float* clock){
    Shot s(clock[0],clock[1],clock[2],clock[3],clock[8],clock[9],clock+10);
    mesh.clear();
    prop(s.weapon);
    return int(mesh.size());
}
