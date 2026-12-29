// Grid router with negotiated congestion (PathFinder), any board outline, exact clearances from distance fields.
// in: grid, layers, classes, shapes (pads, vias, holes, edge) with nets, terminals. out: tracks and vias.
#include <bits/stdc++.h>
using namespace std; typedef float F; typedef vector<int> VI;
struct Pt{double x,y;}; struct Shape{int net,l0,l1; vector<Pt> p; double r; int kind;}; // polygon or circle with radius r; kind 0 copper, 1 edge, 2 hole
struct Cls{double h,c;}; struct Term{int net; int l0,l1; vector<Pt> p;};
int W,H,L; double g,X0,Y0; vector<Cls> cl; double rv,cv,viacost; 
inline int id(int l,int y,int x){return (l*H+y)*W+x;}
double segd(Pt a,Pt b,double x,double y){double dx=b.x-a.x,dy=b.y-a.y,t=((x-a.x)*dx+(y-a.y)*dy)/max(1e-12,dx*dx+dy*dy);t=min(1.,max(0.,t));return hypot(a.x+t*dx-x,a.y+t*dy-y);}
bool inside(const vector<Pt>&p,double x,double y){bool c=false;for(size_t i=0,j=p.size()-1;i<p.size();j=i++)if((p[i].y>y)!=(p[j].y>y)&&x<(p[j].x-p[i].x)*(y-p[i].y)/(p[j].y-p[i].y)+p[i].x)c=!c;return c;}
double pd(const Shape&s,double x,double y){ if(s.p.size()==1)return max(0.,hypot(s.p[0].x-x,s.p[0].y-y)-s.r); if(s.p.size()>2&&inside(s.p,x,y))return 0; double d=1e9;for(size_t i=0;i<s.p.size();i++)d=min(d,segd(s.p[i],s.p[(i+1)%s.p.size()],x,y));return d;}
int main(int c,char**v){
 ifstream f(v[1]); int nc,ns,nn,nt,nz; f>>W>>H>>L>>g>>X0>>Y0>>nc>>rv>>cv>>viacost; cl.resize(nc); for(auto&k:cl)f>>k.h>>k.c; f>>nn; VI ncl(nn),plane(nn); for(int i=0;i<nn;i++)f>>ncl[i]>>plane[i]; f>>ns; vector<Shape> S(ns);
 for(auto&s:S){int n;f>>s.kind>>s.net>>s.l0>>s.l1>>s.r>>n;s.p.resize(n);for(auto&q:s.p)f>>q.x>>q.y;} f>>nt; vector<Term> T(nt); for(auto&t:T){int n;f>>t.net>>t.l0>>t.l1>>n;t.p.resize(n);for(auto&q:t.p)f>>q.x>>q.y;}
 f>>nz; vector<Term> Z(nz); vector<double> zc(nz); for(int i=0;i<nz;i++){int n;f>>Z[i].net>>Z[i].l0>>Z[i].l1>>zc[i]>>n;Z[i].p.resize(n);for(auto&q:Z[i].p)f>>q.x>>q.y;}
 int N=W*H*L,maxit=c>3?atoi(v[3]):60; double R=.75; // reach of the distance field
 // two nearest different nets per cell; plus distance to edge and hole
 vector<F> d1(N,9),d2(N,9),de(W*H,9); vector<short> n1(N,-2); vector<F> zf(N,1);
 for(auto&s:S){double x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;for(auto&q:s.p){x0=min(x0,q.x-s.r);x1=max(x1,q.x+s.r);y0=min(y0,q.y-s.r);y1=max(y1,q.y+s.r);} int ix0=max(0,(int)((x0-R-X0)/g)),ix1=min(W-1,(int)((x1+R-X0)/g)+1),iy0=max(0,(int)((y0-R-Y0)/g)),iy1=min(H-1,(int)((y1+R-Y0)/g)+1);
  if(s.kind==1){ // edge polyline: process per segment
   for(size_t i=0;i<s.p.size();i++){Pt a=s.p[i],b=s.p[(i+1)%s.p.size()];int jx0=max(0,(int)((min(a.x,b.x)-R-X0)/g)),jx1=min(W-1,(int)((max(a.x,b.x)+R-X0)/g)+1),jy0=max(0,(int)((min(a.y,b.y)-R-Y0)/g)),jy1=min(H-1,(int)((max(a.y,b.y)+R-Y0)/g)+1);for(int y=jy0;y<=jy1;y++)for(int x=jx0;x<=jx1;x++){F d=segd(a,b,X0+x*g,Y0+y*g);if(d<de[y*W+x])de[y*W+x]=d;}} continue;}
  for(int y=iy0;y<=iy1;y++)for(int x=ix0;x<=ix1;x++){F d=pd(s,X0+x*g,Y0+y*g);if(d>R)continue; if(s.kind==2){if(d<de[y*W+x])de[y*W+x]=d;continue;}
   for(int l=s.l0;l<=s.l1;l++){int i=id(l,y,x); if(s.net==n1[i]){if(d<d1[i])d1[i]=d;} else if(d<d1[i]){d2[i]=d1[i];d1[i]=d;n1[i]=s.net;} else if(d<d2[i])d2[i]=d;}}}
 // board area: flood from terminals
 vector<char> in(W*H,0); {vector<int> q; for(auto&t:T){int x=(t.p[0].x-X0)/g+.5,y=(t.p[0].y-Y0)/g+.5;if(!in[y*W+x]){in[y*W+x]=1;q.push_back(y*W+x);}} while(q.size()){int i=q.back();q.pop_back();int x=i%W,y=i/W;const int D[4][2]={{1,0},{-1,0},{0,1},{0,-1}};for(auto&k:D){int a=x+k[0],b=y+k[1];if(a<0||b<0||a>=W||b>=H||in[b*W+a]||de[b*W+a]<g*.75)continue;in[b*W+a]=1;q.push_back(b*W+a);}}}
 for(int i=0;i<nz;i++){Shape s;s.p=Z[i].p;s.r=0;double x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;for(auto&q:s.p){x0=min(x0,q.x);x1=max(x1,q.x);y0=min(y0,q.y);y1=max(y1,q.y);}for(int y=max(0,(int)((y0-Y0)/g));y<=min(H-1,(int)((y1-Y0)/g)+1);y++)for(int x=max(0,(int)((x0-X0)/g));x<=min(W-1,(int)((x1-X0)/g)+1);x++)if(inside(s.p,X0+x*g,Y0+y*g))for(int l=Z[i].l0;l<=Z[i].l1;l++)zf[id(l,y,x)]=max(zf[id(l,y,x)],(F)zc[i]);}
 const double EC=.21; auto other=[&](int i,int n){return n1[i]==n?d2[i]:d1[i];};
 auto legal=[&](int i,int n){int xy=i%(W*H);return in[xy]&&de[xy]>=cl[ncl[n]].h+EC&&other(i,n)>=cl[ncl[n]].h+cl[ncl[n]].c-1e-4;};
 auto vlegal=[&](int xy,int n){if(!in[xy]||de[xy]<rv+EC)return false;for(int l=0;l<L;l++)if(other(l*W*H+xy,n)<rv+cv-1e-4)return false;return true;};
 // occupancy per query class (nc track classes + via)
 int Q=nc+1; vector<vector<unsigned char>> occ(Q,vector<unsigned char>(N,0)); vector<F> hist(N,0); auto hw=[&](int k){return k<nc?cl[k].h:rv;}; auto cc=[&](int k){return k<nc?cl[k].c:cv;};
 vector<vector<vector<pair<int,int>>>> disk(Q,vector<vector<pair<int,int>>>(Q)); for(int a=0;a<Q;a++)for(int b=0;b<Q;b++){double r=hw(a)+hw(b)+max(cc(a),cc(b))-1e-4;int m=r/g+1;for(int y=-m;y<=m;y++)for(int x=-m;x<=m;x++)if(hypot(x*g,y*g)<r)disk[a][b].push_back({x,y});}
 struct Route{vector<vector<int>> path; vector<int> via; bool ok=true;}; vector<Route> RT(nn); VI ver(N,0); int vv=0;
 auto stamp=[&](int n,int s){auto&r=RT[n];for(int q=0;q<Q;q++){++vv;auto put=[&](int i,int k,int l0,int l1){int xy=i%(W*H),x=xy%W,y=xy/W;for(auto&o:disk[k][q]){int a=x+o.first,b=y+o.second;if(a<0||b<0||a>=W||b>=H)continue;for(int l=l0;l<=l1;l++){int j=id(l,b,a);if(ver[j]!=vv){ver[j]=vv;occ[q][j]+=s;}}}};
   for(auto&p:r.path)for(int i:p)put(i,ncl[n],i/(W*H),i/(W*H)); for(int i:r.via)put(i,nc,0,L-1);}};
 vector<vector<VI>> term(nn); for(auto&t:T){Shape s;s.p=t.p;s.r=0;double x0=1e9,x1=-1e9,y0=1e9,y1=-1e9,mx=0,my=0;for(auto&q:t.p){x0=min(x0,q.x);x1=max(x1,q.x);y0=min(y0,q.y);y1=max(y1,q.y);mx+=q.x/t.p.size();my+=q.y/t.p.size();}VI z;for(int y=(y0-Y0)/g;y<=(y1-Y0)/g+1;y++)for(int x=(x0-X0)/g;x<=(x1-X0)/g+1;x++){double px=X0+x*g,py=Y0+y*g;if(!inside(s.p,px,py))continue;double d=1e9;for(size_t i=0;i<s.p.size();i++)d=min(d,segd(s.p[i],s.p[(i+1)%s.p.size()],px,py));if(d<min(.05,min(x1-x0,y1-y0)*.3)&&hypot(px-mx,py-my)>.03)continue;for(int l=t.l0;l<=t.l1;l++)z.push_back(id(l,y,x));}
   if(z.empty())z.push_back(id(t.l0,(int)((my-Y0)/g+.5),(int)((mx-X0)/g+.5)));term[t.net].push_back(z);}
 vector<F> dist(N); VI from(N),mark(N,0),tg(N,0); int mk=0,tk=0; double pf=.6; long fails=0; int it_=0;
 auto route=[&](int n){auto&r=RT[n];r=Route();auto&tm=term[n];int k=ncl[n];if(tm.empty()||(tm.size()<2&&!plane[n]))return; vector<char> done(tm.size(),0); VI tree; size_t left=tm.size(); if(!plane[n]){done[0]=1;left--;tree=tm[0];}
  while(left){ ++mk;++tk; vector<array<double,4>> bb; int cur=-1; if(plane[n]){for(size_t i=0;i<tm.size();i++)if(!done[i]){cur=i;break;} tree=tm[cur];}
   else for(size_t i=0;i<tm.size();i++)if(!done[i]){double a=1e9,b=-1e9,e=1e9,h=-1e9;for(int j:tm[i]){tg[j]=tk;int xy=j%(W*H);a=min(a,(double)(xy%W));b=max(b,(double)(xy%W));e=min(e,(double)(xy/W));h=max(h,(double)(xy/W));}bb.push_back({a,b,e,h});}
   auto heu=[&](int i){if(plane[n])return 0.;int xy=i%(W*H);double x=xy%W,y=xy/W,m=1e18;for(auto&b:bb){double dx=max(0.,max(b[0]-x,x-b[1])),dy=max(0.,max(b[2]-y,y-b[3]));double q=max(dx,dy)+.414*min(dx,dy);m=min(m,q);}return m*g*.999;};
   priority_queue<pair<F,int>,vector<pair<F,int>>,greater<pair<F,int>>> pq; for(int i:tree){dist[i]=0;from[i]=-1;mark[i]=mk;pq.push({(F)heu(i),i});} int end=-1; vector<char> dummy; static vector<char> cls; if(cls.empty())cls.assign(N,0); static VI cm; if(cm.empty())cm.assign(N,0);
   while(pq.size()){auto[pp,i]=pq.top();pq.pop();if(cm[i]==mk)continue;cm[i]=mk; if(plane[n]&&i<0)break; if(tg[i]==tk&&!plane[n]){end=i;break;} if(i<0)break; int l=i/(W*H),xy=i%(W*H),x=xy%W,y=xy/W; F di=dist[i];
    if(plane[n]&&from[i]<-1){end=i;break;}
    for(int a=-1;a<=1;a++)for(int b=-1;b<=1;b++)if(a||b){int X=x+a,Y=y+b;if(X<0||Y<0||X>=W||Y>=H)continue;int j=id(l,Y,X);if(cm[j]==mk)continue; bool lg=legal(j,n);if(!lg&&!(tg[j]==tk&&!plane[n]&&other(j,n)>cl[k].h+.09)&&!(n1[j]==n&&d1[j]<=0&&other(j,n)>=cl[k].h+.09))continue;
      double w=g*((a&&b)?1.41421:1)*(1+hist[j])*(1+pf*occ[k][j])*((zf[j]>1&&!(n1[j]==n&&d1[j]<=0))?zf[j]:1);F nd=di+w;if(mark[j]!=mk||nd<dist[j]){mark[j]=mk;dist[j]=nd;from[j]=i;pq.push({(F)(nd+heu(j)),j});}}
    if(vlegal(xy,n)){double o=0,h=0;for(int m=0;m<L;m++){o+=occ[nc][m*W*H+xy];h+=hist[m*W*H+xy];}double w=viacost*(1+h)*(1+pf*o);
      if(plane[n]){F nd=di+w; static VI vf; // plane reached here
        // finish node: encode with a virtual entry
        if(end<0){ // keep best finish
          static double best;static int bn;static int bk=-1;if(bk!=mk){bk=mk;best=1e18;} if(nd<best){best=nd;bn=i;} if(pq.empty()||pq.top().first>=best||true){ if(pq.empty()||pq.top().first>=best){end=bn;} } if(end>=0)break;}}
      else for(int m=0;m<L;m++)if(m!=l){int j=m*W*H+xy;if(cm[j]==mk)continue;F nd=di+w;if(mark[j]!=mk||nd<dist[j]){mark[j]=mk;dist[j]=nd;from[j]=i;pq.push({(F)(nd+heu(j)),j});}}}
   }
   if(end<0){r.ok=false;fails++; if(it_==0){size_t reach=0;for(int q=0;q<N;q++)reach+=cm[q]==mk;int xy=tree[0]%(W*H);fprintf(stderr,"F %d reach %zu from %.2f %.2f l%d",n,reach,X0+(xy%W)*g,Y0+(xy/W)*g,tree[0]/(W*H));for(size_t i=0;i<tm.size();i++)if(!done[i]){xy=tm[i][tm[i].size()/2]%(W*H);fprintf(stderr," | %.2f %.2f l%d",X0+(xy%W)*g,Y0+(xy/W)*g,tm[i][0]/(W*H));}fprintf(stderr,"\n");} if(plane[n]){done[cur]=1;left--;continue;} // give up on this net part: mark nearest as done
     for(size_t i=0;i<tm.size();i++)if(!done[i]){done[i]=1;left--;break;} continue;}
   VI p;int e=end; vector<int> all; while(e>=0){all.push_back(e);e=from[e];} if(plane[n]){r.via.push_back(end);} VI sg; for(size_t q=0;q<all.size();q++){if(q&&all[q]/(W*H)!=all[q-1]/(W*H)){r.path.push_back(sg);sg.clear();r.via.push_back(all[q]);}sg.push_back(all[q]);} r.path.push_back(sg);
   if(plane[n]){done[cur]=1;left--;} else {for(int j:all)tree.push_back(j);for(int j:r.via){for(int l=0;l<L;l++)tree.push_back(l*W*H+j%(W*H));} for(size_t i=0;i<tm.size();i++)if(!done[i]&&find(tm[i].begin(),tm[i].end(),end)!=tm[i].end()){done[i]=1;left--;tree.insert(tree.end(),tm[i].begin(),tm[i].end());}}
  }};
 VI order(nn);iota(order.begin(),order.end(),0);auto sz=[&](int n){double a=1e9,b=-1e9,e=1e9,h=-1e9;for(auto&t:term[n])for(int j:t){int xy=j%(W*H);a=min(a,(double)(xy%W));b=max(b,(double)(xy%W));e=min(e,(double)(xy/W));h=max(h,(double)(xy/W));}return plane[n]?1e8:(b-a+h-e);};
 vector<double> key(nn);for(int i=0;i<nn;i++)key[i]=sz(i);sort(order.begin(),order.end(),[&](int a,int b){return key[a]<key[b];}); vector<char> bad(nn,1);
 F hinc=.3; auto conflict=[&](int n){bool b=!RT[n].ok;auto&r=RT[n];stamp(n,-1);for(auto&p:r.path)for(int i:p)if(occ[ncl[n]][i]){b=true;hist[i]+=hinc;}for(int i:r.via)for(int l=0;l<L;l++){int j=l*W*H+i%(W*H);if(occ[nc][j]){b=true;hist[j]+=hinc;}}stamp(n,1);return b;};
 mt19937 rng(atoi(c>4?v[4]:"1")); int bestn=1<<30; vector<Route> best; vector<char> bbad; int it=0,nb=0;for(;it<maxit;it++){fails=0;it_=it;for(int n:order)if(bad[n]){if(it)stamp(n,-1);auto t0=chrono::steady_clock::now();route(n);stamp(n,1);double dt=chrono::duration<double>(chrono::steady_clock::now()-t0).count();if(getenv("DBG")&&dt>.5)fprintf(stderr,"  net %d t %.1f ok %d terms %zu\n",n,dt,(int)RT[n].ok,term[n].size());}nb=0;for(int n:order){bad[n]=conflict(n);nb+=bad[n];} vector<char> bad0=bad;pf=min(12.,pf*1.12); hinc=.3f*(1+it/12); if(it>25&&nb<=20&&nb)for(int n:order)if(!bad[n]&&rng()%100<12)bad[n]=1; shuffle(order.begin(),order.end(),rng); if(nb<bestn){bestn=nb;best=RT;bbad=bad0;} fprintf(stderr,"%d bad %d fails %ld\n",it,nb,fails);if(!nb)break;}
 for(int n=0;n<nn;n++)stamp(n,-1); RT=best; bad=bbad; for(int n=0;n<nn;n++)stamp(n,1); fprintf(stderr,"best %d\n",bestn);
 {map<pair<int,int>,int> hot;for(int n=0;n<nn;n++)if(bad[n]){auto&r=RT[n];stamp(n,-1);for(auto&p:r.path)for(int i:p)if(occ[ncl[n]][i]){int xy=i%(W*H);hot[{n,(int)round((X0+(xy%W)*g))*1000+(int)round(Y0+(xy/W)*g)+500000+i/(W*H)*10000000}]++;}for(int i:r.via){int s=0;for(int l=0;l<L;l++)s+=occ[nc][l*W*H+i%(W*H)];if(s){int xy=i%(W*H);hot[{n,(int)round((X0+(xy%W)*g))*1000+(int)round(Y0+(xy/W)*g)+500000+90000000}]++;}}stamp(n,1);}for(auto&h:hot){int k=h.first.second,l=k/10000000;k%=10000000;int y=((k%1000)+500)%1000-500, x=(k-y)/1000-500; fprintf(stderr,"X %d l%d %d %d n%d\n",h.first.first,l,x,y,h.second);}}
 ofstream o(v[2]);o.precision(5);o<<fixed;for(int n=0;n<nn;n++){auto&r=RT[n];if(bad[n])o<<"B "<<n<<"\n";for(auto&p:r.path){if(p.size()<2)continue;int l=p[0]/(W*H);auto P=[&](int i){int xy=i%(W*H);return Pt{X0+(xy%W)*g,Y0+(xy/W)*g};};size_t a=0;for(size_t q=1;q<p.size();q++){if(q+1<p.size()){Pt u=P(p[q-1]),w=P(p[q]),z=P(p[q+1]);if(fabs((w.x-u.x)-(z.x-w.x))<1e-6&&fabs((w.y-u.y)-(z.y-w.y))<1e-6)continue;}Pt s=P(p[a]),e=P(p[q]);o<<"T "<<n<<" "<<l<<" "<<s.x<<" "<<s.y<<" "<<e.x<<" "<<e.y<<"\n";a=q;}}for(int i:r.via){int xy=i%(W*H);o<<"V "<<n<<" "<<X0+(xy%W)*g<<" "<<Y0+(xy/W)*g<<"\n";}}
 return nb;}
