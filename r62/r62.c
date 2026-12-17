// R6.2 coordinated block insertion engine.
// Maintains NTIL set by construction (insert only sites with B==0).
// B[s]  = #pairs of S blocking s.  Feasible iff !occ && B==0.
// E3[p] = sum_{a in S} #{s unocc on line(p,a), s!=p,a, block(s) not in {Bp,Ba}}
// E2[p] = sum_{a in S} #{s unocc on line(p,a), s!=p,a, block(s) in {Bp,Ba}}
// Candidate cost = E3 + LAMBDA*E2  (three-block-diagonal exposure priced).
// Arms: coord (pricing+quota updates), price (pricing, fixed quotas),
//       quota (random candidate, quota updates), indep (random, fixed),
//       mono  (k=1 random; pricing irrelevant).
// Usage: r62 n k arm seed lambda polish_iters outfile
// Output: JSON file with insertion order + final set; stats JSON to stdout.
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
static int *PX,*PY,*PB; static uint8_t *alive; static int Pcap,Ptot=0,Palive=0;
static int *alist,*apos,*freestack; static int nalive=0,nfree=0; static int recording=1;
static int *order; static int norder=0; // insertion order of point ids (first insertion)
static int *quota,*bcount;
static double LAMBDA=0.5;
static int use_pricing=0,use_quota=0;

static int blk(int x,int y){ return (y/b)*k + (x/b); }
static int idx(int x,int y){ return y*n+x; }

// collect sites on chord through (x0,y0) dir (ux,uy) primitive; returns count
static int chord(int x0,int y0,int ux,int uy,int*buf){
  int c=0; int x=x0,y=y0;
  while(x-ux>=0&&x-ux<n&&y-uy>=0&&y-uy<n){ x-=ux; y-=uy; }
  while(x>=0&&x<n&&y>=0&&y<n){ buf[c++]=idx(x,y); x+=ux; y+=uy; }
  return c;
}
static int *lbuf; // size 2n+5

// E-update part (i): add (sign=+1) or subtract (sign=-1) t(p,q) terms for all p.
// Uses current occ[] (q unoccupied). t3 = U - cnt[Bp] - (Bq!=Bp?cnt[Bq]:0); t2=(U-2)-t3.
static int *GCDT=NULL; // (n x n) gcd table
static int *dcount=NULL,*doff=NULL,*dseen=NULL,*pmem=NULL,*pdir=NULL; static int dstamp=0;
static void build_dirs(void){
  GCDT=malloc(n*n*sizeof(int));
  for(int i=0;i<n;i++) for(int j=0;j<n;j++) GCDT[i*n+j]=igcd(i,j);
  int D=(2*n)*(2*n);
  dcount=calloc(D,sizeof(int)); doff=malloc(D*sizeof(int)); dseen=calloc(D,sizeof(int));
  pmem=malloc(n*n*sizeof(int)); pdir=malloc(n*n*sizeof(int));
}
static void e_part_i(int qx,int qy,int sign){
  int Bq=blk(qx,qy);
  static int cnt[1024]; int touched[1024];
  static int *tdirs=NULL; if(!tdirs) tdirs=malloc(n*n*sizeof(int));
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
  for(int i=0;i<nt;i++){ int d=tdirs[i];
    int start=doff[d], c=dcount[d];
    int nbt=0,U=1; // q itself unoccupied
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
// E-update part (ii): s=q transitions: sign=+1 when q becomes unoccupied (add back),
// sign=-1 when q becomes occupied (remove). For each alive a!=q, p on line(a,q):
// E3[p] += sign * [Bq notin {Bp,Ba}]; E2[p] += sign * [Bq in {Bp,Ba}].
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
static void b_update(int qx,int qy,int sign,int qid){
  for(int ai=0;ai<nalive;ai++){ int a=alist[ai]; if(a==qid) continue;
    int dx=qx-PX[a], dy=qy-PY[a]; int g=igcd(dx,dy); dx/=g; dy/=g;
    int c=chord(PX[a],PY[a],dx,dy,lbuf);
    for(int i=0;i<c;i++){ int s=lbuf[i]; if(s==idx(qx,qy)||s==idx(PX[a],PY[a])) continue; B[s]+=sign; }
  }
}
static int add_point(int x,int y){
  int id = nfree? freestack[--nfree] : Ptot++;
  PX[id]=x; PY[id]=y; PB[id]=blk(x,y); alive[id]=1;
  e_part_i(x,y,+1);
  e_part_ii(x,y,-1,id);
  b_update(x,y,+1,id);
  occ[idx(x,y)]=1; Palive++; bcount[PB[id]]++;
  apos[id]=nalive; alist[nalive++]=id;
  if(recording&&norder<Pcap) order[norder++]=idx(x,y);
  return id;
}
static void remove_point(int id){
  int x=PX[id],y=PY[id];
  alive[id]=0; occ[idx(x,y)]=0; Palive--; bcount[PB[id]]--;
  { int p=apos[id]; int last=alist[--nalive]; alist[p]=last; apos[last]=p; }
  freestack[nfree++]=id;
  b_update(x,y,-1,id);
  e_part_i(x,y,-1);
  e_part_ii(x,y,+1,id);
  // recompute E at q itself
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
static double cost(int s){ return E3[s] + LAMBDA*E2[s]; }

// pick candidate in block bl: returns site or -1
static int pick_in_block(int bl){
  int bx=(bl%k)*b, by=(bl/k)*b;
  int best=-1; double bestscore=1e300; int feas[65536]; int nf=0;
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
  double newq[1024]; double tot=0;
  for(int bl=0;bl<NB;bl++){
    double f=exp(-0.7*(press[bl]/mean-1.0));
    double q=quota[bl]*f; if(q<bcount[bl]) q=bcount[bl];
    if(q>2*b) q=2*b;
    newq[bl]=q; tot+=q;
  }
  double rem=T-Palive; double base=0;
  for(int bl=0;bl<NB;bl++) base+=bcount[bl];
  // scale the headroom (newq-count) so total headroom = rem
  double head=0; for(int bl=0;bl<NB;bl++) head+=newq[bl]-bcount[bl];
  for(int bl=0;bl<NB;bl++){
    double h = head>0? (newq[bl]-bcount[bl])*rem/head : rem/NB;
    int q=bcount[bl]+(int)floor(h);
    if(q>2*b) q=2*b; if(q<bcount[bl]) q=bcount[bl];
    quota[bl]=q;
  }
}
int cmpint(const void*a,const void*b){ int x=*(const int*)a,y=*(const int*)b; return (x<y)?-1:(x>y); }

int main(int argc,char**argv){
  if(argc<8){ fprintf(stderr,"usage: r62 n k arm seed lambda polish outfile\n"); return 1; }
  n=atoi(argv[1]); k=atoi(argv[2]); const char*arm=argv[3];
  uint64_t seed=strtoull(argv[4],NULL,10); LAMBDA=atof(argv[5]);
  int polish=atoi(argv[6]); const char*outfile=argv[7];
  rng_state=seed*2654435761ULL+12345; if(!rng_state) rng_state=1;
  if(!strcmp(arm,"coord")){use_pricing=1;use_quota=1;}
  else if(!strcmp(arm,"price")){use_pricing=1;use_quota=0;}
  else if(!strcmp(arm,"quota")){use_pricing=0;use_quota=1;}
  else if(!strcmp(arm,"indep")){use_pricing=0;use_quota=0;}
  else if(!strcmp(arm,"mono")){use_pricing=0;use_quota=0;k=1;}
  else { fprintf(stderr,"bad arm\n"); return 1; }
  b=n/k; NB=k*k;
  occ=calloc(n*n,1); B=calloc(n*n,sizeof(int)); E3=calloc(n*n,sizeof(int)); E2=calloc(n*n,sizeof(int));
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
    // order blocks by deficit desc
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
      // overflow: grant +4 quota to every block containing a feasible site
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
  // E consistency check: recompute E3/E2 brute-force at 200 sampled unoccupied sites
  long echeck=0;
  {
    static int cnt[1024]; int touched[1024]; int checked=0;
    for(int t=0;t<20000&&checked<200;t++){
      int s=rndint(n*n); if(occ[s]) continue; checked++;
      int x=s%n,y=s/n; long e3=0,e2=0;
      for(int ai=0;ai<nalive;ai++){ int a=alist[ai];
        int dx=x-PX[a],dy=y-PY[a]; int g=igcd(dx,dy); dx/=g;dy/=g;
        int c=chord(PX[a],PY[a],dx,dy,lbuf);
        int nt=0,U=0;
        for(int i=0;i<c;i++){ int u=lbuf[i]; if(occ[u]) continue; U++; int bs=blk(u%n,u/n);
          if(cnt[bs]==0) touched[nt++]=bs; cnt[bs]++; }
        int Bp=blk(x,y);
        int t3 = U - cnt[Bp] - (PB[a]!=Bp?cnt[PB[a]]:0);
        int t2 = (U-1) - t3;
        e3+=t3; e2+=t2;
        for(int i=0;i<nt;i++) cnt[touched[i]]=0;
      }
      long d3=labs(e3-E3[s]), d2=labs(e2-E2[s]);
      if(d3>echeck) echeck=d3; if(d2>echeck) echeck=d2;
    }
  }
  // snapshot insertion-order set (prefixes reconstructible from order[])
  // polish: iterated delete-refill
  int polish_best=Palive, polish_acc=0;
  recording=0;
  if(polish>0){
    int *alive_ids=malloc(Pcap*sizeof(int));
    for(int it=0;it<polish;it++){
      int na=nalive; for(int i=0;i<na;i++) alive_ids[i]=alist[i];
      int d = (rnd01()<0.3)? 15+rndint(26) : 6+rndint(9); if(d>na) d=na;
      int del[64]; int ndel=0; int delx[64],dely[64];
      // pick d distinct
      for(int i=0;i<d;i++){ int j=rndint(na); int id=alive_ids[j];
        int dup=0; for(int t=0;t<ndel;t++) if(del[t]==id) dup=1;
        if(dup){i--;continue;} del[ndel]=id; delx[ndel]=PX[id]; dely[ndel]=PY[id]; ndel++; }
      int before=Palive;
      for(int i=0;i<ndel;i++) remove_point(del[i]);
      int added[256]; int nadd=0;
      // refill: scan all feasible sites; priced arms take min cost (with noise),
      // random arms take uniform feasible. Refill to maximal, not just to before.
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
        // revert: remove added, re-add deleted (as new ids at same sites)
        for(int i=0;i<nadd;i++) remove_point(added[i]);
        for(int i=0;i<ndel;i++) add_point(delx[i],dely[i]);
      }
    }
    free(alive_ids);
  }
  // verify triples via B consistency: every point's site must have B==0 wrt pairs not involving it;
  // direct check: for each point, direction counts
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
      // count duplicates
      for(int u=0;u<cnt;u++) for(int v=u+1;v<cnt;v++)
        if(ents[u].dx==ents[v].dx&&ents[u].dy==ents[v].dy) bad++;
    }
    free(ids); free(ents);
  }
  // write output JSON
  FILE*f=fopen(outfile,"w");
  fprintf(f,"{\"n\":%d,\"k\":%d,\"b\":%d,\"arm\":\"%s\",\"seed\":%llu,\"lambda\":%.3f,\"T\":%d,\"P_insert\":%d,\"P_final\":%d,\"ratio_final\":%.6f,\"triples_check\":%ld,\"rounds\":%d,\"overflows\":%d,\"polish_iters\":%d,\"polish_best\":%d,\"polish_acc\":%d,\"order\":[",
    n,k,b,arm,(unsigned long long)seed,LAMBDA,T,P_ins,Palive,(double)Palive/n,bad,rounds,overflows,polish,polish_best,polish_acc);
  for(int i=0;i<norder&&i<P_ins;i++){ int s=order[i]; fprintf(f,"%s[%d,%d]",i?",":"",s%n,s/n); }
  fprintf(f,"],\"set\":[");
  int first=1;
  for(int i=0;i<nalive;i++){ int id=alist[i]; fprintf(f,"%s[%d,%d]",first?"":",",PX[id],PY[id]); first=0; }
  fprintf(f,"]}\n"); fclose(f);
  printf("{\"n\":%d,\"k\":%d,\"arm\":\"%s\",\"seed\":%llu,\"P_insert\":%d,\"P_final\":%d,\"ratio\":%.4f,\"bad\":%ld,\"overflows\":%d,\"echeck\":%ld}\n",
    n,k,arm,(unsigned long long)seed,P_ins,Palive,(double)Palive/n,bad,overflows,echeck);
  return 0;
}
