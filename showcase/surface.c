/* Shade the two inspection cameras using depth, mesh label and normal response.
   Each AA sample uses its own surface label. Preserve fractional coverage. */
#include <stdint.h>
#include <math.h>
typedef unsigned char byte;
void studio(int w,int h,int a,const float *z,const byte *lit,const byte *label,const byte *ramp,
            const byte *bg,byte *out, float far, int *visible){
    int W=w*a,H=h*a,n=a*a,used=0;
    int dx[12],dy[12];float inv[12];
    for(int k=0;k<12;k++){
        float r=(1.18f+.86f*k)*W/512.f;
        dx[k]=lroundf(r*cosf(2.4f*k));dy[k]=lroundf(r*sinf(2.4f*k));inv[k]=1.f/r;
    }
    for(int y=0;y<h;y++)for(int x=0;x<w;x++){
        int k=3*(y*w+x),cx=x*a+a/2,cy=y*a+a/2;
        float center=z[cy*W+cx],ao=0;
        if(center>far)for(int j=0;j<12;j++){
            int px=cx+dx[j],py=cy+dy[j];
            if((unsigned)px>=W || (unsigned)py>=H)continue;
            float dz=z[py*W+px]-center;
            if(dz>0)ao+=fminf(1,fmaxf(0,dz*inv[j]-.28f))*fmaxf(0,1-dz/(W*.20f));
        }
        int sum[3]={n/2,n/2,n/2};
        for(int oy=0;oy<a;oy++)for(int ox=0;ox<a;ox++){
            int i=(y*a+oy)*W+x*a+ox;
            const byte *c=bg+k;
            if(z[i]>far){
                int value=(int)fminf(249,fmaxf(8,31+.912f*lit[i]-8.28f*ao));
                c=ramp+3*((label?label[i]*256:0)+value);used++;
            }
            for(int j=0;j<3;j++)sum[j]+=c[j];
        }
        for(int j=0;j<3;j++)out[k+j]=sum[j]/n;
    }
    *visible=used;
}

/* For perspective inspection only, light before projecting. Reciprocal-depth
   spacing is strongly nonlinear, so computing normals afterwards loses relief. */
#include "../src/depth.c"
void studio_perspective(int w,int h,U *canvas,float *zbuf,int objects,const int *counts,
        const float *mat,const v3 *xyz,const int *index,v3 *scratch,int mode,
        float focal,float cx,float cy,float near,float far){
    if(!mode){perspective(w,h,canvas,zbuf,objects,counts,mat,xyz,index,scratch,mode,focal,cx,cy,near,far);return;}
    const float limit=focal/near+1.f;
    for(int o=0;o<objects;o++,mat+=12,counts+=3){
        int nv=counts[0],nf=counts[1];
        for(int i=0;i<nv;i++){
            v3 p=xyz[i];
            scratch[i]=(v3){dot(mat,p),dot(mat+4,p),dot(mat+8,p)};
        }
        for(int i=0;i<nf;i++){
            const int *t=index+i*3;
            v3 a[8]={scratch[t[0]],scratch[t[1]],scratch[t[2]]},b[8];
            if(a[0].z > -near && a[1].z > -near && a[2].z > -near)continue;
            v3 u=sub(a[1],a[0]),v=sub(a[2],a[0]);
            float x=u.y*v.z-v.y*u.z,y=u.z*v.x-v.z*u.x,z=u.x*v.y-v.x*u.y;
            float f=copysignf(1.f,-x*a[0].x-y*a[0].y-z*a[0].z)/sqrtf(x*x+y*y+z*z+1.e-36f);
            float lum=(x*.39f-y*.65f+z*.62f)*f;
            int tone=(int)(85+lo(150,hi(-46,lum*145)));
            int m=cut_z(a,3,b,-near,1);
            m=cut_z(b,m,a,-far,0);
            for(int j=0;j<m;j++){
                float r=-focal/a[j].z;
                a[j]=(v3){cx+a[j].x*r,cy-a[j].y*r,r-limit};
            }
            for(int j=2;j<m;j++)tri(w,h,canvas,zbuf,a[0],a[j-1],a[j],tone,0);
        }
        xyz+=nv;index+=nf*3;
    }
}
