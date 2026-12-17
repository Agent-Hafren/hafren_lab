/* C26 soft-bias wander miner, derived from C23 wander_mask.c.
   Adds per-cell acceptance byte qmap (0..255): refill pass 1 accepts a
   feasible cell with prob q/255 (draw skipped when q==255), pass 2 accepts
   all remaining feasible cells. q==255 everywhere reproduces C23 exactly.
   Extra input after mask lines: n lines of 2n hex chars (q per cell).
   Identical move semantics (modeset 6 mixed + row-conversion) and
   fcount-incremental state. Shape mask replaced by an explicit allowed
   bitmap plus per-row and per-column caps.
   Cell feasible iff allowed && !inS && fcount==0 && rowc<rowcap[y]
   && colc<colcap[x].
   Input: n wander seed modeset / rowcap / colcap / k / x y... /
   n mask lines of n chars (1=allowed), line y for row y.

   Output: best size then points. Stderr CKPT/STAT as C18. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>

static uint64_t rng_state;
static uint64_t xr(void){ uint64_t x=rng_state; x^=x<<13; x^=x>>7; x^=x<<17; rng_state=x; return x; }
static int rnd(int m){ return (int)(xr() % (uint64_t)m); }

static int n;
static int *rowcap, *colcap;
static int *fcount;
static unsigned char *inS, *allowed;
static unsigned char *qmap;
static int *rowc, *colc;
static int *Sx, *Sy, Slen;
static int *pool_g;

static int igcd(int a,int b){ if(a<0)a=-a; if(b<0)b=-b; while(b){int t=a%b;a=b;b=t;} return a; }

static void line_add(int px,int py,int qx,int qy,int delta){
    int dx=qx-px, dy=qy-py; int g=igcd(dx,dy); if(!g) return; dx/=g; dy/=g;
    int x=px,y=py;
    while(x>=0&&x<n&&y>=0&&y<n){ fcount[y*n+x]+=delta; x+=dx; y+=dy; }
    x=px-dx; y=py-dy;
    while(x>=0&&x<n&&y>=0&&y<n){ fcount[y*n+x]+=delta; x-=dx; y-=dy; }
}
static int feasible(int x,int y){
    return allowed[y*n+x] && !inS[y*n+x] && fcount[y*n+x]==0 && rowc[y]<rowcap[y] && colc[x]<colcap[x];
}
static void add_pt(int x,int y){
    for(int i=0;i<Slen;i++) line_add(x,y,Sx[i],Sy[i],+1);
    Sx[Slen]=x; Sy[Slen]=y; Slen++;
    inS[y*n+x]=1; rowc[y]++; colc[x]++;
}
static void del_pt_at(int idx){
    int x=Sx[idx], y=Sy[idx];
    for(int i=0;i<Slen;i++){ if(i==idx) continue; line_add(x,y,Sx[i],Sy[i],-1); }
    Slen--; Sx[idx]=Sx[Slen]; Sy[idx]=Sy[Slen];
    inS[y*n+x]=0; rowc[y]--; colc[x]--;
}
static void refill(void){
    int N=n*n;
    for(int i=N-1;i>0;i--){ int j=(int)(((xr()>>11)*(uint64_t)(i+1))>>53); int t=pool_g[i]; pool_g[i]=pool_g[j]; pool_g[j]=t; }
    for(int i=0;i<N;i++){ int x=pool_g[i]%n, y=pool_g[i]/n; if(!feasible(x,y)) continue;
        unsigned char q=qmap[y*n+x];
        if(q==255 || (xr()>>56) < q) add_pt(x,y); }
    for(int i=0;i<N;i++){ int x=pool_g[i]%n, y=pool_g[i]/n; if(feasible(x,y)) add_pt(x,y); }
}

int main(void){
    int wander, modeset; unsigned long long seed;
    if(scanf("%d %d %llu %d",&n,&wander,&seed,&modeset)!=4) return 1;
    rowcap=malloc(n*sizeof(int)); colcap=malloc(n*sizeof(int));
    for(int i=0;i<n;i++) if(scanf("%d",&rowcap[i])!=1) return 1;
    for(int i=0;i<n;i++) if(scanf("%d",&colcap[i])!=1) return 1;
    char *maskline=malloc(n+2);
    rng_state = seed ? seed : 88172645463325252ULL;
    int k; if(scanf("%d",&k)!=1) return 1;
    int *px=malloc((k+16)*sizeof(int)), *py=malloc((k+16)*sizeof(int));
    for(int i=0;i<k;i++){ if(scanf("%d %d",&px[i],&py[i])!=2) return 1; }
    fcount=calloc(n*n,sizeof(int)); inS=calloc(n*n,1); allowed=malloc(n*n);
    rowc=calloc(n,sizeof(int)); colc=calloc(n,sizeof(int));
    Sx=malloc(2*n*sizeof(int)+16); Sy=malloc(2*n*sizeof(int)+16);
    pool_g=malloc(n*n*sizeof(int)); for(int i=0;i<n*n;i++) pool_g[i]=i;
    for(int y=0;y<n;y++){ if(scanf("%s",maskline)!=1) return 1;
        for(int x=0;x<n;x++) allowed[y*n+x]=(maskline[x]=='1'); }
    qmap=malloc(n*n);
    { char *qline=malloc(2*n+2);
      for(int y=0;y<n;y++){ if(scanf("%s",qline)!=1) return 1;
        for(int x=0;x<n;x++){ unsigned int v; sscanf(qline+2*x,"%2x",&v); qmap[y*n+x]=(unsigned char)v; } }
      free(qline); }
    for(int i=k-1;i>0;i--){ int j=rnd(i+1); int t=px[i];px[i]=px[j];px[j]=t; t=py[i];py[i]=py[j];py[j]=t; }
    Slen=0;
    for(int i=0;i<k;i++) if(feasible(px[i],py[i])) add_pt(px[i],py[i]);
    refill();
    int *bestx=malloc(2*n*sizeof(int)+16), *besty=malloc(2*n*sizeof(int)+16);
    int bestn=Slen; memcpy(bestx,Sx,Slen*sizeof(int)); memcpy(besty,Sy,Slen*sizeof(int));
    /* snapshot buffers for reject-restore */
    int *snapx=malloc(2*n*sizeof(int)+16), *snapy=malloc(2*n*sizeof(int)+16);
    int *snapfc=malloc(n*n*sizeof(int));
    int *snaprc=malloc(n*sizeof(int)), *snapcc=malloc(n*sizeof(int));
    int curn=Slen;
    long att[10]={0}, acc[10]={0}, imp[10]={0}, del[10]={0};
    static const int ckpts[]={100,300,1000,3000,10000,20000,40000,80000,160000,320000,640000,1048576};
    int nck=sizeof(ckpts)/sizeof(int), cki=0;
    fprintf(stderr,"CKPT 0 %d %d\n",bestn,curn);
    for(int w=1;w<=wander;w++){
        int before=Slen;
        int mode;
        if(modeset==1) mode=0;
        else if(modeset==2) mode=5;
        else if(modeset==3) mode=1+rnd(4);
        else if(modeset==4) mode=6;
        else if(modeset==5) mode=3;
        else if(modeset==6){ mode=rnd(6); if(mode==5) mode=6; }
        else if(modeset==7) mode=7;
        else if(modeset==8){ mode=rnd(6); if(mode==5) mode=7; }
        else mode=rnd(5);
        /* snapshot */
        int snapn=Slen; memcpy(snapx,Sx,Slen*sizeof(int)); memcpy(snapy,Sy,Slen*sizeof(int));
        memcpy(snapfc,fcount,n*n*sizeof(int)); memcpy(snaprc,rowc,n*sizeof(int)); memcpy(snapcc,colc,n*sizeof(int));
        /* choose deletions (indices into current S), apply via del_pt_at (descending-safe via mark+compact) */
        unsigned char *kill=calloc(Slen+64,1);
        int extrax[16], extray[16], nextra=0;
        if(mode==0){ int r=1+rnd(6);
            for(int i=0;i<r&&Slen>0;i++){ int idx=rnd(Slen); if(!kill[idx]) kill[idx]=1; } }
        else if(mode==1){ int cx=rnd(n), cy=rnd(n), rad=3+rnd(n/4+1);
            for(int i=0;i<Slen;i++){ int dx=Sx[i]-cx, dy=Sy[i]-cy; if(dx*dx+dy*dy<=rad*rad) kill[i]=1; } }
        else if(mode==2){ int kk=3+rnd(7), r0=rnd(kk), horiz=rnd(2);
            for(int i=0;i<Slen;i++){ if(((horiz?Sy[i]:Sx[i])%kk)==r0) kill[i]=1; } }
        else if(mode==3){ int x0=rnd(n), y0=rnd(n), ww=3+rnd(n/3+1), hh=3+rnd(n/3+1);
            for(int i=0;i<Slen;i++){ if(Sx[i]>=x0&&Sx[i]<x0+ww&&Sy[i]>=y0&&Sy[i]<y0+hh) kill[i]=1; } }
        else if(mode==4){ int par=rnd(2);
            for(int i=0;i<Slen;i++){ if(((Sx[i]+Sy[i])&1)!=par && rnd(3)==0) kill[i]=1; } }
        else if(mode==6){
            int rc[1024]; for(int i=0;i<n;i++) rc[i]=0;
            for(int i=0;i<Slen;i++) rc[Sy[i]]++;
            int rows1[1024], nr1=0;
            for(int y=0;y<n;y++) if(rc[y]==1) rows1[nr1++]=y;
            if(nr1==0){ int r=1+rnd(6);
                for(int i=0;i<r&&Slen>0;i++){ int idx=rnd(Slen); kill[idx]=1; } }
            else {
                int nrows=1+rnd(4); if(nrows>nr1) nrows=nr1;
                int targets[8];
                for(int t=0;t<nrows;t++){ int y0=rows1[rnd(nr1)]; targets[t]=y0;
                    for(int i=0;i<Slen;i++) if(Sy[i]==y0) kill[i]=1; }
                for(int t=0;t<nrows;t++){ int y0=targets[t];
                    for(int i=0;i<Slen;i++) for(int j=i+1;j<Slen;j++){
                        int ya=Sy[i], yb=Sy[j]; if(ya==yb) continue;
                        int dy=yb-ya, num=(Sx[j]-Sx[i])*(y0-ya);
                        if(num%dy!=0) continue;
                        int x=Sx[i]+num/dy;
                        if(x>=0&&x<n){ if(rnd(2)) kill[i]=1; if(rnd(2)) kill[j]=1; }
                    } }
            } }
        else if(mode==7){
            int rc[1024]; for(int i=0;i<n;i++) rc[i]=0;
            for(int i=0;i<Slen;i++) rc[Sy[i]]++;
            int rows1[1024], nr1=0;
            for(int y=0;y<n;y++) if(rc[y]==1) rows1[nr1++]=y;
            if(nr1==0){ int r=1+rnd(6);
                for(int i=0;i<r&&Slen>0;i++){ int idx=rnd(Slen); kill[idx]=1; } }
            else {
                int nrows=1+rnd(3); if(nrows>nr1) nrows=nr1;
                int targets[4]; int ndelcount=0;
                for(int t=0;t<nrows;t++){ int y0=rows1[rnd(nr1)]; targets[t]=y0;
                    for(int i=0;i<Slen;i++) if(Sy[i]==y0 && !kill[i]){ kill[i]=1; ndelcount++; } }
                int pool[4096], np=0;
                for(int t=0;t<nrows;t++){ int y0=targets[t];
                    for(int i=0;i<Slen;i++) for(int j=i+1;j<Slen;j++){
                        int ya=Sy[i], yb=Sy[j]; if(ya==yb) continue;
                        int dy=yb-ya, num=(Sx[j]-Sx[i])*(y0-ya);
                        if(num%dy!=0) continue;
                        int x=Sx[i]+num/dy;
                        if(x>=0&&x<n){ if(!kill[i]) pool[np++]=i; if(!kill[j]) pool[np++]=j; }
                    } }
                int cap=10+rnd(16);
                for(int i=np-1;i>0;i--){ int j=rnd(i+1); int tt=pool[i]; pool[i]=pool[j]; pool[j]=tt; }
                for(int i=0;i<np && ndelcount<cap;i++){ if(!kill[pool[i]]){ kill[pool[i]]=1; ndelcount++; } }
            } }
        else { /* jitter */
            int r=1+rnd(6);
            for(int i=0;i<r&&Slen>0;i++){ int idx=rnd(Slen); if(kill[idx]) continue; kill[idx]=1;
                int nx=Sx[idx]+rnd(7)-3, ny=Sy[idx]+rnd(7)-3;
                if(nx<0)nx=0; if(nx>=n)nx=n-1; if(ny<0)ny=0; if(ny>=n)ny=n-1;
                extrax[nextra]=nx; extray[nextra]=ny; nextra++; } }
        int ndel=0; for(int i=0;i<snapn;i++) if(kill[i]) ndel++;
        /* apply deletions descending index order */
        for(int i=snapn-1;i>=0;i--) if(kill[i]) del_pt_at(i);
        free(kill);
        for(int i=0;i<nextra;i++) if(feasible(extrax[i],extray[i])) add_pt(extrax[i],extray[i]);
        att[mode]++; del[mode]+=ndel;
        refill();
        if(Slen>=curn){ acc[mode]++; curn=Slen; }
        else {
            /* restore snapshot */
            Slen=snapn; memcpy(Sx,snapx,snapn*sizeof(int)); memcpy(Sy,snapy,snapn*sizeof(int));
            memcpy(fcount,snapfc,n*n*sizeof(int)); memcpy(rowc,snaprc,n*sizeof(int)); memcpy(colc,snapcc,n*sizeof(int));
            memset(inS,0,n*n); for(int i=0;i<Slen;i++) inS[Sy[i]*n+Sx[i]]=1;
        }
        if(Slen>bestn){ imp[mode]++; bestn=Slen; memcpy(bestx,Sx,Slen*sizeof(int)); memcpy(besty,Sy,Slen*sizeof(int)); }
        if(cki<nck && w==ckpts[cki]){ fprintf(stderr,"CKPT %d %d %d\n",w,bestn,curn); cki++; }
    }
    fprintf(stderr,"CKPT %d %d %d\n",wander,bestn,curn);
    for(int m=0;m<10;m++) if(att[m]) fprintf(stderr,"STAT mode=%d att=%ld acc=%ld imp=%ld del=%ld\n",m,att[m],acc[m],imp[m],del[m]);
    printf("%d\n",bestn);
    for(int i=0;i<bestn;i++) printf("%d %d\n",bestx[i],besty[i]);
    return 0;
}
