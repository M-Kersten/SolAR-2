// equi MESH.bin W OUT  : which triangle is seen from the eyes in every direction, and how far it is. OUT_id.i32, OUT_dist.f32 (row 0 = up)
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <algorithm>
#include <string>
#include <vector>
using namespace std; struct V{float x,y,z;}; static V sub(V a,V b){return{a.x-b.x,a.y-b.y,a.z-b.z};} static V cr(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};} static float dt(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
int main(int c,char**a){const float PI=3.14159265f;FILE*f=fopen(a[1],"rb");int n[2];fread(n,4,2,f);vector<V>v(n[0]);vector<int>t(n[1]*3);fread(v.data(),12,n[0],f);fread(t.data(),4,n[1]*3,f);fclose(f);int W=atoi(a[2]),H=W/2;vector<float>z((size_t)W*H,0);vector<int>id((size_t)W*H,-1);
 vector<float>U(n[0]),Q(n[0]);for(int i=0;i<n[0];i++){float r=sqrtf(dt(v[i],v[i]));U[i]=(atan2f(v[i].x,-v[i].z)/(2*PI)+.5f)*W;Q[i]=(.5f-asinf(v[i].y/r)/PI)*H;}
 for(int i=0;i<n[1];i++){int k[3]={t[i*3],t[i*3+1],t[i*3+2]};float u[3],w[3];for(int j=0;j<3;j++){u[j]=U[k[j]];w[j]=Q[k[j]];if(j&&u[j]-u[0]>W/2)u[j]-=W;if(j&&u[0]-u[j]>W/2)u[j]+=W;}
  V A=v[k[0]],e1=sub(v[k[1]],A),e2=sub(v[k[2]],A),N=cr(e1,e2);float d0=dt(N,A);
  int y0=max(0,(int)floorf(min({w[0],w[1],w[2]})-1)),y1=min(H-1,(int)ceilf(max({w[0],w[1],w[2]})+1)),x0=floorf(min({u[0],u[1],u[2]})-1),x1=ceilf(max({u[0],u[1],u[2]})+1);
  for(int y=y0;y<=y1;y++){float b=(.5f-(y+.5f)/H)*PI,cb=cosf(b),sb=sinf(b);for(int x=x0;x<=x1;x++){int X=(x%W+W)%W;float g=((X+.5f)/W-.5f)*2*PI;V d{sinf(g)*cb,sb,-cosf(g)*cb};float q=dt(N,d);if(fabsf(q)<1e-12f)continue;float r=d0/q;if(r<=0)continue;size_t o=(size_t)y*W+X;if(z[o]&&r>=z[o])continue;V p{d.x*r,d.y*r,d.z*r},m=sub(p,A);float a11=dt(e1,e1),a12=dt(e1,e2),a22=dt(e2,e2),b1=dt(m,e1),b2=dt(m,e2),D=a11*a22-a12*a12,s=(a22*b1-a12*b2)/D,tt=(a11*b2-a12*b1)/D;if(s<-1e-3f||tt<-1e-3f||s+tt>1.001f)continue;z[o]=r;id[o]=i;}}}
 string o=a[3];f=fopen((o+"_id.i32").c_str(),"wb");fwrite(id.data(),4,id.size(),f);fclose(f);f=fopen((o+"_dist.f32").c_str(),"wb");fwrite(z.data(),4,z.size(),f);fclose(f);}
