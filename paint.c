#include <math.h>
#include <stdint.h>
static inline int cl(int x){return x<0?0:(x>255?255:x);}
__declspec(dllexport) void blend(unsigned char* dst,unsigned char* src,int W,int w,int h,int x,int y,int opacity,int plus){
int i0=x<0?-x:0,i1=x+w>W?W-x:w;
for(int j=y<0?-y:0;j<h&&y+j<W/2;j++){
 unsigned char* d=dst+((j+y)*W+x)*3;
 unsigned char* s=src+j*w*4;
 for(int i=i0;i<i1;i++){
 int a=(s[4*i+3]*opacity+127)/255;
 if(a)for(int c=0;c<3;c++){int u=d[3*i+c];int v=s[4*i+c];d[3*i+c]=cl(u+((v-(plus?0:u))*a+127)/255);}
 }
}}
__declspec(dllexport) void grade(unsigned char* a,unsigned char*b,unsigned char*halo,int seed,int bright,int fade,int split,int tint,int vig){
uint32_t p=seed+328923;
int W=1920;
int L[3][256];
for(int j=0;j<3;j++)for(int i=0;i<256;i++)L[j][i]=(int)((i-118)*(j==0?1.115:1.095)+117+(j==2?6:(j==0?4:0)));
for(int y=0;y<960;y++){
 int Y=(y-480)*(y-480);
 for(int x=0;x<W;x++){
 int X=x-960;int r2=(X*X+Y*2)>>12;
 int gain=256+bright-((vig*r2)>>8);
 int q=(y*W+x)*3;
 int sep=split*X/960; if(x<abs(sep)||x+abs(sep)>=W)sep=0;
 p^=p<<13;p^=p>>17;p^=p<<5;
 int n=((p&15)+((p>>5)&15)-15);
 n/=3;
 int u=(a[q]*2+a[q+1]*5+a[q+2])>>3;
 for(int c=0;c<3;c++){
 int v=L[c][a[q+c+3*sep*(1-c)]];
 if(tint)v+=((u-v)*tint)>>8;
 int h=halo[q+c];
 v=((v*gain)>>8)+(h>>3)+n;
 if(v>220 && bright<30)v=220+(v-220)*6/10;
 b[q+c]=cl((cl(v)*fade)>>8);
 }
 }
}}
