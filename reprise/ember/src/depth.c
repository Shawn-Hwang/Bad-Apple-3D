/* Orthographic triangle rasterizer. Object -> camera transform, pixel centres,
   two-sided triangle coverage and interpolated depth on a uniform SSAA grid. */
#include <stdint.h>
#include <math.h>
typedef unsigned char U;
typedef struct { float x,y,z; } v3;

static inline float lo(float x,float y){return x<y?x:y;}
static inline float hi(float x,float y){return x>y?x:y;}
static inline v3 sub(v3 a,v3 b){return (v3){a.x-b.x,a.y-b.y,a.z-b.z};}
static inline float dot(const float *r,v3 v){return r[0]*v.x+r[1]*v.y+r[2]*v.z+r[3];}
static inline void tri(int w,int h,U *canvas,float *zbuf,v3 a,v3 b,v3 c,int tone,int mode){
    /* A distant set crossing the near plane can project to billions
       of pixels during a lens pull. Cull before any float-to-int cast. */
    if ((a.x < 0 && b.x < 0 && c.x < 0) || (a.y < 0 && b.y < 0 && c.y < 0) ||
        (a.x >= w && b.x >= w && c.x >= w) || (a.y >= h && b.y >= h && c.y >= h))return;
    v3 u=sub(b,a),v=sub(c,a);
    float det=u.x*v.y-u.y*v.x;
    if(fabsf(det)<1.e-7f)return;
    int left=hi(0,ceilf(lo(a.x,lo(b.x,c.x)))),right=lo(w-1,floorf(hi(a.x,hi(b.x,c.x))));
    if(right<left)return;
    int top=hi(0,ceilf(lo(a.y,lo(b.y,c.y)))),bottom=lo(h-1,floorf(hi(a.y,hi(b.y,c.y))));
    if(bottom<top)return;
    float dx=v.y/det,dy=-v.x/det,ex=-u.y/det,ey=u.x/det;
    if(mode){
        float i=u.y*v.z-v.y*u.z,j=u.z*v.x-v.z*u.x,k=det;
        float f=copysignf(1.0f,k)/sqrtf(i*i+j*j+k*k);
        float lum=(i*.43f+j*.67f+k*.56f)*f;
        tone=(int)(94+lo(142,hi(-51,lum*137)));
    }
    for(int y=top;y<=bottom;y++){
        int off=y*w;
        float tt=(y-a.y)*dy,ww=(y-a.y)*ey;
        for(int x=left;x<=right;x++){
            float s=(x-a.x)*dx+tt,t=(x-a.x)*ex+ww;
            if(s>=-.00002f && t>=-.00002f && s+t<=1.00002f){
                float z=a.z+s*u.z+t*v.z;
                if(z>zbuf[off+x] && z<0){
                    zbuf[off+x]=z;
                    canvas[off+x]=(mode==2 && (s<.022f||t<.022f||s+t>.978f))?32:tone;
                }
            }
        }
    }
}
void draw(int w,int h,U *canvas,float *zbuf,int objects,const int *counts,const float *mat,const v3 *xyz,
          const int *index,v3 *scratch,int mode){
    for(int o=0;o<objects;o++,mat+=12,counts+=3){
        int nv=counts[0],nf=counts[1],tone=counts[2];
        float xmax=-1,ymax=-1,xmin=w+1,ymin=h+1;
        for(int i=0;i<nv;i++){
            v3 p=xyz[i],q={dot(mat,p),dot(mat+4,p),dot(mat+8,p)};
            scratch[i]=q;xmax=hi(xmax,q.x);ymax=hi(ymax,q.y);xmin=lo(xmin,q.x);ymin=lo(ymin,q.y);
        }
        if(xmax>=0 && ymax>=0 && xmin<w && ymin<h && xmax-xmin>.001f && ymax-ymin>.001f){
            for(int i=0;i<nf;i++){
                const int *t=index+i*3;
                tri(w,h,canvas,zbuf,scratch[t[0]],scratch[t[1]],scratch[t[2]],tone,mode);
            }
        }
        xyz+=nv;index+=nf*3;
    }
}
void filter(int w,int h,int n,U* src,U *out){
    int nn=n*n;
    for(int y=0;y<h;y++)for(int x=0;x<w;x++){
        int sum=0;
        for(int j=0;j<n;j++){
            U *row=src+(y*n+j)*w*n+x*n;
            for(int k=0;k<n;k++)sum+=row[k];
        }
        *out++=(sum+nn/2)/nn;
    }
}

/* Perspective, right handed Blender camera coordinates. Clip triangles against
   both camera planes before projection, then interpolate reciprocal depth. */
static int cut_z(v3 *src,int n,v3 *dst,float z,int nearplane){
    if(!n)return 0;
    int k=0;v3 a=src[n-1];int inside=nearplane?a.z<=z:a.z>=z;
    for(int i=0;i<n;i++){
        v3 b=src[i];int next=nearplane?b.z<=z:b.z>=z;
        if(next!=inside){
            float t=(z-a.z)/(b.z-a.z);
            dst[k++]=(v3){a.x+(b.x-a.x)*t,a.y+(b.y-a.y)*t,z};
        }
        if(next)dst[k++]=b;
        a=b;inside=next;
    }
    return k;
}
void perspective(int w,int h,U *canvas,float *zbuf,int objects,const int *counts,
        const float *mat,const v3 *xyz,const int *index,v3 *scratch,int mode,
        float focal,float cx,float cy,float near,float far){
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
            int m=cut_z(a,3,b,-near,1);
            m=cut_z(b,m,a,-far,0);
            for(int j=0;j<m;j++){
                float r=-focal/a[j].z;
                a[j]=(v3){cx+a[j].x*r,cy-a[j].y*r,r-limit};
            }
            for(int j=2;j<m;j++)tri(w,h,canvas,zbuf,a[0],a[j-1],a[j],counts[2],mode);
        }
        xyz+=nv;index+=nf*3;
    }
}
