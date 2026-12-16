/* C8 Track 1: Geometry-aware MCTS miner for no-three-in-line.
 * Architecture after Zhang-Zhuang-Wang-Kaplan (arXiv:2606.26399):
 *  - Incremental feasible action space via ray casting: blockcnt[cell] =
 *    number of point pairs whose line covers the cell; cell feasible iff
 *    unoccupied and blockcnt==0. Add/remove maintain feas list exactly.
 *  - UCT selection, reward R = exp(2*(mT-n)/n), exploration decay
 *    C(t) = Cbase * (1 - 0.85*sqrt(r)), r = iter/iters_this_decision.
 *  - Canonical pruning: candidate actions restricted to orbit reps under
 *    Stab(s) <= D4 at node creation (expansion only).
 *  - Symmetric batch transitions: C4-orbit actions, all-or-nothing.
 *  - Subtree reuse across decisions; anytime optimal tracking.
 * Additions for hour-scale budgets (deviations recorded in step path):
 *  - Progressive widening with damage-ranked candidates (damage proxy =
 *    sum over placed points of 1/max(|sx|,|sy|) of primitive direction).
 *  - Rollout policy: sample K feasible cells, pick min-damage with prob
 *    1-eps (Zhang rollouts are uniform; bias is our hour-scale adaptation).
 *  - Swap/ILS polish of the best sets found (relocate/add/delete/swap
 *    annealing with triple penalty, after C7 track_b).
 * Usage: ./mcts n seed budget_sec out_prefix [iters_per_decision]
 * Output: <out_prefix>_n<n>_s<seed>.json with exact-verified best set.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>
#include <stdint.h>

static int n, N;
static uint8_t *occ;
static int16_t *blockcnt;
static int *feas, *fpos, nfeas;
static int *px, *py, *pidx; /* point coords; pidx[cell]=point index or -1 */
static int m, mcap;
static int *bestx, *besty, bestm;
static unsigned long long rngstate;
static struct timespec T0;

static unsigned long long xr(void){ rngstate^=rngstate<<13; rngstate^=rngstate>>7; rngstate^=rngstate<<17; return rngstate; }
static int rnd(int k){ return (int)(xr() % (unsigned)k); }
static double rndd(void){ return (xr()>>11) * (1.0/9007199254740992.0); }
static int igcd(int a,int b){ if(a<0)a=-a; if(b<0)b=-b; while(b){int t=a%b;a=b;b=t;} return a; }
static double elapsed(void){ struct timespec ts; clock_gettime(CLOCK_MONOTONIC,&ts); return (ts.tv_sec-T0.tv_sec)+(ts.tv_nsec-T0.tv_nsec)*1e-9; }

static void feas_remove(int cell){
    int i=fpos[cell]; if(i<0) return;
    int last=feas[--nfeas]; feas[i]=last; fpos[last]=i; fpos[cell]=-1;
}
static void feas_add(int cell){
    if(fpos[cell]>=0) return;
    feas[nfeas]=cell; fpos[cell]=nfeas++;
}

/* walk line through (x,y) and (xi,yi); for each cell != (x,y),(xi,yi):
   blockcnt += delta; maintain feas on 0<->1 transitions */
static int16_t *sxtab,*sytab; static int Wd3;
static void line_update(int x,int y,int xi,int yi,int delta){
    int dx=x-xi, dy=y-yi; int ti=(dx+n)*Wd3+(dy+n); int sx=sxtab[ti], sy=sytab[ti];
    int cx=x+sx, cy=y+sy;
    while(cx>=0&&cx<n&&cy>=0&&cy<n){
        int c=cy*n+cx;
        if(!(cx==xi&&cy==yi)){
            int16_t before=blockcnt[c]; blockcnt[c]+=delta;
            if(delta>0 && before==0 && !occ[c]) feas_remove(c);
            if(delta<0 && blockcnt[c]==0 && !occ[c]) feas_add(c);
        }
        cx+=sx; cy+=sy;
    }
    cx=x-sx; cy=y-sy;
    while(cx>=0&&cx<n&&cy>=0&&cy<n){
        int c=cy*n+cx;
        if(!(cx==xi&&cy==yi)){
            int16_t before=blockcnt[c]; blockcnt[c]+=delta;
            if(delta>0 && before==0 && !occ[c]) feas_remove(c);
            if(delta<0 && blockcnt[c]==0 && !occ[c]) feas_add(c);
        }
        cx-=sx; cy-=sy;
    }
}

static void add_point(int cell){
    int x=cell%n, y=cell/n;
    occ[cell]=1; feas_remove(cell);
    for(int i=0;i<m;i++) line_update(x,y,px[i],py[i],+1);
    if(m==mcap){ mcap*=2; px=realloc(px,mcap*sizeof(int)); py=realloc(py,mcap*sizeof(int)); }
    px[m]=x; py[m]=y; pidx[cell]=m; m++;
}
static void remove_point(int cell){
    int x=cell%n, y=cell/n;
    int idx=pidx[cell];
    /* decrement lines vs all other points */
    for(int i=0;i<m;i++){ if(i==idx) continue; line_update(x,y,px[i],py[i],-1); }
    occ[cell]=0; pidx[cell]=-1;
    m--; int lc=py[m]*n+px[m];
    px[idx]=px[m]; py[idx]=py[m]; pidx[lc]=idx;
    if(blockcnt[cell]==0) feas_add(cell);
}
static int cell_feasible(int cell){ return !occ[cell] && blockcnt[cell]==0; }

/* damage proxy: sum_i 1/max(|sx|,|sy|) over primitive dirs to placed pts.
   invh table indexed by (dx+n)*Wd2+(dy+n), built in main. */
static float *invh; static int Wd2;
static double damage_proxy(int cell){
    int x=cell%n, y=cell/n; double s=0;
    for(int i=0;i<m;i++){
        int dx=px[i]-x, dy=py[i]-y;
        s += invh[(dx+n)*Wd2+(dy+n)];
    }
    return s;
}

/* C4 orbit of cell (rotations about center). Returns count (1,2,4). */
static int c4_orbit(int cell, int out[4]){
    int x=cell%n, y=cell/n;
    int xs[4]={x, y, n-1-x, n-1-y}, ys[4]={y, n-1-x, n-1-y, x};
    int k=0;
    for(int i=0;i<4;i++){ int c=ys[i]*n+xs[i]; int dup=0; for(int j=0;j<k;j++) if(out[j]==c) dup=1; if(!dup) out[k++]=c; }
    return k;
}
/* try batch: add whole orbit if sequentially feasible; else rollback, add single */
static void batch_or_single(int cell, int *added, int *nadded){
    int orb[4]; int k=c4_orbit(cell,orb);
    *nadded=0;
    if(k>1){
        int ok=1;
        for(int i=0;i<k;i++){
            if(!cell_feasible(orb[i])){ ok=0; break; }
            add_point(orb[i]); added[(*nadded)++]=orb[i];
        }
        if(ok) return;
        while(*nadded>0) remove_point(added[--(*nadded)]);
    }
    add_point(cell); added[0]=cell; *nadded=1;
}

/* D4 transforms of cell: 0 id,1 rot90,2 rot180,3 rot270,4 reflx,5 refly,6 diag,7 antidiag */
static int d4_apply(int g,int cell){
    int x=cell%n, y=cell/n, a,b;
    switch(g){
        case 0: a=x; b=y; break;
        case 1: a=y; b=n-1-x; break;
        case 2: a=n-1-x; b=n-1-y; break;
        case 3: a=n-1-y; b=x; break;
        case 4: a=n-1-x; b=y; break;
        case 5: a=x; b=n-1-y; break;
        case 6: a=y; b=x; break;
        default: a=n-1-y; b=n-1-x; break;
    }
    return b*n+a;
}
static int stabilizer_mask(void){
    int mask=1; /* identity always */
    for(int g=1;g<8;g++){
        int ok=1;
        for(int i=0;i<m;i++){ int c=d4_apply(g,py[i]*n+px[i]); if(!occ[c]){ ok=0; break; } }
        if(ok) mask|=1<<g;
    }
    return mask;
}
static int orbit_rep(int mask,int cell){
    int rep=cell;
    for(int g=1;g<8;g++) if(mask&(1<<g)){ int c=d4_apply(g,cell); if(c<rep) rep=c; }
    return rep;
}


/* ---------------- Row-decision MCTS ----------------
 * Decision = point set for next row (in row order): a feasible pair,
 * single, or empty. UCT with progressive widening over damage-ranked
 * pair candidates. Rollout completes remaining rows greedily by sampled
 * min-damage pairs. Subtree reuse; anytime tracking; final refill to
 * maximality; ILS polish afterwards (shared code below). */
typedef struct Node {
    int parent, first_child, next_sibling;
    int c1, c2;      /* action: add cells c1 (and c2 if >=0); c1=-1 empty row */
    int visits; double value;
    int *cand1,*cand2; int ncand, cand_next;
    int nchildren; int depth; /* rows decided */
} Node;
static Node *pool; static int pool_n, pool_cap;
static int new_node(int parent,int c1,int c2,int depth){
    if(pool_n==pool_cap){ pool_cap=pool_cap?pool_cap*2:65536; pool=realloc(pool,pool_cap*sizeof(Node)); }
    Node *nd=&pool[pool_n];
    nd->parent=parent; nd->first_child=-1; nd->next_sibling=-1;
    nd->c1=c1; nd->c2=c2; nd->visits=0; nd->value=0;
    nd->cand1=NULL; nd->cand2=NULL; nd->ncand=0; nd->cand_next=0;
    nd->nchildren=0; nd->depth=depth;
    return pool_n++;
}
static int *roworder; /* permutation of rows */
static int exact_damage(int cell){
    int x=cell%n, y=cell/n; int tot=0;
    for(int i=0;i<m;i++){
        int dx=x-px[i], dy=y-py[i]; int ti=(dx+n)*Wd3+(dy+n); int sx=sxtab[ti], sy=sytab[ti];
        int cx=x+sx, cy=y+sy;
        while(cx>=0&&cx<n&&cy>=0&&cy<n){ int c=cy*n+cx; if(!(cx==px[i]&&cy==py[i]) && !occ[c] && blockcnt[c]==0) tot++; cx+=sx; cy+=sy; }
        cx=x-sx; cy=y-sy;
        while(cx>=0&&cx<n&&cy>=0&&cy<n){ int c=cy*n+cx; if(!(cx==px[i]&&cy==py[i]) && !occ[c] && blockcnt[c]==0) tot++; cx-=sx; cy-=sy; }
    }
    return tot;
}
static void snapshot_best(void){
    if(m>bestm){ bestm=m; memcpy(bestx,px,m*sizeof(int)); memcpy(besty,py,m*sizeof(int)); }
}
/* feasible cells in row y into buf; returns count */
static int row_feasible(int y,int *buf){
    int cnt=0;
    for(int x=0;x<n;x++){ int c=y*n+x; if(cell_feasible(c)) buf[cnt++]=c; }
    return cnt;
}
/* pair score: proxy sum + exact refinement for top pairs handled by caller */
static double pair_score(int c1,int c2){ return damage_proxy(c1)+damage_proxy(c2); }

static int cand_singles=16, cand_pairs_keep=48;
static void gen_candidates(Node *nd){
    int y=roworder[nd->depth];
    int *F=malloc(n*sizeof(int)); int nf=row_feasible(y,F);
    nd->cand1=malloc((cand_pairs_keep+cand_singles+2)*sizeof(int));
    nd->cand2=malloc((cand_pairs_keep+cand_singles+2)*sizeof(int));
    int w=0;
    if(nf==0){ nd->cand1[w]=-1; nd->cand2[w]=-1; w++; nd->ncand=w; nd->cand_next=0; free(F); return; }
    /* rank singles by damage (sample if many) */
    int S=nf<cand_singles*3?nf:cand_singles*3;
    int *sc_cells=malloc(S*sizeof(int)); double *sc=malloc(S*sizeof(double));
    static int *cstamp=NULL; static int cstamp_cur=0;
    if(!cstamp) cstamp=calloc(N,sizeof(int));
    cstamp_cur++; int cnt=0;
    for(int t=0;t<S*4&&cnt<S;t++){ int c=F[rnd(nf)]; if(cstamp[c]==cstamp_cur) continue; cstamp[c]=cstamp_cur; sc_cells[cnt]=c; sc[cnt]=damage_proxy(c); cnt++; }
    int keep=cnt<cand_singles?cnt:cand_singles;
    for(int i=0;i<keep;i++){ int bi=i; for(int j=i+1;j<cnt;j++) if(sc[j]<sc[bi]) bi=j; int tc=sc_cells[i]; sc_cells[i]=sc_cells[bi]; sc_cells[bi]=tc; double ts=sc[i]; sc[i]=sc[bi]; sc[bi]=ts; }
    /* pairs among top singles, scored; keep best cand_pairs_keep */
    typedef struct {int a,b; double s;} Pr;
    Pr *prs=malloc((keep*keep+1)*sizeof(Pr)); int np=0;
    for(int i=0;i<keep;i++) for(int j=i+1;j<keep;j++){ prs[np].a=sc_cells[i]; prs[np].b=sc_cells[j]; prs[np].s=sc[i]+sc[j]; np++; }
    int pk=np<cand_pairs_keep?np:cand_pairs_keep;
    for(int i=0;i<pk;i++){ int bi=i; for(int j=i+1;j<np;j++) if(prs[j].s<prs[bi].s) bi=j; Pr t=prs[i]; prs[i]=prs[bi]; prs[bi]=t; nd->cand1[w]=prs[i].a; nd->cand2[w]=prs[i].b; w++; }
    /* singles (best few) + empty as fallback actions */
    for(int i=0;i<keep&&i<6;i++){ nd->cand1[w]=sc_cells[i]; nd->cand2[w]=-1; w++; }
    nd->cand1[w]=-1; nd->cand2[w]=-1; w++;
    nd->ncand=w; nd->cand_next=0;
    free(F); free(sc_cells); free(sc); free(prs);
}

static uint8_t *snap_occ; static int16_t *snap_bc; static int *snap_feas,*snap_fpos,*snap_pidx,*snap_px,*snap_py;
static int snap_m, snap_nfeas;
static void snapshot_state(void){
    memcpy(snap_occ,occ,N); memcpy(snap_bc,blockcnt,N*sizeof(int16_t));
    memcpy(snap_feas,feas,N*sizeof(int)); memcpy(snap_fpos,fpos,N*sizeof(int)); memcpy(snap_pidx,pidx,N*sizeof(int));
    memcpy(snap_px,px,m*sizeof(int)); memcpy(snap_py,py,m*sizeof(int));
    snap_m=m; snap_nfeas=nfeas;
}
static void restore_state(void){
    memcpy(occ,snap_occ,N); memcpy(blockcnt,snap_bc,N*sizeof(int16_t));
    memcpy(feas,snap_feas,N*sizeof(int)); memcpy(fpos,snap_fpos,N*sizeof(int)); memcpy(pidx,snap_pidx,N*sizeof(int));
    memcpy(px,snap_px,snap_m*sizeof(int)); memcpy(py,snap_py,snap_m*sizeof(int));
    m=snap_m; nfeas=snap_nfeas;
}
static void apply_row_action(int c1,int c2){
    if(c1>=0 && cell_feasible(c1)) add_point(c1);
    if(c2>=0 && cell_feasible(c2)) add_point(c2);
}
static long rollouts_done=0;
static double roll_eps=0.12; static double dmg_alpha=1.5;
/* rollout: complete rows depth..n-1 greedily; then refill any feasible cell */
static int rollout_rows(int depth){
    rollouts_done++;
    int *F=malloc(n*sizeof(int));
    int *sc_cells=malloc(64*sizeof(int)); double *sc=malloc(64*sizeof(double));
    for(int d=depth;d<n;d++){
        int y=roworder[d];
        int nf=row_feasible(y,F);
        if(nf==0) continue;
        if(nf==1){ if(rndd()<0.92) add_point(F[0]); continue; }
        /* sample singles, rank, choose pair */
        int S=nf<24?nf:24; int cnt=0;
        for(int t=0;t<S*3&&cnt<S;t++){ int c=F[rnd(nf)]; int dup=0; for(int i=0;i<cnt;i++) if(sc_cells[i]==c){dup=1;break;} if(dup) continue; sc_cells[cnt]=c; sc[cnt]=damage_proxy(c); cnt++; }
        int keep=cnt<8?cnt:8;
        for(int i=0;i<keep;i++){ int bi=i; for(int j=i+1;j<cnt;j++) if(sc[j]<sc[bi]) bi=j; int tc=sc_cells[i]; sc_cells[i]=sc_cells[bi]; sc_cells[bi]=tc; double ts=sc[i]; sc[i]=sc[bi]; sc[bi]=ts; }
        if(rndd()<roll_eps){
            int a=sc_cells[rnd(keep)], b=sc_cells[rnd(keep)];
            if(a!=b && cell_feasible(a)){ add_point(a); if(cell_feasible(b)) add_point(b); }
        } else {
            /* proxy-rank pairs, exact-eval top 3 */
            int pa[28],pb[28]; double ps[28]; int np=0;
            for(int i=0;i<keep;i++) for(int j=i+1;j<keep;j++){ pa[np]=sc_cells[i]; pb[np]=sc_cells[j]; ps[np]=sc[i]+sc[j]; np++; }
            int ba=-1,bb=-1; double bs=1e300;
            int evals=np<3?np:3;
            for(int t=0;t<evals;t++){
                int bi=-1; double bsv=1e300;
                for(int k=0;k<np;k++) if(ps[k]<bsv){ bsv=ps[k]; bi=k; }
                if(bi<0) break; ps[bi]=1e300;
                int a=pa[bi], b=pb[bi];
                int ed=exact_damage(a);
                add_point(a); ed+=exact_damage(b); remove_point(a);
                if(ed<bs){ bs=ed; ba=a; bb=b; }
            }
            if(ba>=0){ add_point(ba); if(cell_feasible(bb)) add_point(bb); }
        }
    }
    free(F); free(sc_cells); free(sc);
    /* refill: min-damage feasible adds until maximal */
    while(nfeas>0){
        int bc=-1; double bs=1e300;
        int K=nfeas<16?nfeas:16;
        for(int k=0;k<K;k++){ int c=feas[rnd(nfeas)]; double s=damage_proxy(c); if(s<bs){ bs=s; bc=c; } }
        add_point(bc);
    }
    snapshot_best();
    return m;
}
static double reward_of(int mT){ return exp(2.0*((double)mT-n)/n); }

static void mcts_iteration(int root, double C){
    snapshot_state();
    int node=root;
    int path_nodes[8192]; int pn=0;
    path_nodes[pn++]=node;
    while(1){
        Node *nd=&pool[node];
        if(nd->depth>=n) break;
        if(!nd->cand1) gen_candidates(nd);
        int widen=(int)(6+3.0*sqrt((double)nd->visits));
        if(nd->cand_next<nd->ncand && nd->nchildren<widen){
            int ci=nd->cand_next++;
            int c1=nd->cand1[ci], c2=nd->cand2[ci];
            apply_row_action(c1,c2);
            int ch=new_node(node,c1,c2,nd->depth+1);
            nd=&pool[node];
            pool[ch].next_sibling=nd->first_child; nd->first_child=ch; nd->nchildren++;
            node=ch; path_nodes[pn++]=node;
            break;
        }
        if(nd->first_child<0) break;
        double logN=log((double)(nd->visits>0?nd->visits:1));
        int bestc=-1; double bestu=-1e300;
        for(int c=nd->first_child;c>=0;c=pool[c].next_sibling){
            Node *ch=&pool[c];
            double u = ch->visits==0 ? 1e100 : ch->value/ch->visits + C*sqrt(logN/ch->visits);
            if(u>bestu){ bestu=u; bestc=c; }
        }
        apply_row_action(pool[bestc].c1,pool[bestc].c2);
        node=bestc; path_nodes[pn++]=node;
        if(pn>8000) break;
    }
    int mT=rollout_rows(pool[node].depth);
    double R=reward_of(mT);
    for(int i=0;i<pn;i++){ pool[path_nodes[i]].visits++; pool[path_nodes[i]].value+=R; }
    restore_state();
}

static int *path_stack; static int path_cap;
static int roll_K=32; static double roll_batchp=1.0;
static int cand_sample=96, cand_keep=48;
/* ---- MCTS-rebuild LNS polish ----
 * Destroy a rectangle (or row band), rebuild the region with a mini-MCTS
 * (cell placement restricted to region cells, outside points fixed),
 * refill globally, keep if improved. Targets the ILS plateau. */
static uint8_t *rmask;
static int *rfeas; static int nrfeas;
static void build_rfeas(void){
    nrfeas=0;
    for(int i=0;i<nfeas;i++){ int c=feas[i]; if(rmask[c]) rfeas[nrfeas++]=c; }
}
static int region_rollout(int *stack,int *sp){
    rollouts_done++;
    build_rfeas();
    while(1){
        int cell=-1; double bs=1e300;
        int tries=0;
        for(int k=0;k<roll_K && nrfeas>0;k++){
            int c=rfeas[rnd(nrfeas)];
            if(!cell_feasible(c)){ tries++; continue; }
            double s=damage_proxy(c);
            if(s<bs){ bs=s; cell=c; }
        }
        if(cell<0){
            /* check if any region cell feasible */
            int any=0;
            for(int i=0;i<nrfeas;i++) if(cell_feasible(rfeas[i])){ any=1; cell=rfeas[i]; break; }
            if(!any) break;
        }
        if(rndd()<roll_batchp){
            int orb[4]; int kk=c4_orbit(cell,orb); int added[4],na=0,ok=1;
            if(kk>1){
                for(int i=0;i<kk;i++){ if(!rmask[orb[i]]||!cell_feasible(orb[i])){ ok=0; break; } add_point(orb[i]); added[na++]=orb[i]; }
                if(!ok){ while(na>0) remove_point(added[--na]); add_point(cell); stack[(*sp)++]=cell; }
                else for(int i=0;i<na;i++) stack[(*sp)++]=added[i];
            } else { add_point(cell); stack[(*sp)++]=cell; }
        } else { add_point(cell); stack[(*sp)++]=cell; }
    }
    snapshot_best();
    return m;
}
static void region_gen_candidates(Node *nd){
    build_rfeas();
    int S=cand_sample; if(S>nrfeas) S=nrfeas;
    int *cells=malloc((S+8)*sizeof(int)); double *sc=malloc((S+8)*sizeof(double));
    static int *cstamp=NULL; static int cstamp_cur=0;
    if(!cstamp) cstamp=calloc(N,sizeof(int));
    cstamp_cur++; int cnt=0;
    for(int t=0;t<S*4&&cnt<S;t++){
        int c=rfeas[rnd(nrfeas)];
        if(cstamp[c]==cstamp_cur) continue;
        cstamp[c]=cstamp_cur;
        cells[cnt]=c; sc[cnt]=damage_proxy(c); cnt++;
    }
    int keep0=cnt<cand_keep?cnt:cand_keep;
    for(int i=0;i<keep0;i++){ int bi=i; for(int j=i+1;j<cnt;j++) if(sc[j]<sc[bi]) bi=j; int tc=cells[i]; cells[i]=cells[bi]; cells[bi]=tc; double ts=sc[i]; sc[i]=sc[bi]; sc[bi]=ts; }
    nd->cand1=malloc((2*keep0+4)*sizeof(int)); nd->cand2=malloc((2*keep0+4)*sizeof(int));
    int w=0;
    for(int i=0;i<keep0;i++){
        nd->cand1[w]=cells[i]; nd->cand2[w]=0; w++;
        if(i<24){ int orb[4]; int k=c4_orbit(cells[i],orb); if(k>1){ nd->cand1[w]=cells[i]; nd->cand2[w]=1; w++; } }
    }
    nd->ncand=w; nd->cand_next=0;
    free(cells); free(sc);
}
static void region_iteration(int root,double C){
    snapshot_state();
    int sp=0; int node=root;
    int path_nodes[4096]; int pn=0; path_nodes[pn++]=node;
    while(1){
        Node *nd=&pool[node];
        
        build_rfeas();
        if(nrfeas==0) break;
        if(!nd->cand1) region_gen_candidates(nd);
        int widen=(int)(6+3.0*sqrt((double)nd->visits));
        if(nd->cand_next<nd->ncand && nd->nchildren<widen){
            int expanded=-1;
            while(nd->cand_next<nd->ncand){
                int ci=nd->cand_next++;
                int cell=nd->cand1[ci], batch=nd->cand2[ci];
                if(!cell_feasible(cell)||!rmask[cell]) continue;
                if(batch){
                    int orb[4]; int kk=c4_orbit(cell,orb); int ok=1;
                    for(int i=0;i<kk;i++) if(!rmask[orb[i]]){ ok=0; break; }
                    if(!ok) continue;
                }
                if(batch){ int added[4],na; batch_or_single(cell,added,&na); for(int i=0;i<na;i++) path_stack[sp++]=added[i]; } else { add_point(cell); path_stack[sp++]=cell; }
                expanded=new_node(node,cell,batch,m);
                nd=&pool[node];
                pool[expanded].next_sibling=nd->first_child; nd->first_child=expanded; nd->nchildren++;
                break;
            }
            if(expanded>=0){ node=expanded; path_nodes[pn++]=node; break; }
        }
        if(nd->first_child<0) break;
        double logN=log((double)(nd->visits>0?nd->visits:1));
        int bestc=-1; double bestu=-1e300;
        for(int c=nd->first_child;c>=0;c=pool[c].next_sibling){
            Node *ch=&pool[c];
            double u=ch->visits==0?1e100:ch->value/ch->visits+C*sqrt(logN/ch->visits);
            if(u>bestu){ bestu=u; bestc=c; }
        }
        if(pool[bestc].c2==1){ int added[4],na; batch_or_single(pool[bestc].c1,added,&na); for(int i=0;i<na;i++) path_stack[sp++]=added[i]; } else { add_point(pool[bestc].c1); path_stack[sp++]=pool[bestc].c1; }
        node=bestc; path_nodes[pn++]=node;
        if(pn>4000) break;
    }
    int mT=region_rollout(path_stack,&sp);
    double R=reward_of(mT);
    for(int i=0;i<pn;i++){ pool[path_nodes[i]].visits++; pool[path_nodes[i]].value+=R; }
    restore_state();
}


/* ---------------- polish: swap/ILS annealing (after C7 track_b) ---------------- */
static int *dirtab; static int Wd;
static int *dcnt,*dstamp,dstamp_cur,*touched,ntouched,*dirpts,*dirstart;
static int *tcnt; static long Tglob;
static long group_pass(int x,int y,int excl,long cap,int want_pts){
    dstamp_cur++; ntouched=0; long t=0;
    for(int i=0;i<m;i++){
        if(i==excl) continue;
        int dx=px[i]-x, dy=py[i]-y; if(dx==0&&dy==0) continue;
        int d=dirtab[(dx+n)*Wd+(dy+n)];
        if(dstamp[d]!=dstamp_cur){ dstamp[d]=dstamp_cur; dcnt[d]=0; touched[ntouched++]=d; }
        t+=dcnt[d]; dcnt[d]++;
        if(cap>=0&&t>cap) return t;
    }
    if(want_pts){
        int off=0; for(int k=0;k<ntouched;k++){ dirstart[k]=off; off+=dcnt[touched[k]]; }
        static int *cursor=NULL,*cstamp=NULL;
        if(!cursor){ cursor=malloc((n+1)*Wd*sizeof(int)); cstamp=calloc((n+1)*Wd,sizeof(int)); }
        for(int k=0;k<ntouched;k++){ int d=touched[k]; cstamp[d]=dstamp_cur; cursor[d]=dirstart[k]; }
        for(int i=0;i<m;i++){
            if(i==excl) continue;
            int dx=px[i]-x, dy=py[i]-y; if(dx==0&&dy==0) continue;
            int d=dirtab[(dx+n)*Wd+(dy+n)];
            dirpts[cursor[d]++]=i;
        }
    }
    return t;
}
static void recompute_tcnt(void){
    for(int i=0;i<m;i++) tcnt[i]=(int)group_pass(px[i],py[i],i,-1,0);
    Tglob=0; for(int i=0;i<m;i++) Tglob+=tcnt[i]; Tglob/=3;
}
static void tcnt_after_removal(int x,int y,int excl){
    group_pass(x,y,excl,-1,1);
    for(int k=0;k<ntouched;k++){ int d=touched[k]; int cnt=dcnt[d]; if(cnt<2) continue;
        int st=dirstart[k]; for(int s=0;s<cnt;s++) tcnt[dirpts[st+s]]-=(cnt-1); }
}
static void tcnt_after_addition(int x,int y,int newidx){
    long t=group_pass(x,y,newidx,-1,1);
    for(int k=0;k<ntouched;k++){ int d=touched[k]; int cnt=dcnt[d]; if(cnt<2) continue;
        int st=dirstart[k]; for(int s=0;s<cnt;s++) tcnt[dirpts[st+s]]+=(cnt-1); }
    tcnt[newidx]=(int)t;
}
/* polish uses raw arrays px/py/m + occ only (blockcnt/feas not maintained) */
static void praw_add(int x,int y){ if(m==mcap){ mcap*=2; px=realloc(px,mcap*sizeof(int)); py=realloc(py,mcap*sizeof(int)); tcnt=realloc(tcnt,mcap*sizeof(int)); bestx=realloc(bestx,mcap*sizeof(int)); besty=realloc(besty,mcap*sizeof(int)); } px[m]=x; py[m]=y; tcnt[m]=0; m++; occ[y*n+x]=1; }
static void praw_del(int i){ occ[py[i]*n+px[i]]=0; m--; px[i]=px[m]; py[i]=py[m]; tcnt[i]=tcnt[m]; }
static void pdo_add(int x,int y){ praw_add(x,y); tcnt_after_addition(x,y,m-1); Tglob+=tcnt[m-1]; }
static void pdo_del(int i){ tcnt_after_removal(px[i],py[i],i); Tglob-=tcnt[i]; praw_del(i); }
static void psnapshot(void){ if(Tglob==0&&m>bestm){ bestm=m; memcpy(bestx,px,m*sizeof(int)); memcpy(besty,py,m*sizeof(int)); } }
static void pload_best(void){ memset(occ,0,N); m=0; for(int i=0;i<bestm;i++) praw_add(bestx[i],besty[i]); recompute_tcnt(); }
static void prepair_refill(void){
    while(Tglob>0){
        int worst=-1,wt=0;
        for(int i=0;i<m;i++) if(tcnt[i]>wt){ wt=tcnt[i]; worst=i; }
        if(worst<0){ recompute_tcnt(); if(Tglob==0) break; continue; }
        pdo_del(worst);
    }
    int *cells=malloc(N*sizeof(int)); double *scores=malloc(N*sizeof(double));
    while(1){
        int nc=0;
        for(int c=0;c<N;c++) if(!occ[c]) cells[nc++]=c;
        int nf=0;
        for(int i=0;i<nc;i++){ int x=cells[i]%n,y=cells[i]/n;
            if(group_pass(x,y,-1,0,0)>0) continue;
            scores[nf]=damage_proxy(cells[i])*(0.9+0.2*rndd()); cells[nf++]=cells[i]; }
        if(nf==0) break;
        int added=0;
        for(int a=0;a<8;a++){
            int bi=-1; double bs=1e300;
            for(int i=0;i<nf;i++) if(scores[i]<bs){ bs=scores[i]; bi=i; }
            if(bi<0) break; scores[bi]=1e300;
            int x=cells[bi]%n,y=cells[bi]/n;
            if(occ[y*n+x]) continue;
            if(group_pass(x,y,-1,0,0)==0){ pdo_add(x,y); added++; }
        }
        if(!added) break;
    }
    free(scores); free(cells);
}
static void polish(double seconds){
    double end=elapsed()+seconds;
    int cycle=0;
    while(elapsed()<end){
        cycle++;
        pload_best();
        int q=4+rnd(26);
        for(int k=0;k<q&&m>0;k++){
            int i=rnd(m); int x,y,tr=0;
            do{ x=rnd(n); y=rnd(n); }while(occ[y*n+x]&&++tr<20);
            if(occ[y*n+x]) continue;
            pdo_del(i); pdo_add(x,y);
        }
        if(cycle%2==0){
            /* LNS: destroy random rectangle, re-optimize region only */
            int w=24+rnd(n/2+1), h=24+rnd(n/2+1);
            int x0=rnd(n-w+1), y0=rnd(n-h+1);
            for(int i=m-1;i>=0;i--) if(px[i]>=x0&&px[i]<x0+w&&py[i]>=y0&&py[i]<y0+h) pdo_del(i);
            long rsteps=30000+150L*n;
            for(long s=0;s<rsteps;s++){
                double temp=1.1*pow(0.02/1.1,(double)s/rsteps);
                double W=2.0+2.5*(double)s/rsteps;
                double u=rndd();
                if(u<0.45){
                    int i=-1; for(int tr=0;tr<14;tr++){ int c=rnd(m); if(px[c]>=x0&&px[c]<x0+w&&py[c]>=y0&&py[c]<y0+h){ i=c; break; } }
                    if(i<0) continue;
                    long told=tcnt[i]; int bx=-1,by=-1; long bt=1L<<60;
                    for(int k=0;k<8;k++){ int x=x0+rnd(w), y=y0+rnd(h); if(occ[y*n+x]) continue;
                        long t=group_pass(x,y,i,bt==(1L<<60)?-1:bt,0);
                        if(t<bt){ bt=t; bx=x; by=y; if(bt==0) break; } }
                    if(bx<0) continue;
                    double dE=W*(double)(bt-told);
                    if(dE<=0||rndd()<exp(-dE/temp)){ pdo_del(i); pdo_add(bx,by); }
                } else if(u<0.8){
                    int bx=-1,by=-1; long bt=1L<<60;
                    for(int k=0;k<8;k++){ int x=x0+rnd(w), y=y0+rnd(h); if(occ[y*n+x]) continue;
                        long t=group_pass(x,y,-1,bt==(1L<<60)?-1:bt,0);
                        if(t<bt){ bt=t; bx=x; by=y; if(bt==0) break; } }
                    if(bx<0) continue;
                    double dE=W*(double)bt-1.0;
                    if(dE<=0||rndd()<exp(-dE/temp)) pdo_add(bx,by);
                } else {
                    int i=-1; for(int tr=0;tr<14;tr++){ int c=rnd(m); if(tcnt[c]>0&&px[c]>=x0&&px[c]<x0+w&&py[c]>=y0&&py[c]<y0+h){ i=c; break; } }
                    if(i<0) continue;
                    double dE=-W*(double)tcnt[i]+1.0;
                    if(dE<=0||rndd()<exp(-dE/temp)) pdo_del(i);
                }
                if(Tglob==0) psnapshot();
            }
            prepair_refill(); psnapshot();
            continue;
        }
        long steps=40000+200L*n;
        for(long s=0;s<steps;s++){
            double temp=1.1*pow(0.02/1.1,(double)s/steps);
            double W=2.0+2.5*(double)s/steps;
            double u=rndd();
            if(u<0.5){
                int i=-1; for(int tr=0;tr<10;tr++){ int c=rnd(m); if(tcnt[c]>0){ i=c; break; } }
                if(i<0) i=rnd(m);
                long told=tcnt[i]; int bx=-1,by=-1; long bt=1L<<60;
                for(int k=0;k<8;k++){ int x,y;
                    if(k<3){ x=rnd(n); y=py[i]; } else if(k<5){ x=px[i]; y=rnd(n); } else { x=rnd(n); y=rnd(n); }
                    if(occ[y*n+x]) continue;
                    long t=group_pass(x,y,i,bt==(1L<<60)?-1:bt,0);
                    if(t<bt){ bt=t; bx=x; by=y; if(bt==0) break; } }
                if(bx<0) continue;
                double dE=W*(double)(bt-told);
                if(dE<=0||rndd()<exp(-dE/temp)){ pdo_del(i); pdo_add(bx,by); }
            } else if(u<0.65){
                int i=rnd(m),j=rnd(m);
                if(i==j||py[i]==py[j]||px[i]==px[j]) continue;
                int x1=px[i],y1=py[i],x2=px[j],y2=py[j];
                if(occ[y1*n+x2]||occ[y2*n+x1]) continue;
                long Tsave=Tglob;
                pdo_del(i);
                int jj=-1; for(int k=0;k<m;k++) if(px[k]==x2&&py[k]==y2){ jj=k; break; }
                pdo_del(jj); pdo_add(x2,y1); pdo_add(x1,y2);
                double dE=W*(double)(Tglob-Tsave);
                if(!(dE<=0||rndd()<exp(-dE/temp))){ pdo_del(m-1); pdo_del(m-1); pdo_add(x1,y1); pdo_add(x2,y2); }
            } else if(u<0.85){
                int bx=-1,by=-1; long bt=1L<<60;
                for(int k=0;k<6;k++){ int x=rnd(n),y=rnd(n); if(occ[y*n+x]) continue;
                    long t=group_pass(x,y,-1,bt==(1L<<60)?-1:bt,0);
                    if(t<bt){ bt=t; bx=x; by=y; if(bt==0) break; } }
                if(bx<0) continue;
                double dE=W*(double)bt-1.0;
                if(dE<=0||rndd()<exp(-dE/temp)) pdo_add(bx,by);
            } else {
                int i=-1; for(int tr=0;tr<10;tr++){ int c=rnd(m); if(tcnt[c]>0){ i=c; break; } }
                if(i<0) continue;
                double dE=-W*(double)tcnt[i]+1.0;
                if(dE<=0||rndd()<exp(-dE/temp)) pdo_del(i);
            }
            if(Tglob==0) psnapshot();
        }
        prepair_refill(); psnapshot();
    }
    pload_best();
}

static void load_set_to_state(void);
static void reset_state(void);
static int *curx,*cury,curm;
static void load_cur_to_state(void){
    reset_state();
    for(int i=0;i<curm;i++) add_point(cury[i]*n+curx[i]);
}
static void polish_hybrid(double seconds){
    double end=elapsed()+seconds;
    int cycle=0;
    if(!curx){ curx=malloc(mcap*sizeof(int)); cury=malloc(mcap*sizeof(int)); }
    memcpy(curx,bestx,bestm*sizeof(int)); memcpy(cury,besty,bestm*sizeof(int)); curm=bestm;
    while(elapsed()<end){
        cycle++;
        if(cycle%3==0){
            double rem=end-elapsed(); if(rem<1) break;
            polish(rem<8?rem:8);
            memcpy(curx,bestx,bestm*sizeof(int)); memcpy(cury,besty,bestm*sizeof(int)); curm=bestm;
            continue;
        }
        load_cur_to_state();
        /* choose destroy region */
        memset(rmask,0,N);
        int dtype=rnd(3);
        if(dtype==0){
            int w=n/5+rnd(n/6+1), h=n/5+rnd(n/6+1);
            int x0=rnd(n-w+1), y0=rnd(n-h+1);
            for(int y=y0;y<y0+h;y++) for(int x=x0;x<x0+w;x++) rmask[y*n+x]=1;
        } else if(dtype==1){
            int h=n/5+rnd(n/6+1); int y0=rnd(n-h+1);
            for(int y=y0;y<y0+h;y++) for(int x=0;x<n;x++) rmask[y*n+x]=1;
        } else {
            int w=n/5+rnd(n/6+1); int x0=rnd(n-w+1);
            for(int y=0;y<n;y++) for(int x=x0;x<x0+w;x++) rmask[y*n+x]=1;
        }
        for(int i=m-1;i>=0;i--) if(rmask[py[i]*n+px[i]]) remove_point(py[i]*n+px[i]);
        /* mini-MCTS rebuild (anytime sampling) */
        pool_n=0;
        int root=new_node(-1,-1,0,m);
        double slice_end=elapsed()+6.0; if(slice_end>end) slice_end=end;
        int it=0;
        while(elapsed()<slice_end){
            double r=(double)(it%2000)/2000.0;
            double C=2.0*(1.0-0.85*sqrt(r));
            region_iteration(root,C);
            it++;
            if(pool_n>2000000){ pool_n=0; root=new_node(-1,-1,0,m); }
        }
        /* refill globally from rebuilt state; plateau-walk acceptance */
        while(nfeas>0){
            int bc=-1; double bs=1e300;
            int K=nfeas<24?nfeas:24;
            for(int k=0;k<K;k++){ int c=feas[rnd(nfeas)]; double s=damage_proxy(c); if(s<bs){ bs=s; bc=c; } }
            add_point(bc);
        }
        snapshot_best();
        if(m>=bestm-2){ memcpy(curx,px,m*sizeof(int)); memcpy(cury,py,m*sizeof(int)); curm=m; }
        else if(rndd()<0.15){ memcpy(curx,px,m*sizeof(int)); memcpy(cury,py,m*sizeof(int)); curm=m; }
    }
    load_set_to_state();
}


/* exact total triples via slope counting (independent check) */
static long verify_total(void){
    long s=0; for(int i=0;i<m;i++) s+=group_pass(px[i],py[i],i,-1,0); return s/3;
}

static void reset_state(void){
    memset(occ,0,N); memset(blockcnt,0,N*sizeof(int16_t));
    for(int c=0;c<N;c++){ feas[c]=c; fpos[c]=c; pidx[c]=-1; }
    nfeas=N; m=0;
}
static void load_set_to_state(void){ /* load bestx/besty into MCTS state */
    reset_state();
    for(int i=0;i<bestm;i++) add_point(besty[i]*n+bestx[i]);
}


int main(int argc,char**argv){
    n=atoi(argv[1]); long seed=atol(argv[2]);
    double budget=atof(argv[3]); const char *prefix=argv[4];
    int iters_pd = argc>5?atoi(argv[5]):0;
    double Cbase = argc>6?atof(argv[6]):2.0;
    double polish_frac = argc>7?atof(argv[7]):0.25;
    int rowmode = argc>8?atoi(argv[8]):0;
    if(argc>9) roll_batchp=atof(argv[9]);
    if(argc>10) dmg_alpha=atof(argv[10]); /* 0 natural, 1 shuffled, 2 center-out */
    clock_gettime(CLOCK_MONOTONIC,&T0);
    rngstate=0x9E3779B97F4A7C15ULL ^ (unsigned long long)(seed*1000003L+n*9176L+777L);
    for(int i=0;i<20;i++) xr();
    N=n*n;
    occ=calloc(N,1); blockcnt=calloc(N,sizeof(int16_t));
    feas=malloc(N*sizeof(int)); fpos=malloc(N*sizeof(int)); pidx=malloc(N*sizeof(int));
    mcap=4*n+16; px=malloc(mcap*sizeof(int)); py=malloc(mcap*sizeof(int));
    bestx=malloc(mcap*sizeof(int)); besty=malloc(mcap*sizeof(int)); bestm=0;
    tcnt=malloc(mcap*sizeof(int));
    snap_occ=malloc(N); snap_bc=malloc(N*sizeof(int16_t));
    snap_feas=malloc(N*sizeof(int)); snap_fpos=malloc(N*sizeof(int)); snap_pidx=malloc(N*sizeof(int));
    snap_px=malloc(mcap*sizeof(int)); snap_py=malloc(mcap*sizeof(int));
    path_cap=4*n+4096; path_stack=malloc(path_cap*sizeof(int));
    rmask=calloc(N,1); rfeas=malloc(N*sizeof(int));
    Wd=2*n+1; dirtab=malloc(Wd*Wd*sizeof(int));
    for(int dx=-n;dx<=n;dx++) for(int dy=-n;dy<=n;dy++){
        if(dx==0&&dy==0){ dirtab[(dx+n)*Wd+(dy+n)]=0; continue; }
        int g=igcd(dx,dy); int rdx=dx/g, rdy=dy/g;
        if(rdx<0||(rdx==0&&rdy<0)){ rdx=-rdx; rdy=-rdy; }
        dirtab[(dx+n)*Wd+(dy+n)]=rdx*Wd+(rdy+n);
    }
    Wd2=Wd; Wd3=Wd; sxtab=malloc(Wd*Wd*sizeof(int16_t)); sytab=malloc(Wd*Wd*sizeof(int16_t));
    for(int dx=-n;dx<=n;dx++) for(int dy=-n;dy<=n;dy++){
        if(dx==0&&dy==0){ sxtab[(dx+n)*Wd+(dy+n)]=0; sytab[(dx+n)*Wd+(dy+n)]=0; continue; }
        int g=igcd(dx,dy); sxtab[(dx+n)*Wd+(dy+n)]=(int16_t)(dx/g); sytab[(dx+n)*Wd+(dy+n)]=(int16_t)(dy/g);
    }
    invh=malloc(Wd*Wd*sizeof(float));
    for(int dx=-n;dx<=n;dx++) for(int dy=-n;dy<=n;dy++){
        if(dx==0&&dy==0){ invh[(dx+n)*Wd+(dy+n)]=0; continue; }
        int g=igcd(dx,dy); int ax=abs(dx/g), ay=abs(dy/g); int h=ax>ay?ax:ay;
        invh[(dx+n)*Wd+(dy+n)]=(float)pow(1.0/h,dmg_alpha);
    }
    dcnt=calloc((n+1)*Wd,sizeof(int)); dstamp=calloc((n+1)*Wd,sizeof(int));
    touched=malloc((n+1)*Wd*sizeof(int)); dirstart=malloc((n+1)*Wd*sizeof(int));
    dirpts=malloc((N+16)*sizeof(int)); dstamp_cur=0;
    roworder=malloc(n*sizeof(int));
    if(iters_pd<=0) iters_pd=200;
    double mcts_budget=budget*(1.0-polish_frac);
    fprintf(stderr,"rowmcts n=%d seed=%ld budget=%.0fs iters_pd=%d Cbase=%.2f rowmode=%d\n",n,seed,budget,iters_pd,Cbase,rowmode);
    int construction=0; long total_iters=0;
    while(elapsed()<mcts_budget && (construction==0 || (mcts_budget-elapsed())>0.3*mcts_budget)){
        construction++;
        for(int i=0;i<n;i++) roworder[i]=i;
        if(rowmode==1){ for(int i=n-1;i>0;i--){ int j=rnd(i+1); int t=roworder[i]; roworder[i]=roworder[j]; roworder[j]=t; } }
        else if(rowmode==2){ int a=n/2,b=n/2+1,w=0; while(w<n){ if(a>=0) roworder[w++]=a--; if(b<n&&w<n) roworder[w++]=b++; } }
        reset_state();
        pool_n=0;
        int root=new_node(-1,-1,-1,0);
        int decision=0;
        while(pool[root].depth<n && elapsed()<mcts_budget){
            decision++;
            double remain=mcts_budget-elapsed();
            int ipd=iters_pd;
            if(decision>1 && total_iters>0){
                double rate=(double)total_iters/elapsed();
                int rem_dec=n-pool[root].depth; if(rem_dec<3) rem_dec=3;
                ipd=(int)(rate*remain/rem_dec);
                if(ipd<20) ipd=20;
                if(ipd>iters_pd*6) ipd=iters_pd*6;
            }
            for(int it=0;it<ipd;it++){
                double r=(double)it/ipd;
                double C=Cbase*(1.0-0.85*sqrt(r));
                mcts_iteration(root,C);
                total_iters++;
                if((it&31)==0 && elapsed()>=mcts_budget) break;
            }
            Node *rt=&pool[root];
            int bestc=-1,bv=-1;
            for(int c=rt->first_child;c>=0;c=pool[c].next_sibling) if(pool[c].visits>bv){ bv=pool[c].visits; bestc=c; }
            if(bestc<0) break;
            apply_row_action(pool[bestc].c1,pool[bestc].c2);
            root=bestc; pool[root].parent=-1;
            if(pool_n>4000000){ pool_n=0; int d=pool[root].depth; root=new_node(-1,-1,-1,d); }
            if(decision%20==0) fprintf(stderr,"cons %d dec %d m=%d best=%d r=%.4f el=%.1f rollouts=%ld pool=%d\n",construction,decision,m,bestm,(double)bestm/n,elapsed(),rollouts_done,pool_n);
        }
        /* refill to maximality */
        while(nfeas>0){ int bc=-1; double bs=1e300; int K=nfeas<16?nfeas:16; for(int k=0;k<K;k++){ int c=feas[rnd(nfeas)]; double s=damage_proxy(c); if(s<bs){bs=s;bc=c;} } add_point(bc); }
        snapshot_best();
        fprintf(stderr,"construction %d done: m=%d best=%d ratio=%.4f el=%.1f\n",construction,m,bestm,(double)bestm/n,elapsed());
        double prem=budget-elapsed();
        if(prem>5){
            pload_best();
            double psec=prem*0.3; if(psec>30) psec=30;
            polish_hybrid(psec);
            fprintf(stderr,"  polish: best=%d ratio=%.4f el=%.1f\n",bestm,(double)bestm/n,elapsed());
        }
    }
    double prem=budget-elapsed();
    if(prem>2){ polish_hybrid(prem-1); }
    pload_best();
    long vt=verify_total();
    char fn[512]; snprintf(fn,sizeof fn,"%s_n%d_s%ld.json",prefix,n,seed);
    FILE *f=fopen(fn,"w");
    fprintf(f,"{\"n\": %d, \"seed\": %ld, \"points\": %d, \"ratio\": %.6f, \"triples\": %ld, \"iters\": %ld, \"rollouts\": %ld, \"constructions\": %d, \"set\": [",
            n,seed,bestm,(double)bestm/n,vt,total_iters,rollouts_done,construction);
    for(int i=0;i<bestm;i++) fprintf(f,"%s[%d,%d]",i?",":"",bestx[i],besty[i]);
    fprintf(f,"]}\n"); fclose(f);
    printf("rowmcts n=%d seed=%ld best=%d ratio=%.4f triples=%ld iters=%ld rollouts=%ld constructions=%d\n",n,seed,bestm,(double)bestm/n,vt,total_iters,rollouts_done,construction);
    return 0;
}
