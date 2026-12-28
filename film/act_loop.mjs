// Every robot is its own physics simulation with the trained controller; nothing is animated by hand. Only the goals are scripted.
import fs from 'fs'; const S=new URL('../web/',import.meta.url).pathname; const {default:load}=await import(S+'mujoco.js'); const {Walker,readPolicy}=await import(S+'walker.js'); const K=await import(S+'kitchen.js');
const mj=await load({wasmBinary:fs.readFileSync(S+'mujoco.wasm')}),R=JSON.parse(fs.readFileSync(S+'control.json')),b=Buffer.from(fs.readFileSync(S+'body_60min.b64.txt','utf8'),'base64'),P=readPolicy(b.buffer.slice(b.byteOffset,b.byteOffset+b.length),R.layers);
let seed=11; const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647, U=(a,b)=>a+(b-a)*rnd(), clip=(v,a,b)=>Math.max(a,Math.min(b,v)), wrap=a=>Math.atan2(Math.sin(a),Math.cos(a));
const front=s=>s.x+(s.yaw===0?-1:1)*0; // station origin is its front
// the hall of the video: rows of kitchens that all face the same way. 10 x 5 of them are simulated one by one
const PX=2.6, PY=2.9, NX=10, NY=5; K.HALL[0]=40; K.HALL[1]=60; K.STATIONS.length=0; for(let i=0;i<NX;i++)for(let j=0;j<NY;j++)K.STATIONS.push({x:(i+.5-NX/2)*PX,y:(j-(NY-1)/2)*PY,yaw:0,state:i===5?'closed':['closed','upper','lower','upper','closed','lower','upper'][(i*3+j*5)%7],i:i*NY+j});
const xml=K.withKitchens(fs.readFileSync(S+'walk.txt','utf8')), w=new Walker(mj,xml,R,P,[0,0,0]);
const FPS=30, WARM=7, LEN=14, N=FPS*LEN, bodies=R.names, ids=['pelvis',...R.names].map(n=>mj.mj_name2id(w.m,mj.mjtObj.mjOBJ_BODY.value,n));
// goals for the hands in the station's own frame: [forward, left, up]
const G={ L:[[.14,.30,.97],[.20,.40,.99],[.10,.22,1.0],[.17,.24,1.03],[.05,.34,.98],[.21,.33,.93]], R:[[.17,-.12,.99],[.24,-.17,.99],[.10,.02,.98],[.05,-.10,1.0],[.15,.12,1.0]], DU:[[-.08,-.28,.70],[-.02,-.24,.73],[-.13,-.32,.71]], DL:[[-.18,-.30,.52],[-.12,-.24,.54]] };
const stats=[]; const out=[]; const names=[];
function record(plan,start){ w.start=start; w.reset(); const F=new Float32Array(N*ids.length*7); let f=0, worst=1; const T=(WARM+LEN)*200; const st={}; plan.init?.(st);
  for(let t=0;t<T;t++){ if(w.k===0) plan.step(st,t/200); if(w.k===0&&st.look){ w.decide=w.decide_??w.decide; }
    w.tick(); if(w.k===1&&st.neck!==undefined) w.target[w.ix.neck_yaw]=st.neck;
    if(t>=WARM*200&&((t-WARM*200)%(200/FPS)<1)&&f<N){ const p=w.d.xpos,q=w.d.xquat; ids.forEach((b,i)=>{const o=(f*ids.length+i)*7; for(let k=0;k<3;k++)F[o+k]=p[3*b+k]; for(let k=0;k<4;k++)F[o+3+k]=q[4*b+k];}); f++; }
    if(w.fell) return null; }
  return F; }
const ease=u=>u*u*u*(10-15*u+6*u*u);
function worker(s){ const c=Math.cos(s.yaw),n=Math.sin(s.yaw),W=([u,v,z])=>[s.x+c*u-n*v,s.y+n*u+c*v,z], side=.15, off=s.state==='closed'?.30:.38; const cur=[null,null];
  const loc=p=>{const dx=p[0]-s.x,dy=p[1]-s.y;return [c*dx+n*dy,-n*dx+c*dy,p[2]]};
  const next=(st,h,t)=>{ let set=h?G.R:G.L, low=0; if(h&&s.state==='upper'&&rnd()<.45&&!st.was){set=G.DU;low=1} if(h&&s.state==='lower'&&rnd()<.45&&!st.was){set=G.DL;low=1} if(h)st.was=low; const g=set[Math.floor(rnd()*set.length)].map(v=>v+U(-.02,.02)), f=loc(st.p[h]??w.hand(h)); const P=[f]; const out=p=>p[0]<-.03||p[2]>.9; const over=p=>p[0]>-.03;
    if(over(g)&&f[2]<.95) P.push([Math.min(f[0],-.17),(f[1]*.6+g[1]*.4),1.06]); if(low&&over(f)) P.push([-.19,g[1],1.05]); P.push(g); const L=P.slice(1).map((p,i)=>Math.hypot(...p.map((v,k)=>v-P[i][k]))); st.m[h]={P,L,t0:t,d:Math.max(.7,L.reduce((a,b)=>a+b,0)/U(.38,.55)),hold:U(.2,.8)}; };
  return {start:[s.x-.55*c-side*n,s.y-.55*n+side*c,s.yaw], plan:{init(st){st.p=[null,null];st.m=[null,null];st.go=U(.3,1.6)}, step(st,t){ w.want=[0,0,0,w.want[3],w.want[4]]; 
    if(!st.near){ w.armGoal=[[-.75,.14,.1,-1.55,0,0,0],[-.75,-.14,-.1,-1.55,0,0,0]]; w.want[3]=R.h0; w.want[4]=0; const q=loc([...w.d.qpos.slice(0,3)]), a=wrap(s.yaw-w.yaw); if(t>1.6&&q[0]<-off-.02){ w.want[0]=clip(1.2*(-off-q[0]),.1,.2); w.want[2]=clip(2*a,-.3,.3); if(Math.abs(w.want[2])<.1)w.want[2]=0; } else if(t>1.6){ st.near=1; st.go=t+U(.1,.8); } return; }
    if(t<st.go)return;
    for(const h of [0,1]){ const m=st.m[h]; if(!m||t>m.t0+m.d+m.hold) next(st,h,t); const q=st.m[h]; if(st.p[h]&&Math.hypot(...w.hand(h).map((v,i)=>v-st.p[h][i]))>.07&&t<q.t0+q.d+3)q.t0+=.02; const u=ease(clip((t-q.t0)/q.d,0,1)); let l=u*q.L.reduce((a,b)=>a+b,0),i=0; while(i<q.L.length-1&&l>q.L[i])l-=q.L[i++]; const k=q.L[i]?Math.min(1,l/q.L[i]):1, z=q.P[i].map((v,j)=>v+(q.P[i+1][j]-v)*k), a=W(z); st.f??=[null,null]; st.f[h]=st.f[h]?st.f[h].map((v,j)=>v+(a[j]-v)*.18):a; st.p[h]=st.f[h]; }
    const lead=st.p[1][2]<st.p[0][2]-.05?1:0; w.reach(lead,st.p[lead]); st.h=(st.h??w.want[3])+(w.want[3]-(st.h??w.want[3]))*.04; st.l=(st.l??0)+(w.want[4]-(st.l??0))*.04; if(st.p[lead][2]>.85){ st.h=Math.max(st.h,st.h+(.765-st.h)*.05); st.l=Math.min(st.l,st.l+(.2-st.l)*.06); } w.want[3]=st.h; w.want[4]=st.l; other(1-lead,st.p[1-lead]);
    const g=st.p[lead],q=w.d.qpos,a=wrap(Math.atan2(g[1]-q[1],g[0]-q[0])-w.yaw); st.neck=(st.neck??0)+(clip(a,-1,1)*.8-(st.neck??0))*.06; }}}; }
function other(s,p){ const d=w.d,b=w.torso,X=d.xmat,e=[0,1,2].map(i=>p[i]-d.xpos[3*b+i]),t=[0,1,2].map(i=>X[9*b+i]*e[0]+X[9*b+3+i]*e[1]+X[9*b+6+i]*e[2]); w.armGoal[s]=w.arms.reach(s,w.armGoal[s]??w.arm[s],t).a; }
/** walk through way points: [x, y] or stop with a heading */
function walker(pts,v){ return {init(st){st.i=1}, step(st){ const q=w.d.qpos; let p=pts[st.i]; if(Math.hypot(p[0]-q[0],p[1]-q[1])<.35&&st.i<pts.length-1)p=pts[++st.i]; const a=wrap(Math.atan2(p[1]-q[1],p[0]-q[0])-w.yaw),d=Math.hypot(p[0]-q[0],p[1]-q[1]); const go=d>.12||st.i<pts.length-1; w.want=[go?v*Math.max(0,Math.cos(a))*clip(d/.6,.3,1):0,0,go?clip(1.6*a,-.8,.8):0,R.h0,0]; if(Math.hypot(w.want[0])<.08&&Math.abs(w.want[2])<.1)w.want[0]=w.want[2]=0; st.neck=clip(a,-.5,.5); }}; }
const done=[],bad=[]; const add=(name,F)=>{ if(F){names.push(name);out.push(Buffer.from(F.buffer));done.push(name)}else bad.push(name) };
const t0=performance.now();
for(const s of K.STATIONS){ if(process.env.NOWORK)break; const j=worker(s); let F=null; for(let k=0;k<3&&!F;k++)F=record(j.plan,j.start); add('work_'+s.i,F); }
// standing robots (opening shot): at ease beside the bench, looking about a little; and three that walk down a lane between two rows
for(let k=0;k<6;k++){ const a=U(-.25,.25),w1=U(.2,.5),b=U(0,6); add('idle_'+k,record({init(st){st.neck=0}, step(st,t){ w.want=[0,0,0,R.h0,0]; st.neck=a+.3*Math.sin(w1*t+b); }},[-13.6,0,-Math.PI/2])); }
const lane=.38; for(let k=0;k<4;k++){ const y0=-6.5+k*2.1; add('walk_'+k,record(walker([[lane,y0],[lane,y0+4],[lane,y0+22]],.62+.03*(k%2)),[lane,y0,Math.PI/2])); }
fs.writeFileSync('motion.bin',Buffer.concat(out)); fs.writeFileSync('motion.json',JSON.stringify({fps:FPS,frames:N,bodies:['pelvis',...R.names],robots:names,stations:K.STATIONS,hall:[PX,PY,NX,NY]})); console.log(done.length,'robots ok,',bad.length,'fell:',bad.join(' '),((performance.now()-t0)/1000).toFixed(0),'s'); 
