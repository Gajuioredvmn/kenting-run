// one turn of the horizon seen from the road: marched through a made-up landscape.  gcc -O3 -march=native -ffast-math -shared -fPIC
#include <math.h>
#include <stdlib.h>
#include <string.h>
static unsigned hsh(int x,int y,int s){unsigned h=(unsigned)x*374761393u+(unsigned)y*668265263u+(unsigned)s*2147483647u;h=(h^(h>>13))*1274126177u;return h^(h>>16);}
static inline float rnd(int x,int y,int s){return (hsh(x,y,s)&0xffffff)/16777216.f;}
static float vn(float x,float y,int s){float fx=floorf(x),fy=floorf(y);int i=fx,j=fy;x-=fx;y-=fy;float u=x*x*x*(x*(x*6-15)+10),v=y*y*y*(y*(y*6-15)+10);float a=rnd(i,j,s),b=rnd(i+1,j,s),c=rnd(i,j+1,s),d=rnd(i+1,j+1,s);return a+(b-a)*u+(c-a)*v+(a-b-c+d)*u*v;}
typedef struct{float az,width,r0,r1,h,rough,sharp;int seed;}Mass; // a range: direction, half width (deg), nearest and farthest ground (m), height, grain, ridge sharpness
static int NM;static Mass M[24];
static float ridge(float x,float y,int s,int oct,float sharp){float a=.5,f=1,v=0,w=1,n=0;for(int o=0;o<oct;o++){float q=1-fabsf(2*vn(x*f+o*17.3f,y*f+o*9.1f,s+o)-1);q=powf(q,sharp);v+=a*q*w;n+=a;w=q*1.4f;if(w>1)w=1;a*=.5f;f*=2.03f;}return v/n;}
static float hgt(float x,float y,int oct){float r=sqrtf(x*x+y*y),az=atan2f(x,y)*57.29578f,h=0;for(int i=0;i<NM;i++){Mass*m=M+i;float d=fabsf(remainderf(az-m->az,360));if(d>m->width||r<m->r0||r>m->r1)continue;float e=1-d/m->width;e=e*e*(3-2*e);e=sqrtf(e);float t=(r-m->r0)/(m->r1-m->r0);float g=t<.45f?t/.45f:1-(t-.45f)/.55f*.4f;g=g*g*(3-2*g);float k=m->rough;float v=m->h*e*g*(.25f+.95f*ridge(x/k,y/k,m->seed,oct,m->sharp));if(v>h)h=v;}return h;}
// out: W*H*4 floats: shade, distance (0 = sky), height above sea, slope
void pano(int W,int H,float hz,float foc,float eye,const float*ms,int nm,float sunaz,float sunel,float*out){NM=nm;for(int i=0;i<nm;i++){const float*q=ms+i*8;M[i]=(Mass){q[0],q[1],q[2],q[3],q[4],q[5],q[6],(int)q[7]};}
 float sx=sinf(sunaz*.0174533f)*cosf(sunel*.0174533f),sy=cosf(sunaz*.0174533f)*cosf(sunel*.0174533f),sz=sinf(sunel*.0174533f);
 #pragma omp parallel for schedule(dynamic,8)
 for(int c=0;c<W;c++){float az=((c+.5f)/W*360-180)*.0174533f,dx=sinf(az),dy=cosf(az);int top=H; // from the horizon up
  int y=(int)hz; float best=-1e9; float r=250; float prev=0,pr=r; while(r<60000&&y>=0){float h=hgt(dx*r,dy*r,8);float ang=(h-eye)/r*foc; // px above the horizon
    while(y>=0&&hz-y<=ang&&h>0){ // this pixel is hit
     float e=r*.004f+6;float hx=hgt(dx*r+e,dy*r,9)-hgt(dx*r-e,dy*r,9),hy=hgt(dx*r,dy*r+e,9)-hgt(dx*r,dy*r-e,9);float nx=-hx/(2*e),ny=-hy/(2*e),nz=1,l=1/sqrtf(nx*nx+ny*ny+1);float s=(nx*sx+ny*sy+nz*sz)*l;float*o=out+(y*W+c)*4;o[0]=s;o[1]=r;o[2]=h;o[3]=1-l;y--;}
    r*=1.0035f;}
 }}
