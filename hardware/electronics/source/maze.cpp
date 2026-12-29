#include <cstdint>
#include <queue>
#include <vector>
#include <cstring>
// two layers of n x m cells. fr free, own target, me start, vf place for a via, hist extra cost. Returns the length of the path (cells from the end to the start) or 0
extern "C" int maze(int n,int m,const uint8_t*fr,const uint8_t*own,const uint8_t*me,const uint8_t*vf,const float*hist,int32_t*out,int cap){
  int N=n*m; std::vector<float> D(2*N,1e9f); std::vector<int32_t> P(2*N,-1); typedef std::pair<float,int32_t> E; std::priority_queue<E,std::vector<E>,std::greater<E>> h;
  for(int i=0;i<2*N;i++) if(me[i]){D[i]=0;h.push({0.f,i});}
  static const int di[8]={1,-1,0,0,1,1,-1,-1},dj[8]={0,0,1,-1,1,-1,1,-1}; int end=-1;
  while(!h.empty()){ auto [d,u]=h.top(); h.pop(); if(d>D[u]) continue; if(own[u]){end=u;break;} int k=u/N,q=u%N,i=q/m,j=q%m;
    for(int a=0;a<8;a++){ int x=i+di[a],y=j+dj[a]; if(x<0||y<0||x>=n||y>=m) continue; int v=k*N+x*m+y; if(!(fr[v]||own[v]||me[v])) continue; float nd=d+(a<4?.05f:.0707f)*(1+hist[v]); if(nd<D[v]-1e-7f){D[v]=nd;P[v]=u;h.push({nd,v});} }
    int v=(1-k)*N+q; if(vf[q]&&(fr[v]||own[v])){ float nd=d+.8f; if(nd<D[v]-1e-7f){D[v]=nd;P[v]=u;h.push({nd,v});} } }
  if(end<0) return 0; int c=0; for(int u=end;u>=0&&c<cap;u=P[u]) out[c++]=u; return c; }
