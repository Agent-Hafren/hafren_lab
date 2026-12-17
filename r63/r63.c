// R6.3 coordinated-insertion engine: pricing-form variants.
// Base: R6.2 engine (std mode path unchanged; lambda=0.5 coord reproduces R6.2).
// Modes:
//   std    : E3/E2 count all unoccupied sites (R6.2 definition).
//   live   : E3/E2 count only live sites (unoccupied && B==0), maintained
//            incrementally: (i) new pair terms vs final live set,
//            (ii) q leaves live set, (iii) sites newly dead (B 0->1).
//   qw     : per-block exposure EB3/EB2 (unoccupied sites, split by s-block);
//            cost weights s-block by remaining-quota headroom at pick time.
//   liveqw : per-block live exposure; same weighting.
// Candidate cost = E3 + LAMBDA*E2 (weighted sum for qw/liveqw).
// Arms: coord (pricing+quota), indep (random candidate, fixed quotas),
//       mono (k=1 random). Polish only for std mode (part 2 uses wander.c).
// Usage: r63 n k arm seed lambda mode polish outfile
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>

static int igcd(int a,int b){ if(a<0)a=-a; if(b<0)b=-b; while(b){int t=a%b;a=b;b=t;} return a; }
static uint64_t rng_state;
static uint64_t xr(void){ rng_state^=rng_state<<13; rng_state^=rng_state>>7; rng_state^=rng_state<<17; return rng_state; }
static double rnd01(void){ return (xr()>>11)*(1.0/9007199254740992.0); }
static int rndint(int m){ return (int)(xr()%(uint64_t)m); }

static int n,k,b,NB;
static uint8_t *occ;
static int *B,*E3,*E2;
static double *EB3,*EB2; // per-block exposure, index s*NB+bl (qw/liveqw)
static int *PX,*PY,*PB; static uint8_t *alive; static int Pcap,Ptot=0,Palive=0;
static int *alist,*apos,*freestack; static int nalive=0,nfree=0; static int recording=1;
static int *order; static int norder=0;
static int *quota,*bcount;
static double LAMBDA=0.5;
static int use_pricing=0,use_quota=0;
static int MODE=0; // 0 std, 1 live, 2 qw, 3 liveqw
static const char* MODESTR="std";

static int blk(int x,int y){ return (y/b)*k + (x/b); }
static int idx(int x,int y){ return y*n+x; }

static int chord(int x0,int y0,int ux,int uy,int*buf){
  int c=0; int x=x0,y=y0;
  while(x-ux>=0&&x-ux<n&&y-uy>=0&&y-uy<n){ x-=ux; y-=uy; }
  while(x>=0&&x<n&&y>=0&&y<n){ buf[c++]=idx(x,y); x+=ux; y+=uy; }
  return c;
}
static int *lbuf;

static int *GCDT=NULL;
static int *dcount=NULL,*doff=NULL,*dseen=NULL,*pmem=NULL,*pdir=NULL; static int dstamp=0;
static void build_dirs(void){
  GCDT=malloc(n*n*sizeof(int));
  for(int i=0;i<n;i++) for(int j=0;j<n;j++) GCDT[i*n+j]=igcd(i,j);
  int D=(2*n)*(2*n);
  dcount=calloc(D,sizeof(int)); doff=malloc(D*sizeof(int)); dseen=calloc(D,sizeof(int));
  pmem=malloc(n*n*sizeof(int)); pdir=malloc(n*n*sizeof(int));
}
// group all sites by primitive direction from (qx,qy); returns #dirs, fills tdirs
static int *tdirs=NULL;
static int group_dirs(int qx,int qy){
  if(!tdirs) tdirs=malloc(n*n*sizeof(int));
  int nt=0; dstamp++;
  int W=2*n;
  for(int s=0;s<n*n;s++){
    int x=s%n, y=s/n; int dx=x-qx, dy=y-qy;
    if(dx==0&&dy==0){ pdir[s]=-1; continue; }
    int g=GCDT[abs(dx)*n+abs(dy)]; int ux=dx/g, uy=dy/g;
    if(ux<0||(ux==0&&uy<0)){ ux=-ux; uy=-uy; }
    int d=(ux+n)*W+(uy+n);
    pdir[s]=d;
    if(dseen[d]!=dstamp){ dseen[d]=dstamp; dcount[d]=0; tdirs[nt++]=d; }
    dcount[d]++;
  }
  int off=0;
  for(int i=0;i<nt;i++){ int d=tdirs[i]; doff[d]=off; off+=dcount[d]; dcount[d]=0; }
  for(int s=0;s<n*n;s++){ int d=pdir[s]; if(d<0) continue; pmem[doff[d]+dcount[d]++]=s; }
  return nt;
}

// ---- std mode E updates (R6.2, unchanged) ----
static void e_part_i(int qx,int qy,int sign){
  int Bq=blk(qx,qy);
  static int cnt[1024]; int touched[1024];
  int nt=group_dirs(qx,qy);
  for(int i=0;i<nt;i++){ int d=tdirs[i];
    int start=doff[d], c=dcount[d];
    int nbt=0,U=1;
    cnt[Bq]=1; touched[nbt++]=Bq;
    for(int j=0;j<c;j++){ int s=pmem[start+j]; if(occ[s]) continue; U++; int bs=blk(s%n,s/n);
      if(cnt[bs]==0) touched[nbt++]=bs; cnt[bs]++; }
    for(int j=0;j<c;j++){ int s=pmem[start+j]; if(occ[s]) continue;
      int Bp=blk(s%n,s/n);
      int t3 = U - cnt[Bp] - (Bq!=Bp?cnt[Bq]:0);
      int t2 = (U-2) - t3;
      E3[s]+=sign*t3; E2[s]+=sign*t2;
    }
    for(int j=0;j<nbt;j++) cnt[touched[j]]=0;
  }
}
static void e_part_ii(int qx,int qy,int sign,int qid){
  int Bq=blk(qx,qy);
  for(int ai=0;ai<nalive;ai++){ int a=alist[ai]; if(a==qid) continue;
    int dx=qx-PX[a], dy=qy-PY[a]; int g=igcd(dx,dy); dx/=g; dy/=g;
    int c=chord(PX[a],PY[a],dx,dy,lbuf);
    for(int i=0;i<c;i++){ int s=lbuf[i]; if(occ[s]) continue; if(s==idx(qx,qy)) continue;
      int Bp=blk(s%n,s/n);
      if(Bq!=Bp&&Bq!=PB[a]) E3[s]+=sign; else E2[s]+=sign;
    }
  }
}
// ---- qw mode E updates (per-block split of std definitions) ----
static void e_part_i_qw(int qx,int qy,int sign){
  int Bq=blk(qx,qy);
  static int cnt[1024]; int touched[1024];
  int nt=group_dirs(qx,qy);
  for(int i=0;i<nt;i++){ int d=tdirs[i];
    int start=doff[d], c=dcount[d];
    int nbt=0;
    cnt[Bq]=1; touched[nbt++]=Bq;
    for(int j=0;j<c;j++){ int s=pmem[start+j]; if(occ[s]) continue; int bs=blk(s%n,s/n);
      if(cnt[bs]==0) touched[nbt++]=bs; cnt[bs]++; }
    for(int j=0;j<c;j++){ int s=pmem[start+j]; if(occ[s]) continue;
      int Bp=blk(s%n,s/n);
      double* e3=&EB3[(size_t)s*NB]; double* e2=&EB2[(size_t)s*NB];
      for(int t=0;t<nbt;t++){ int bl=touched[t];
        if(bl!=Bp&&bl!=Bq) e3[bl]+=sign*cnt[bl]; }
      e2[Bp]+=sign*(cnt[Bp]-1-(Bq==Bp?1:0));
      if(Bq!=Bp) e2[Bq]+=sign*(cnt[Bq]-1);
    }
    for(int j=0;j<nbt;j++) cnt[touched[j]]=0;
  }
}
static void e_part_ii_qw(int qx,int qy,int sign,int qid){
  int Bq=blk(qx,qy);
  for(int ai=0;ai<nalive;ai++){ int a=alist[ai]; if(a==qid) continue;
    int dx=qx-PX[a], dy=qy-PY[a]; int g=igcd(dx,dy); dx/=g; dy/=g;
    int c=chord(PX[a],PY[a],dx,dy,lbuf);
    for(int i=0;i<c;i++){ int s=lbuf[i]; if(occ[s]) continue; if(s==idx(qx,qy)) continue;
      int Bp=blk(s%n,s/n);
      if(Bq!=Bp&&Bq!=PB[a]) EB3[(size_t)s*NB+Bq]+=sign; else EB2[(size_t)s*NB+Bq]+=sign;
    }
  }
}
// ---- B update; optionally record newly-dead sites (unocc, B 0->1) ----
static int *Dlist=NULL; static int nD=0;
static void b_update_rec(int qx,int qy,int sign,int qid,int record){
  nD=0;
  for(int ai=0;ai<nalive;ai++){ int a=alist[ai]; if(a==qid) continue;
    int dx=qx-PX[a], dy=qy-PY[a]; int g=igcd(dx,dy); dx/=g; dy/=g;
    int c=chord(PX[a],PY[a],dx,dy,lbuf);
    for(int i=0;i<c;i++){ int s=lbuf[i]; if(s==idx(qx,qy)||s==idx(PX[a],PY[a])) continue;
      if(record&&sign>0&&!occ[s]&&B[s]==0) Dlist[nD++]=s;
      B[s]+=sign; }
  }
}
static void b_update(int qx,int qy,int sign,int qid){ b_update_rec(qx,qy,sign,qid,0); }

// ---- live / liveqw incremental updates ----
// (i) new pair terms (q,a) against final live set L' (B final, occ[q]=1).
static void live_part_i(int qx,int qy){
  int Bq=blk(qx,qy);
  static int cntL[1024]; int touched[1024];
  int nt=group_dirs(qx,qy);
  for(int i=0;i<nt;i++){ int d=tdirs[i];
    int start=doff[d], c=dcount[d];
    int nbt=0,Ltot=0;
    for(int j=0;j<c;j++){ int s=pmem[start+j]; if(occ[s]||B[s]!=0) continue; Ltot++; int bs=blk(s%n,s/n);
      if(cntL[bs]==0) touched[nbt++]=bs; cntL[bs]++; }
    for(int j=0;j<c;j++){ int s=pmem[start+j]; if(occ[s]) continue;
      int Bp=blk(s%n,s/n); int islive=(B[s]==0);
      if(MODE==1){
        int t3 = Ltot - cntL[Bp] - (Bq!=Bp?cntL[Bq]:0);
        int t2 = (Ltot-islive) - t3;
        E3[s]+=t3; E2[s]+=t2;
      } else {
        double* e3=&EB3[(size_t)s*NB]; double* e2=&EB2[(size_t)s*NB];
        for(int t=0;t<nbt;t++){ int bl=touched[t];
          if(bl!=Bp&&bl!=Bq) e3[bl]+=cntL[bl]; }
        e2[Bp]+=cntL[Bp]-islive;
        if(Bq!=Bp) e2[Bq]+=cntL[Bq];
      }
    }
    for(int j=0;j<nbt;j++) cntL[touched[j]]=0;
  }
}
// (ii) q leaves live set: pairs (p,a), a in S_old.
static void live_part_ii(int qx,int qy){
  int Bq=blk(qx,qy);
  for(int ai=0;ai<nalive;ai++){ int a=alist[ai];
    int dx=qx-PX[a], dy=qy-PY[a]; int g=igcd(dx,dy); dx/=g; dy/=g;
    int c=chord(PX[a],PY[a],dx,dy,lbuf);
    for(int i=0;i<c;i++){ int s=lbuf[i]; if(occ[s]) continue; if(s==idx(qx,qy)) continue;
      int Bp=blk(s%n,s/n);
      if(MODE==1){ if(Bq!=Bp&&Bq!=PB[a]) E3[s]-=1; else E2[s]-=1; }
      else { if(Bq!=Bp&&Bq!=PB[a]) EB3[(size_t)s*NB+Bq]-=1; else EB2[(size_t)s*NB+Bq]-=1; }
    }
  }
}
// (iii) each newly-dead s: pairs (p,a), a in S_old, s on line(p,a).
// Direct chord walks per (a,s): total work sum_i |D_i|*|S_i|*chord;
// deaths concentrate at small |S|, so this beats per-s direction grouping.
static void live_part_iii(int qidx){
  (void)qidx;
  for(int di=0;di<nD;di++){ int s=Dlist[di]; int sx=s%n, sy=s/n; int Bs=blk(sx,sy);
    for(int ai=0;ai<nalive;ai++){ int a=alist[ai];
      int dx=sx-PX[a], dy=sy-PY[a]; int g=igcd(dx,dy); dx/=g; dy/=g;
      int c=chord(PX[a],PY[a],dx,dy,lbuf);
      int Ba=PB[a];
      for(int i=0;i<c;i++){ int p=lbuf[i]; if(occ[p]||p==s) continue;
        int Bp=blk(p%n,p/n);
        if(MODE==1){ if(Bs!=Bp&&Bs!=Ba) E3[p]-=1; else E2[p]-=1; }
        else { if(Bs!=Bp&&Bs!=Ba) EB3[(size_t)p*NB+Bs]-=1; else EB2[(size_t)p*NB+Bs]-=1; }
      }
    }
  }
}

static int add_point(int x,int y){
  int id = nfree? freestack[--nfree] : Ptot++;
  PX[id]=x; PY[id]=y; PB[id]=blk(x,y); alive[id]=1;
  if(MODE==0){
    e_part_i(x,y,+1);
    e_part_ii(x,y,-1,id);
    b_update(x,y,+1,id);
  } else if(MODE==2){
    e_part_i_qw(x,y,+1);
    e_part_ii_qw(x,y,-1,id);
    b_update(x,y,+1,id);
  } else { // live / liveqw
    b_update_rec(x,y,+1,id,1);
    occ[idx(x,y)]=1; Palive++; bcount[PB[id]]++;
    live_part_i(x,y);
    live_part_ii(x,y);
    live_part_iii(idx(x,y));
    apos[id]=nalive; alist[nalive++]=id;
    if(recording&&norder<Pcap) order[norder++]=idx(x,y);
    return id;
  }
  occ[idx(x,y)]=1; Palive++; bcount[PB[id]]++;
  apos[id]=nalive; alist[nalive++]=id;
  if(recording&&norder<Pcap) order[norder++]=idx(x,y);
  return id;
}
static void remove_point(int id){ // std mode only (polish)
  int x=PX[id],y=PY[id];
  alive[id]=0; occ[idx(x,y)]=0; Palive--; bcount[PB[id]]--;
  { int p=apos[id]; int last=alist[--nalive]; alist[p]=last; apos[last]=p; }
  freestack[nfree++]=id;
  b_update(x,y,-1,id);
  e_part_i(x,y,-1);
  e_part_ii(x,y,+1,id);
  int s=idx(x,y); E3[s]=0; E2[s]=0;
  static int cnt[1024]; int touched[1024];
  for(int ai=0;ai<nalive;ai++){ int a=alist[ai];
    int dx=x-PX[a], dy=y-PY[a]; int g=igcd(dx,dy); dx/=g; dy/=g;
    int c=chord(PX[a],PY[a],dx,dy,lbuf);
    int nt=0,U=0;
    for(int i=0;i<c;i++){ int t=lbuf[i]; if(occ[t]) continue; U++; int bs=blk(t%n,t/n);
      if(cnt[bs]==0) touched[nt++]=bs; cnt[bs]++; }
    int t3 = U - cnt[PB[id]] - (PB[a]!=PB[id]?cnt[PB[a]]:0);
    int t2 = (U-1) - t3;
    E3[s]+=t3; E2[s]+=t2;
    for(int i=0;i<nt;i++) cnt[touched[i]]=0;
  }
}
static int feasible(int s){ return !occ[s]&&B[s]==0; }
static double WTS[1024];
static void compute_weights(void){
  double avg=0;
  for(int bl=0;bl<NB;bl++){ int h=quota[bl]-bcount[bl]; if(h<0)h=0; avg+=h+1; }
  avg/=NB; if(avg<=0) avg=1;
  for(int bl=0;bl<NB;bl++){ int h=quota[bl]-bcount[bl]; if(h<0)h=0;
    double w=(h+1)/avg; if(w<0.05)w=0.05; if(w>4.0)w=4.0; WTS[bl]=w; }
}
static double cost(int s){
  if(MODE==0||MODE==1) return E3[s] + LAMBDA*E2[s];
  double c=0; const double* e3=&EB3[(size_t)s*NB]; const double* e2=&EB2[(size_t)s*NB];
  for(int bl=0;bl<NB;bl++) c+=WTS[bl]*(e3[bl]+LAMBDA*e2[bl]);
  return c;
}
static int pick_in_block(int bl){
  int bx=(bl%k)*b, by=(bl/k)*b;
  int best=-1; double bestscore=1e300; int feas[65536]; int nf=0;
  if(use_pricing&&(MODE==2||MODE==3)) compute_weights();
  for(int y=by;y<by+b&&y<n;y++) for(int x=bx;x<bx+b&&x<n;x++){
    int s=idx(x,y); if(!feasible(s)) continue;
    if(use_pricing){ double sc=cost(s)*(1.0+0.01*rnd01())+rnd01();
      if(sc<bestscore){bestscore=sc;best=s;} }
    else { if(nf<65536) feas[nf++]=s; }
  }
  if(use_pricing) return best;
  if(nf==0) return -1;
  return feas[rndint(nf)];
}
static int any_feasible(void){
  for(int s=0;s<n*n;s++) if(feasible(s)) return 1;
  return 0;
}
static void quota_update(int T){
  double press[1024]; double mean=0;
  for(int bl=0;bl<NB;bl++){
    int bx=(bl%k)*b, by=(bl/k)*b; long sum=0; int cnt=0;
    for(int y=by;y<by+b&&y<n;y++) for(int x=bx;x<bx+b&&x<n;x++){
      int s=idx(x,y); if(occ[s]) continue; sum+=B[s]; cnt++; }
    press[bl]=cnt? (double)sum/cnt : 0; mean+=press[bl];
  }
  mean/=NB; if(mean<=0) return;
  double newq[1024];
  for(int bl=0;bl<NB;bl++){
    double f=exp(-0.7*(press[bl]/mean-1.0));
    double q=quota[bl]*f; if(q<bcount[bl]) q=bcount[bl];
    if(q>2*b) q=2*b;
    newq[bl]=q;
  }
  double rem=T-Palive;
  double head=0; for(int bl=0;bl<NB;bl++) head+=newq[bl]-bcount[bl];
  for(int bl=0;bl<NB;bl++){
    double h = head>0? (newq[bl]-bcount[bl])*rem/head : rem/NB;
    int q=bcount[bl]+(int)floor(h);
    if(q>2*b) q=2*b; if(q<bcount[bl]) q=bcount[bl];
    quota[bl]=q;
  }
}

int main(int argc,char**argv){
  if(argc<9){ fprintf(stderr,"usage: r63 n k arm seed lambda mode polish outfile\n"); return 1; }
  n=atoi(argv[1]); k=atoi(argv[2]); const char*arm=argv[3];
  uint64_t seed=strtoull(argv[4],NULL,10); LAMBDA=atof(argv[5]);
  MODESTR=argv[6]; int polish=atoi(argv[7]); const char*outfile=argv[8];
  if(!strcmp(MODESTR,"std")) MODE=0;
  else if(!strcmp(MODESTR,"live")) MODE=1;
  else if(!strcmp(MODESTR,"qw")) MODE=2;
  else if(!strcmp(MODESTR,"liveqw")) MODE=3;
  else { fprintf(stderr,"bad mode\n"); return 1; }
  if(polish>0&&MODE!=0){ fprintf(stderr,"polish only in std mode\n"); return 1; }
  rng_state=seed*2654435761ULL+12345; if(!rng_state) rng_state=1;
  if(!strcmp(arm,"coord")){use_pricing=1;use_quota=1;}
  else if(!strcmp(arm,"indep")){use_pricing=0;use_quota=0;}
  else if(!strcmp(arm,"mono")){use_pricing=0;use_quota=0;k=1;}
  else { fprintf(stderr,"bad arm\n"); return 1; }
  b=n/k; NB=k*k;
  occ=calloc(n*n,1); B=calloc(n*n,sizeof(int)); E3=calloc(n*n,sizeof(int)); E2=calloc(n*n,sizeof(int));
  EB3=calloc((size_t)n*n*NB,sizeof(double)); EB2=calloc((size_t)n*n*NB,sizeof(double));
  Dlist=malloc(n*n*sizeof(int));
  Pcap=4*n+10000; PX=malloc(Pcap*sizeof(int)); PY=malloc(Pcap*sizeof(int));
  PB=malloc(Pcap*sizeof(int)); alive=calloc(Pcap,1); order=malloc(Pcap*sizeof(int));
  alist=malloc(Pcap*sizeof(int)); apos=malloc(Pcap*sizeof(int)); freestack=malloc(Pcap*sizeof(int));
  quota=malloc(NB*sizeof(int)); bcount=calloc(NB,sizeof(int));
  lbuf=malloc((2*n+16)*sizeof(int));
  build_dirs();
  int T=2*n;
  for(int bl=0;bl<NB;bl++) quota[bl]=(T+NB-1)/NB;
  int rounds=0,overflows=0;
  int *border=malloc(NB*sizeof(int));
  while(Palive<T){
    for(int i=0;i<NB;i++) border[i]=i;
    for(int i=0;i<NB;i++) for(int j=i+1;j<NB;j++)
      if(quota[border[j]]-bcount[border[j]] > quota[border[i]]-bcount[border[i]]){
        int t=border[i];border[i]=border[j];border[j]=t; }
    int inserted=0;
    for(int bi=0;bi<NB;bi++){ int bl=border[bi];
      if(bcount[bl]>=quota[bl]) continue;
      int s=pick_in_block(bl);
      if(s<0) continue;
      add_point(s%n,s/n); inserted++;
      if(Palive>=T) break;
    }
    rounds++;
    if(use_quota) quota_update(T);
    if(inserted==0){
      if(!any_feasible()) break;
      int granted=0;
      for(int bl=0;bl<NB;bl++){ int bx=(bl%k)*b,by=(bl/k)*b; int has=0;
        for(int y=by;y<by+b&&y<n&&!has;y++)for(int x=bx;x<bx+b&&x<n;x++) if(feasible(idx(x,y))){has=1;break;}
        if(has){ quota[bl]+=4; if(quota[bl]>2*b) quota[bl]=2*b; granted++; } }
      overflows++;
      if(!granted||overflows>10000) break;
    }
    if(rounds>100000) break;
  }
  int P_ins=Palive;
  // E consistency check vs brute force, per mode definition
  double echeck=0;
  {
    static int cnt[1024]; int touched[1024]; int checked=0;
    static double bf3[1024], bf2[1024];
    for(int t=0;t<20000&&checked<200;t++){
      int s=rndint(n*n); if(occ[s]) continue; checked++;
      int x=s%n,y=s/n; int Bp=blk(x,y);
      long e3=0,e2=0;
      for(int bl=0;bl<NB;bl++){ bf3[bl]=0; bf2[bl]=0; }
      for(int ai=0;ai<nalive;ai++){ int a=alist[ai];
        int dx=x-PX[a],dy=y-PY[a]; int g=igcd(dx,dy); dx/=g;dy/=g;
        int c=chord(PX[a],PY[a],dx,dy,lbuf);
        int nt=0,U=0;
        for(int i=0;i<c;i++){ int u=lbuf[i]; if(occ[u]) continue;
          if((MODE==1||MODE==3)&&B[u]!=0) continue;
          U++; int bs=blk(u%n,u/n);
          if(cnt[bs]==0) touched[nt++]=bs; cnt[bs]++; }
        int Ba=PB[a];
        if(MODE==0||MODE==1){
          int t3 = U - cnt[Bp] - (Ba!=Bp?cnt[Ba]:0);
          int sub = (MODE==0)? 1 : (B[s]==0?1:0);
          int t2 = (U-sub) - t3;
          e3+=t3; e2+=t2;
        } else {
          int isact = (MODE==2)? 1 : (B[s]==0?1:0);
          for(int tt=0;tt<nt;tt++){ int bl=touched[tt];
            if(bl!=Bp&&bl!=Ba) bf3[bl]+=cnt[bl]; }
          bf2[Bp]+=cnt[Bp]-isact;
          if(Ba!=Bp) bf2[Ba]+=cnt[Ba];
        }
        for(int i=0;i<nt;i++) cnt[touched[i]]=0;
      }
      if(MODE==0||MODE==1){
        double d3=fabs((double)e3-E3[s]), d2=fabs((double)e2-E2[s]);
        if(d3>echeck) echeck=d3; if(d2>echeck) echeck=d2;
      } else {
        for(int bl=0;bl<NB;bl++){
          double d3=fabs(bf3[bl]-EB3[(size_t)s*NB+bl]), d2=fabs(bf2[bl]-EB2[(size_t)s*NB+bl]);
          if(d3>echeck) echeck=d3; if(d2>echeck) echeck=d2;
        }
      }
    }
  }
  int polish_best=Palive, polish_acc=0;
  recording=0;
  if(polish>0){
    int *alive_ids=malloc(Pcap*sizeof(int));
    for(int it=0;it<polish;it++){
      int na=nalive; for(int i=0;i<na;i++) alive_ids[i]=alist[i];
      int d = (rnd01()<0.3)? 15+rndint(26) : 6+rndint(9); if(d>na) d=na;
      int del[64]; int ndel=0; int delx[64],dely[64];
      for(int i=0;i<d;i++){ int j=rndint(na); int id=alive_ids[j];
        int dup=0; for(int t=0;t<ndel;t++) if(del[t]==id) dup=1;
        if(dup){i--;continue;} del[ndel]=id; delx[ndel]=PX[id]; dely[ndel]=PY[id]; ndel++; }
      int before=Palive;
      for(int i=0;i<ndel;i++) remove_point(del[i]);
      int added[256]; int nadd=0;
      while(1){
        int best=-1; double bs=1e300; int feas[8192]; int nf=0;
        for(int s=0;s<n*n;s++){ if(!feasible(s)) continue;
          if(use_pricing){ double sc=cost(s)*(1.0+0.02*rnd01()); if(sc<bs){bs=sc;best=s;} }
          else if(nf<8192) feas[nf++]=s; }
        int s = use_pricing? best : (nf? feas[rndint(nf)] : -1);
        if(s<0) break;
        if(nadd<256) added[nadd++]=add_point(s%n,s/n); else add_point(s%n,s/n);
      }
      if(Palive>=before){ polish_acc++; if(Palive>polish_best) polish_best=Palive; }
      else if(Palive==before-1 && rnd01()<0.3){ polish_acc++; }
      else {
        for(int i=0;i<nadd;i++) remove_point(added[i]);
        for(int i=0;i<ndel;i++) add_point(delx[i],dely[i]);
      }
    }
    free(alive_ids);
  }
  long bad=0;
  {
    int *ids=malloc(Pcap*sizeof(int)); int na=nalive;
    for(int i=0;i<na;i++) ids[i]=alist[i];
    typedef struct{int dx,dy;} DE;
    DE *ents=malloc(sizeof(DE)*(na>0?na:1));
    for(int ii=0;ii<na;ii++){ int i=ids[ii]; int cnt=0;
      for(int jj=0;jj<na;jj++){ if(jj==ii) continue; int j=ids[jj];
        int dx=PX[j]-PX[i],dy=PY[j]-PY[i]; int g=igcd(dx,dy); dx/=g;dy/=g;
        if(dx<0||(dx==0&&dy<0)){dx=-dx;dy=-dy;}
        ents[cnt++]=(DE){dx,dy}; }
      for(int u=0;u<cnt;u++) for(int v=u+1;v<cnt;v++)
        if(ents[u].dx==ents[v].dx&&ents[u].dy==ents[v].dy) bad++;
    }
    free(ids); free(ents);
  }
  FILE*f=fopen(outfile,"w");
  fprintf(f,"{\"n\":%d,\"k\":%d,\"b\":%d,\"arm\":\"%s\",\"seed\":%llu,\"lambda\":%.3f,\"mode\":\"%s\",\"T\":%d,\"P_insert\":%d,\"P_final\":%d,\"ratio_final\":%.6f,\"triples_check\":%ld,\"rounds\":%d,\"overflows\":%d,\"polish_iters\":%d,\"polish_best\":%d,\"polish_acc\":%d,\"echeck\":%.3f,\"order\":[",
    n,k,b,arm,(unsigned long long)seed,LAMBDA,MODESTR,T,P_ins,Palive,(double)Palive/n,bad,rounds,overflows,polish,polish_best,polish_acc,echeck);
  for(int i=0;i<norder&&i<P_ins;i++){ int s=order[i]; fprintf(f,"%s[%d,%d]",i?",":"",s%n,s/n); }
  fprintf(f,"],\"set\":[");
  int first=1;
  for(int i=0;i<nalive;i++){ int id=alist[i]; fprintf(f,"%s[%d,%d]",first?"":",",PX[id],PY[id]); first=0; }
  fprintf(f,"]}\n"); fclose(f);
  printf("{\"n\":%d,\"k\":%d,\"arm\":\"%s\",\"seed\":%llu,\"mode\":\"%s\",\"lambda\":%.3f,\"P_insert\":%d,\"P_final\":%d,\"ratio\":%.4f,\"bad\":%ld,\"overflows\":%d,\"echeck\":%.3f}\n",
    n,k,arm,(unsigned long long)seed,MODESTR,LAMBDA,P_ins,Palive,(double)Palive/n,bad,overflows,echeck);
  return 0;
}
