/* C18 wander miner (C15 + row-conversion mode 6, deep checkpoints): instrumented delete-and-refill (from C13 repair2.c).
   Input (stdin):
     n wander seed modeset
     k
     x y   (k lines, initial points, may be invalid/duplicated)
   modeset: 0 = mixed shaped (repair2 modes 0..4)
            1 = point deletions only (1-6 random points)
            2 = jitter only (remove r points, reinsert r cells within
                Chebyshev distance 3 of removed points, rebuild+refill)
            3 = coherent chunks only (disk/stripe/rect/parity, modes 1..4)
   Output (stdout): best size then points.
   Stderr: CKPT lines "CKPT w best cur" at w in {100,300,1000,3000,10000,
   20000,40000} and final; STAT lines per mode: attempts, accepts (Slen>=cur),
   strict improvements (Slen>best), total deleted points. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static uint64_t rng_state;
static uint64_t xr(void){ uint64_t x=rng_state; x^=x<<13; x^=x>>7; x^=x<<17; rng_state=x; return x; }
static int rnd(int m){ return (int)(xr() % (uint64_t)m); }

static int n;
static unsigned char *forbid, *inS;
static int *rowc, *colc;
static int *Sx, *Sy, Slen;
static int *dircnt; static int DW; static int priced_refill=0;

static int igcd(int a,int b){ if(a<0)a=-a; if(b<0)b=-b; while(b){int t=a%b;a=b;b=t;} return a; }

static void mark_line(int px,int py,int qx,int qy){
    int dx=qx-px, dy=qy-py; int g=igcd(dx,dy); if(!g) return; dx/=g; dy/=g;
    int x=px,y=py;
    while(x>=0&&x<n&&y>=0&&y<n){ forbid[y*n+x]=1; x+=dx; y+=dy; }
    x=px-dx; y=py-dy;
    while(x>=0&&x<n&&y>=0&&y<n){ forbid[y*n+x]=1; x-=dx; y-=dy; }
}
static int feasible(int x,int y){
    return !inS[y*n+x] && !forbid[y*n+x] && rowc[y]<2 && colc[x]<2;
}
static void add_pt(int x,int y){
    for(int i=0;i<Slen;i++){
        mark_line(x,y,Sx[i],Sy[i]);
        if(priced_refill){
            int dx=x-Sx[i], dy=y-Sy[i]; int g=igcd(dx,dy);
            int ux=dx/g, uy=dy/g;
            if(ux<0 || (ux==0 && uy<0)){ ux=-ux; uy=-uy; }
            dircnt[(ux+n)*DW+(uy+n)]++;
        }
    }
    Sx[Slen]=x; Sy[Slen]=y; Slen++;
    inS[y*n+x]=1; rowc[y]++; colc[x]++; forbid[y*n+x]=1;
}
static long price_dir2(int x,int y){
    long pr=0;
    for(int i=0;i<Slen;i++){
        int dx=x-Sx[i], dy=y-Sy[i]; int g=igcd(dx,dy); if(!g) continue;
        int ux=dx/g, uy=dy/g;
        if(ux<0 || (ux==0 && uy<0)){ ux=-ux; uy=-uy; }
        long c=dircnt[(ux+n)*DW+(uy+n)];
        pr += c*c;
    }
    return pr;
}
static void reset_state(void){
    memset(forbid,0,n*n); memset(inS,0,n*n);
    memset(rowc,0,n*sizeof(int)); memset(colc,0,n*sizeof(int));
    if(priced_refill) memset(dircnt,0,DW*DW*sizeof(int));
    Slen=0;
}
static void rebuild(int *px,int *py,int k){
    reset_state();
    for(int i=0;i<k;i++) if(feasible(px[i],py[i])) add_pt(px[i],py[i]);
}
static void refill(void){
    int N=n*n;
    if(priced_refill){
        int *feas=malloc(N*sizeof(int));
        while(1){
            int nf=0;
            for(int y=0;y<n;y++) for(int x=0;x<n;x++) if(feasible(x,y)) feas[nf++]=y*n+x;
            if(nf==0) break;
            int K=32; if(K>nf)K=nf;
            int pick=feas[rnd(nf)]; long bestpr=-1;
            for(int t=0;t<K;t++){
                int c=feas[rnd(nf)];
                long pr=price_dir2(c%n,c/n);
                if(bestpr<0||pr<bestpr){ bestpr=pr; pick=c; }
            }
            add_pt(pick%n,pick/n);
        }
        free(feas);
        return;
    }
    int *pool=malloc(N*sizeof(int));
    for(int i=0;i<N;i++) pool[i]=i;
    for(int i=N-1;i>0;i--){ int j=rnd(i+1); int t=pool[i]; pool[i]=pool[j]; pool[j]=t; }
    for(int i=0;i<N;i++){ int x=pool[i]%n, y=pool[i]/n; if(feasible(x,y)) add_pt(x,y); }
    free(pool);
}

int main(void){
    int wander, modeset; unsigned long long seed;
    if(scanf("%d %d %llu %d",&n,&wander,&seed,&modeset)!=4) return 1;
    if(modeset==10){ priced_refill=1; modeset=0; }
    DW=2*n+1; dircnt=calloc(DW*DW,sizeof(int));
    rng_state = seed ? seed : 88172645463325252ULL;
    int k; if(scanf("%d",&k)!=1) return 1;
    int *px=malloc((k+16)*sizeof(int)), *py=malloc((k+16)*sizeof(int));
    for(int i=0;i<k;i++){ if(scanf("%d %d",&px[i],&py[i])!=2) return 1; }
    forbid=malloc(n*n); inS=malloc(n*n);
    rowc=malloc(n*sizeof(int)); colc=malloc(n*sizeof(int));
    Sx=malloc(2*n*sizeof(int)+16); Sy=malloc(2*n*sizeof(int)+16);
    for(int i=k-1;i>0;i--){ int j=rnd(i+1); int t=px[i];px[i]=px[j];px[j]=t; t=py[i];py[i]=py[j];py[j]=t; }
    rebuild(px,py,k); refill();
    int *bestx=malloc(2*n*sizeof(int)+16), *besty=malloc(2*n*sizeof(int)+16);
    int bestn=Slen; memcpy(bestx,Sx,Slen*sizeof(int)); memcpy(besty,Sy,Slen*sizeof(int));
    int *curx=malloc(2*n*sizeof(int)+16), *cury=malloc(2*n*sizeof(int)+16);
    int curn=Slen; memcpy(curx,Sx,Slen*sizeof(int)); memcpy(cury,Sy,Slen*sizeof(int));
    int *tx=malloc(2*n*sizeof(int)+64), *ty=malloc(2*n*sizeof(int)+64);
    long att[10]={0}, acc[10]={0}, imp[10]={0}, del[10]={0};
    static const int ckpts[]={100,300,1000,3000,10000,20000,40000,80000,160000,320000,640000,1048576};
    int nck=sizeof(ckpts)/sizeof(int), cki=0;
    fprintf(stderr,"CKPT 0 %d %d\n",bestn,curn);
    for(int w=1;w<=wander;w++){
        int tn=curn; memcpy(tx,curx,tn*sizeof(int)); memcpy(ty,cury,tn*sizeof(int));
        int before=tn;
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
        if(mode==0){ int r=1+rnd(6);
            for(int i=0;i<r&&tn>0;i++){ int idx=rnd(tn); tn--; tx[idx]=tx[tn]; ty[idx]=ty[tn]; } }
        else if(mode==1){ int cx=rnd(n), cy=rnd(n), rad=3+rnd(n/4+1); int m=0;
            for(int i=0;i<tn;i++){ int dx=tx[i]-cx, dy=ty[i]-cy; if(dx*dx+dy*dy>rad*rad){ tx[m]=tx[i]; ty[m]=ty[i]; m++; } } tn=m; }
        else if(mode==2){ int kk=3+rnd(7), r0=rnd(kk), horiz=rnd(2); int m=0;
            for(int i=0;i<tn;i++){ if(((horiz?ty[i]:tx[i])%kk)!=r0){ tx[m]=tx[i]; ty[m]=ty[i]; m++; } } tn=m; }
        else if(mode==3){ int x0=rnd(n), y0=rnd(n), ww=3+rnd(n/3+1), hh=3+rnd(n/3+1); int m=0;
            for(int i=0;i<tn;i++){ if(!(tx[i]>=x0&&tx[i]<x0+ww&&ty[i]>=y0&&ty[i]<y0+hh)){ tx[m]=tx[i]; ty[m]=ty[i]; m++; } } tn=m; }
        else if(mode==4){ int par=rnd(2); int m=0;
            for(int i=0;i<tn;i++){ if(((tx[i]+ty[i])&1)==par || rnd(3)>0){ tx[m]=tx[i]; ty[m]=ty[i]; m++; } } tn=m; }
        else if(mode==6){ /* row-conversion: delete points of a few 1-point rows
            plus line-neighbors = endpoints of pairs whose line forbids a cell
            in a target row (the pairs blocking that row's conversion) */
            int rc[1024]; for(int i=0;i<n;i++) rc[i]=0;
            for(int i=0;i<tn;i++) rc[ty[i]]++;
            int rows1[1024], nr1=0;
            for(int y=0;y<n;y++) if(rc[y]==1) rows1[nr1++]=y;
            if(nr1==0){ int r=1+rnd(6);
                for(int i=0;i<r&&tn>0;i++){ int idx=rnd(tn); tn--; tx[idx]=tx[tn]; ty[idx]=ty[tn]; } }
            else {
                int ndel[4096]; for(int i=0;i<tn;i++) ndel[i]=0;
                int nrows=1+rnd(4); if(nrows>nr1) nrows=nr1;
                int targets[8];
                for(int t=0;t<nrows;t++){ int y0=rows1[rnd(nr1)]; targets[t]=y0;
                    for(int i=0;i<tn;i++) if(ty[i]==y0) ndel[i]=1; }
                /* line-neighbors: pairs (a,b) whose line hits a target row at
                   an integer grid x in range; delete endpoints with prob 1/2 */
                for(int t=0;t<nrows;t++){ int y0=targets[t];
                    for(int i=0;i<tn;i++) for(int j=i+1;j<tn;j++){
                        int ya=ty[i], yb=ty[j]; if(ya==yb) continue;
                        int dy=yb-ya, num=(tx[j]-tx[i])*(y0-ya);
                        if(num%dy!=0) continue;
                        int x=tx[i]+num/dy;
                        if(x>=0&&x<n){ if(rnd(2)) ndel[i]=1; if(rnd(2)) ndel[j]=1; }
                    } }
                int m=0; for(int i=0;i<tn;i++) if(!ndel[i]){ tx[m]=tx[i]; ty[m]=ty[i]; m++; } tn=m;
            } }
        else if(mode==7){ /* row-conversion, small: delete points of 1-3
            one-point rows plus a capped sample of line-neighbors (endpoints
            of pairs whose line forbids a cell in a target row); total
            deletion capped at 10-25 points */
            int rc[1024]; for(int i=0;i<n;i++) rc[i]=0;
            for(int i=0;i<tn;i++) rc[ty[i]]++;
            int rows1[1024], nr1=0;
            for(int y=0;y<n;y++) if(rc[y]==1) rows1[nr1++]=y;
            if(nr1==0){ int r=1+rnd(6);
                for(int i=0;i<r&&tn>0;i++){ int idx=rnd(tn); tn--; tx[idx]=tx[tn]; ty[idx]=ty[tn]; } }
            else {
                int ndel[4096]; for(int i=0;i<tn;i++) ndel[i]=0;
                int nrows=1+rnd(3); if(nrows>nr1) nrows=nr1;
                int targets[4]; int ndelcount=0;
                for(int t=0;t<nrows;t++){ int y0=rows1[rnd(nr1)]; targets[t]=y0;
                    for(int i=0;i<tn;i++) if(ty[i]==y0 && !ndel[i]){ ndel[i]=1; ndelcount++; } }
                int pool[4096], np=0; int inpool[4096]; for(int i=0;i<tn;i++) inpool[i]=0;
                for(int t=0;t<nrows;t++){ int y0=targets[t];
                    for(int i=0;i<tn;i++) for(int j=i+1;j<tn;j++){
                        int ya=ty[i], yb=ty[j]; if(ya==yb) continue;
                        int dy=yb-ya, num=(tx[j]-tx[i])*(y0-ya);
                        if(num%dy!=0) continue;
                        int x=tx[i]+num/dy;
                        if(x>=0&&x<n){ if(!ndel[i]&&!inpool[i]){ inpool[i]=1; pool[np++]=i; } if(!ndel[j]&&!inpool[j]){ inpool[j]=1; pool[np++]=j; } }
                    } }
                int cap=10+rnd(16);
                for(int i=np-1;i>0;i--){ int j=rnd(i+1); int tt=pool[i]; pool[i]=pool[j]; pool[j]=tt; }
                for(int i=0;i<np && ndelcount<cap;i++){ if(!ndel[pool[i]]){ ndel[pool[i]]=1; ndelcount++; } }
                int m=0; for(int i=0;i<tn;i++) if(!ndel[i]){ tx[m]=tx[i]; ty[m]=ty[i]; m++; } tn=m;
            } }
        else { /* jitter: remove r, reinsert near removed cells */
            int r=1+rnd(6); int rx[8], ry[8], rn=0;
            for(int i=0;i<r&&tn>0;i++){ int idx=rnd(tn); rx[rn]=tx[idx]; ry[rn]=ty[idx]; rn++; tn--; tx[idx]=tx[tn]; ty[idx]=ty[tn]; }
            for(int i=0;i<rn;i++){ int nx=rx[i]+rnd(7)-3, ny=ry[i]+rnd(7)-3;
                if(nx<0)nx=0; if(nx>=n)nx=n-1; if(ny<0)ny=0; if(ny>=n)ny=n-1;
                tx[tn]=nx; ty[tn]=ny; tn++; }
        }
        att[mode]++; del[mode]+=before-tn;
        rebuild(tx,ty,tn); refill();
        if(Slen>=curn){ acc[mode]++; curn=Slen; memcpy(curx,Sx,Slen*sizeof(int)); memcpy(cury,Sy,Slen*sizeof(int)); }
        if(Slen>bestn){ imp[mode]++; bestn=Slen; memcpy(bestx,Sx,Slen*sizeof(int)); memcpy(besty,Sy,Slen*sizeof(int)); }
        if(cki<nck && w==ckpts[cki]){ fprintf(stderr,"CKPT %d %d %d\n",w,bestn,curn); cki++; }
    }
    fprintf(stderr,"CKPT %d %d %d\n",wander,bestn,curn);
    for(int m=0;m<10;m++) if(att[m]) fprintf(stderr,"STAT mode=%d att=%ld acc=%ld imp=%ld del=%ld\n",m,att[m],acc[m],imp[m],del[m]);
    printf("%d\n",bestn);
    for(int i=0;i<bestn;i++) printf("%d %d\n",bestx[i],besty[i]);
    return 0;
}
