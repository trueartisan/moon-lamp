// Shortest-path search for one track on two copper layers (45 degree steps, bends and layer changes cost extra)
#include <cstdint>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <queue>
#include <algorithm>
using namespace std;
static const int DX[8]={1,1,0,-1,-1,-1,0,1}, DY[8]={0,1,1,1,0,-1,-1,-1};
struct Q{float f; uint32_t s; bool operator<(const Q&o)const{return f>o.f;}};
extern "C" int route(const float*cost,const float*via,const uint8_t*src,const uint8_t*dst,int nx,int ny,float b45,float b90,int*out,int maxout){
  int N=nx*ny; size_t S=(size_t)N*2*9; static vector<float> g; static vector<uint32_t> par; g.assign(S,1e18f); par.assign(S,0xffffffffu);
  int x0=nx,x1=0,y0=ny,y1=0; for(int l=0;l<2;l++)for(int y=0;y<ny;y++)for(int x=0;x<nx;x++) if(dst[l*N+y*nx+x]){x0=min(x0,x);x1=max(x1,x);y0=min(y0,y);y1=max(y1,y);}
  auto H=[&](int x,int y){int dx=max(max(x0-x,x-x1),0),dy=max(max(y0-y,y-y1),0); return (float)(max(dx,dy)+0.41421f*min(dx,dy))*0.999f;};
  priority_queue<Q> q;
  for(int l=0;l<2;l++)for(int i=0;i<N;i++) if(src[l*N+i]&&cost[l*N+i]<1e8f){uint32_t s=((l*N+i))*9+8; g[s]=0; q.push({H(i%nx,i/nx),s});}
  while(!q.empty()){
    Q t=q.top(); q.pop(); uint32_t s=t.s; int d=s%9; uint32_t c=s/9; int l=c/N, i=c%N, x=i%nx, y=i/nx; if(t.f>g[s]+H(x,y)+1e-3f) continue;
    if(dst[c]){ int n=0; uint32_t k=s; while(k!=0xffffffffu&&n<maxout){ out[n++]=k/9; k=par[k]; } return n; }
    for(int nd=0;nd<8;nd++){ int xx=x+DX[nd],yy=y+DY[nd]; if(xx<0||yy<0||xx>=nx||yy>=ny) continue; int j=l*N+yy*nx+xx; if(cost[j]>=1e8f) continue;
      float b=0; if(d<8){int a=abs(nd-d); a=min(a,8-a); if(a>2) continue; b=a==1?b45:a==2?b90:0;}
      float ng=g[s]+((nd&1)?1.41421f:1.f)*0.5f*(cost[c]+cost[j])+b; uint32_t ns=(uint32_t)j*9+nd; if(ng<g[ns]-1e-4f){g[ns]=ng;par[ns]=s;q.push({ng+H(xx,yy),ns});} }
    if(via[i]<1e8f&&cost[(1-l)*N+i]<1e8f){ float ng=g[s]+via[i]; uint32_t ns=(uint32_t)((1-l)*N+i)*9+8; if(ng<g[ns]-1e-4f){g[ns]=ng;par[ns]=s;q.push({ng+H(x,y),ns});} }
  }
  return 0;
}
