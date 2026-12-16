// Continuous angle and pivot enclosure for a piecewise affine clock.
// Use signed overflow traps, e.g. g++ -O3 -std=c++17 -pthread -ftrapv check.cpp -o check
#include <iostream>
#include <tuple>
#include <cstdlib>
#include <cstdio>
#include <fstream>
#include <vector>
#include <array>
#include <algorithm>
#include <cassert>
#include <string>
#include <numeric>
#include <thread>
#include <atomic>
#include <cmath>
#include <chrono>
using namespace std;
using I=long long;
using W=__int128_t;
using U=unsigned long long;
constexpr int K=96;
constexpr I scale=100000, unit=1000000, R=8;
using Triple=array<I,3>;
void require(bool q,const char* s="check failed"){if(!q){cerr<<s<<"\n";exit(2);}}
template<class T>T ceildiv(T a,T b){return a/b+(a%b>0);}
struct Vertex{int x,y,t;};
struct Pivot{
    Triple x,y,t;
    int d;
};
struct Cell{
    int low,high,rho;
    Vertex v[4];
};
struct Field{
    int k,h[K][K],t[K+1][K+1];
    Cell a[2][K][K];
    void load(string name){
        ifstream in(name);
        require(bool(in>>k)&&k>=1&&k<=K,"size");
        for(int i=0;i<k;i++)for(int j=0;j<k;j++)require(bool(in>>h[i][j])&&h[i][j]>=0&&h[i][j]<=8*scale,"density");
        for(int i=0;i<=k;i++)for(int j=0;j<=k;j++)require(bool(in>>t[i][j])&&abs(I(t[i][j]))<=3000000,"clock");
        for(int i=0;i<=k;i++)for(int j=0;j<=k;j++)require(t[i][j]==t[j][i]&&(i==k||j==k||h[i][j]==h[j][i]),"symmetry");
        for(int f=0;f<=1;f++)for(int i=0;i<k;i++)for(int j=0;j<k;j++){
            auto &c=a[f][i][f?k-1-j:j];
            c.rho=h[i][j];
            c.high=-3000001;c.low=3000001;
            for(int r=0;r<4;r++){
                int x=i+(r==1||r==2),y=j+(r>=2);
                c.v[r]={x,f?k-y:y,t[x][y]};
                c.high=max(c.high,t[x][y]);c.low=min(c.low,t[x][y]);
            }
            for(int r:{0,2})require(c.v[r].t!=c.v[r+1].t||c.v[r].t!=c.v[(r+2)%4].t,"flat triangle");
        }
    }
    Pivot get(int i,int j,int u,int d)const{
        Pivot p;p.d=d;
        for(int s=0;s<3;s++){
            int x=i+(u==0?s>0:s==0),y=j+(u==0?s==2:s<2);
            int a=min(x/d,k-1),b=min(y/d,k-1);
            I l=x-a*d,r=y-b*d;
            p.x[s]=x;p.y[s]=y;
            p.t[s]=(d-max(l,r))*t[a][b]+min(l,r)*t[a+1][b+1]+(l>=r?(l-r)*t[a+1][b]:(r-l)*t[a][b+1]);
        }
        return p;
    }
};
Field F;
struct Add {I a[3]={},b[3]={};};
struct Bound{
    I a,b;Triple u; // a*D*dx + b*D*dy <= u
};
struct Arc {I a,b; Triple u;};
struct Solver{
    int n,d,k;
    vector<Add> inc;
    vector<array<Triple,2>> mov;
    I corners[K+1][K+1];
    Solver(int N):n(N),k(F.k),inc(n+2),mov(n){}
    // Add slope/intercept terms for the positive hinges at vertices, or a common tangent of a negative hinge on a bin.
    void rect(const Pivot &p){
        fill(inc.begin(),inc.end(),Add{});
        for(int x=0;x<=k;x++)for(int y=0;y<=k;y++){
            I c=corners[x][y];
            if(!c)continue;
            I a[3],b[3];
            for(int i=0;i<3;i++){a[i]=I(x)*d-p.x[i];b[i]=(p.y[i]-I(y)*d)*n;}
            if(c>0){
                for(int i=0;i<3;i++){
                    int l=1,r=n+1;
                    if(a[i]>0)l=int(clamp<I>(1-b[i]/a[i],1,n+1));
                    else if(a[i]<0)r=int(clamp<I>(ceildiv<I>(b[i],-a[i]),1,n+1));
                    else if(b[i]<=0)continue;
                    if(l>=r)continue;
                    inc[l].a[i]+=a[i]*c;inc[l].b[i]+=b[i]*c;
                    inc[r].a[i]-=a[i]*c;inc[r].b[i]-=b[i]*c;
                }
            }else{
                I A=a[0]+a[1]+a[2],B=b[0]+b[1]+b[2];
                // Same tangent on both ends of each bin. Use a separate array of bin changes.
                int l=1,r=n;
                if(A>0)l=int(clamp<I>(ceildiv<I>(-2*B-A,2*A),1,n));
                else if(A<0)r=int(clamp<I>(ceildiv<I>(2*B+A,-2*A),1,n));
                else if(B<=0)continue;
                if(l>=r)continue;
                for(int i=0;i<3;i++){
                    inc[l].a[i]+=a[i]*c;inc[l].b[i]+=b[i]*c;
                    inc[r].a[i]-=a[i]*c;inc[r].b[i]-=b[i]*c;
                    // inc represents endpoint indices [l,r). Right values need the tangent of the bin to their left.
                    if(l>1)mov[l-1][1][i]-=(l*a[i]+b[i])*c*R;
                    mov[r-1][1][i]+=(r*a[i]+b[i])*c*R;
                }
            }
        }
        Add z;
        for(int j=1;j<=n;j++)for(int i=0;i<3;i++){
            z.a[i]+=inc[j].a[i];z.b[i]+=inc[j].b[i];
            I val=(z.a[i]*j+z.b[i])*R;
            if(j<n)mov[j][0][i]+=val;
            if(j>1)mov[j-1][1][i]+=val;
        }
    }
    // Always round an upper bound upward. Denominators have fixed sign.
    inline I narrow(W z){
        require(z>-(W(1)<<56)&&z<(W(1)<<56),"ratio overflow");
        return I(z);
    }

    // The three geometric faces have coefficients in {-1,0,1}.
    // Compute all six endpoint bounds for an arc together.
    template<bool Init> inline void apply(const Arc &v,I j,I (&tmp)[2][3]){
        I A=v.a*n,B=v.b;
        auto set=[&](int e,int i,I x){
            if constexpr(Init) tmp[e][i]=x;
            else tmp[e][i]+=x;
        };
        if(B==0 || A==0){
            for(int i=0;i<3;i++){
                I u=v.u[i]*R;
                if(v.a==1&&B==0){set(0,i,u*j);set(1,i,u*(j+1));}
                else if(A==0){
                    I val=B==1?u*n:ceildiv<I>(u*n,B);
                    set(0,i,val);set(1,i,val);
                }else{
                    set(0,i,ceildiv<I>(u*j,v.a));
                    set(1,i,ceildiv<I>(u*(j+1),v.a));
                }
            }
            return;
        }
        I z=2*j+1,h=2*A+B*z;
        for(int e=0;e<2;e++){
            I t=j+e,den=A+B*t;
            if(abs(v.a)==1 && abs(B)==1){
                I numer=I(n)*R*(4*A*t+B*z*z),denom=h*h;
                for(int i=0;i<3;i++){
                    I u=v.u[i];
                    if(!u)set(e,i,0);
                    else if((A>0)==(B>0)?u>0:u<0){
                        if(abs(u)<=12000)set(e,i,ceildiv<I>(u*numer,denom));
                        else set(e,i,narrow(ceildiv<W>(W(u)*numer,denom)));
                    }else set(e,i,ceildiv<I>(u*t*n*R,den));
                }
            }else{
                W numer=W(n)*R*(W(4)*A*t+W(B)*z*z),denom=W(h)*h;
                for(int i=0;i<3;i++){
                    I u=v.u[i];
                    if(!u)set(e,i,0);
                    else if((A>0)==(B>0)?u>0:u<0)set(e,i,narrow(ceildiv<W>(u*numer,denom)));
                    else set(e,i,narrow(ceildiv<W>(W(u)*t*n*R,W(den))));
                }
            }
        }
    }
    void cut(const Pivot &p,const Cell& c,int s,int flip,int lo,int hi){
        const Vertex *v[3]={&c.v[s],&c.v[s+1],&c.v[(s+2)%4]};
        auto &q=*v[0];auto &r=*v[1];auto &w=*v[2];
        if(min({q.t,r.t,w.t})*I(d)>=max({p.t[0],p.t[1],p.t[2]}))return;
        Bound edge[4];
        for(int l=0;l<3;l++){
            auto &m=*v[l];auto &b=*v[(l+1)%3];
            I a1=b.y-m.y,a2=m.x-b.x;
            if(flip){a1=-a1;a2=-a2;}
            edge[l].a=a1;edge[l].b=a2;
            for(int i=0;i<3;i++)edge[l].u[i]=a1*(I(m.x)*d-p.x[i])+a2*(I(m.y)*d-p.y[i]);
        }
        I A=I(r.t-q.t)*(r.x-q.x),B=I(w.t-r.t)*(w.y-r.y);
        edge[3].a=A;edge[3].b=B;
        for(int i=0;i<3;i++)edge[3].u[i]=p.t[i]-q.t*I(d)+A*(I(q.x)*d-p.x[i])+B*(I(q.y)*d-p.y[i]);
        I total[4];
        for(int l=0;l<4;l++)total[l]=edge[l].u[0]+edge[l].u[1]+edge[l].u[2];
        for(int j=lo;j<hi;j++){
            int top=-1,bot=-1;
            I upper=0,lower=0;
            for(int l=0;l<4;l++){
                const Bound& e=edge[l];
                I e0=e.a*n+e.b*j,e1=e0+e.b;
                if(e0>0&&e1>0){
                    if(top<0||W(total[l])*upper<W(total[top])*(e0+e1)){upper=e0+e1;top=l;}
                }else if(e0<0&&e1<0){
                    if(bot<0||W(total[l])*lower<W(total[bot])*(-e0-e1)){lower=-e0-e1;bot=l;}
                }
            }
            // If an edge is parallel at a bin endpoint use the bounding square instead.
            if(top<0||bot<0){
                for(int e=0;e<2;e++)for(int i=0;i<3;i++)mov[j][e][i]+=I(d)*(j+e)*c.rho*R;
                continue;
            }
            Arc a={edge[top].a,edge[top].b,edge[top].u};
            Arc b={-edge[bot].a,-edge[bot].b,edge[bot].u};
            // lower is -r <= n/(-e), so its numerator stays n.

            // An empty intersection can be detected without any division.
            // After clearing the positive denominators, the sign test
            // is affine in the pivot and separately affine in slope.
            bool empty=true;
            I va=a.a*n+a.b*j,vb=b.a*n+b.b*j;
            for(int i=0;i<3;i++){
                W g=W(a.u[i])*vb+W(b.u[i])*va;
                if(g>0||g+W(a.u[i])*b.b+W(b.u[i])*a.b>0){empty=false;break;}
            }
            if(empty)continue;
            I tmp[2][3]; I sum=0;
            apply<true>(a,j,tmp);apply<false>(b,j,tmp);
            for(int e=0;e<2;e++)for(int i=0;i<3;i++){
                tmp[e][i]=max<I>(0,tmp[e][i]);sum+=tmp[e][i];
            }
            for(int e=0;e<2;e++)for(int i=0;i<3;i++)
                mov[j][e][i]+=c.rho*(sum>I(3)*d*(2*j+1)*R?(I(d)*(j+e)*R):tmp[e][i]);
        }
    }
    void chart(Pivot p,int flip,Triple &result){
        if(flip)for(auto &z:p.y)z=k*d-z;
        I low=min({p.t[0],p.t[1],p.t[2]}),high=max({p.t[0],p.t[1],p.t[2]});
        I xl=min({p.x[0],p.x[1],p.x[2]}),yl=min({p.y[0],p.y[1],p.y[2]});
        fill(mov.begin(),mov.end(),array<Triple,2>{});
        for(int i=0;i<=k;i++)fill_n(corners[i],k+1,0LL);
        I zero=0;
        for(int x=0;x<k;x++){
            I mx=0;
            for(int y=0;y<k;y++){
                const Cell &c=F.a[flip][x][y];
                if(!c.rho||I(c.low)*d>=high)continue;
                if(I(y)*d*n<=(yl+1)*n+k*d&&I(y+1)*d*n>=yl*n-k*d)mx=max<I>(mx,c.rho);
                if(I(c.high)*d<=low){
                    corners[x+1][y]+=c.rho;corners[x+1][y+1]-=c.rho;
                    corners[x][y]-=c.rho;corners[x][y+1]+=c.rho;
                }else{
                    I a=x*d-xl-1,b=(x+1)*d-xl,f=y*d-yl-1,g=(y+1)*d-yl;
                    int j0=1,j1=n;
                    if(b<=0){swap(a,b);a=-a;b=-b;swap(f,g);f=-f;g=-g;}
                    // Need [a*m,b*m] to meet [f,g].
                    if(b>0)j0=max(1,int(clamp<I>(f*n/b,0,n)));
                    if(b==0&&f>0)continue;
                    if(a>0)j1=min(n,int(clamp<I>(g*n/a,-1,n))+1);
                    if(a<0)j0=max(j0,int(clamp<I>(g*n/a,0,n)));
                    if(a==0&&g<0)continue;
                    if(j0>=j1)continue;
                    cut(p,c,0,flip,j0,j1);cut(p,c,2,flip,j0,j1);
                }
            }
            zero+=mx;
        }
        rect(p);
        I limit=8*unit,small=ceildiv<I>(zero*unit,k*scale);
        for(int i=0;i<3;i++)result[i]+=small*small;
        for(int j=1;j<n;j++){
            I add[3]={};I all=0;
            for(int i=0;i<3;i++){
                I v[2];
                for(int e=0;e<2;e++){
                    I z=mov[j][e][i],div=I(j+e)*d*k*R;
                    require(z>=0,"negative upper envelope");
                    v[e]=z<=I(800000000000000000)?ceildiv<I>(z*10,div):I(3)*limit;
                }
                I a=v[0],b=v[1];
                if(max(a,b)>2*limit){all=4*limit*limit;break;}
                add[i]=ceildiv<I>(a*a+a*b+b*b,3)+ceildiv<I>(max<I>(0,b-a)*b,3*j);
                all+=add[i];
            }
            for(int i=0;i<3;i++)result[i]=min<I>(I(1)<<61,result[i]+(all>3*limit*limit?limit*limit:add[i]));
        }
    }
    I eval(Pivot p){
        d=p.d;
        Triple res={};
        for(int s=0;s<2;s++){
            chart(p,0,res);chart(p,1,res);swap(p.x,p.y);
        }
        I z=max({res[0],res[1],res[2]});
        return z;
    }
};
struct Node{int x,y,u;};
using Clock=chrono::steady_clock;
int main(int argc,char**argv){
    require(argc>=2,"usage: check density.dat [threads [startD [startN [maxD]]]]");
    F.load(argv[1]); int k=F.k;
    int nt=argc>=3?atoi(argv[2]):8;
    int d=argc>=4?atoi(argv[3]):8;
    int n=argc>=5?atoi(argv[4]):640;
    int last=argc>=6?atoi(argv[5]):8192;
    bool shardMode=(argc>=11&&string(argv[6])=="shard");
    // Shard mode addresses a single level directly, so d/n take the level's
    // values (d up to 512, n up to 16384) rather than a start level's.
    require(nt>=1&&nt<=64&&d>=1&&d<=(shardMode?8192:64)&&n>=16&&n<=(shardMode?16384:4096)&&last>=d&&last<=8192);
    // Hafren replay patch v3 (2026-12-15): shard mode for parallel replay.
    // Usage: check density.dat threads D N 8192 shard jobsfile start end outfile
    // Evaluates scores[start..end) of the level's job list (Solver::eval untouched)
    // and writes them in scores.ckpt chunk format. Merge recomputes digest/next jobs.
    if(shardMode){
        ifstream jf(argv[7]); require(bool(jf),"jobsfile");
        int jd,jn; long long jcount; jf>>jd>>jn>>jcount;
        require(jd==d&&jn==n&&jcount>0,"jobs header");
        vector<Node> jobs; jobs.reserve(size_t(jcount));
        for(long long i=0;i<jcount;i++){int x,y,u; jf>>x>>y>>u; jobs.push_back({x,y,u});}
        require(int(jobs.size())==jcount,"jobs count");
        long long start=atoll(argv[8]),end=atoll(argv[9]);
        require(start>=0&&end>=start&&end<=jcount,"shard range");
        vector<I> scores(size_t(end-start),-1);
        atomic<long long> index(start);
        auto task=[&](){
            Solver s(n);
            while(true){
                long long j=index.fetch_add(1);
                if(j>=end)break;
                auto [x,y,u]=jobs[size_t(j)];
                scores[size_t(j-start)]=s.eval(F.get(x,y,u,d));
            }
        };
        vector<thread> workers;
        for(int j=1;j<nt;j++)workers.emplace_back(task);
        task();
        for(auto &w:workers)w.join();
        ofstream of(argv[10]); require(bool(of),"outfile");
        of<<"SCORES "<<d<<" "<<jcount<<"\nCHUNK "<<start<<" "<<end<<"\n";
        for(auto v:scores)of<<v<<"\n";
        of.close();
        cout<<"shard D "<<d<<" ["<<start<<","<<end<<") done"<<endl;
        return 0;
    }
    vector<Node> jobs;
    I tot=0,leaf=0;
    // Hafren replay patch (2026-12-15): checkpoint/resume of the level job list only.
    // Eval/enclosure code untouched. Usage: argv[6]=="resume" loads ckpt.txt if present.
    bool resumed=false;
    if(argc>=7&&string(argv[6])=="resume"){
        ifstream ck("ckpt.txt");
        if(ck){
            long long td,tn,tt,tl,tc;
            if(ck>>td>>tn>>tt>>tl>>tc){
                d=int(td);n=int(tn);tot=tt;leaf=tl;
                jobs.reserve(size_t(tc));
                for(long long i=0;i<tc;i++){int x,y,u;ck>>x>>y>>u;jobs.push_back({x,y,u});}
                resumed=bool(ck)||jobs.size()==size_t(tc);
            }
        }
    }
    if(!resumed){
        for(int x=0;x<k*d;x++)for(int y=x;y<k*d;y++){
            if(x<y)jobs.push_back({x,y,0});
            jobs.push_back({x,y,1});
        }
    }
    I numerator=0;
    for(int i=0;i<k;i++)for(int j=0;j<k;j++)numerator+=F.h[i][j];
    cout<<"mass "<<numerator<<"/"<<k*k*scale<<endl;
    if(resumed)cout<<"resumed from checkpoint D "<<d<<" N "<<n<<" count "<<jobs.size()<<" tot "<<tot<<" leaf "<<leaf<<endl;
    auto start=Clock::now();
    for(;d<=last;d*=2,n=min(16384,2*n)){
        require(jobs.size() < 1000000000ULL,"too many jobs");
        vector<I> scores(jobs.size(),-1);
        cout<<"D "<<d<<" N "<<n<<" count "<<jobs.size()<<endl;
        // Hafren replay patch v2 (2026-12-15): intra-level chunk checkpointing.
        // Jobs are evaluated in fixed chunks; after each chunk its scores are
        // appended to scores.ckpt. On resume, completed chunks are reloaded.
        // scores[j] values are identical to the unpatched program (indexed by j);
        // only evaluation order/scheduling differs, as it already does across threads.
        const int CHUNK=50000;
        int chunkDone=0;
        {
            ifstream sf("scores.ckpt");
            if(sf){
                string tag; int sd; long long scount;
                if(sf>>tag>>sd>>scount&&tag=="SCORES"&&sd==d&&scount==int(jobs.size())){
                    int cs,ce;
                    while(sf>>tag>>cs>>ce){
                        if(tag!="CHUNK"||cs!=chunkDone)break;
                        bool ok=true;
                        for(int j=cs;j<ce;j++){long long v; if(!(sf>>v)){ok=false;break;} scores[j]=v;}
                        if(!ok)break;
                        chunkDone=ce;
                    }
                }
            }
            if(chunkDone)cout<<"resumed scores D "<<d<<" done "<<chunkDone<<" of "<<jobs.size()<<endl;
        }
        for(int cs=chunkDone;cs<int(jobs.size());cs+=CHUNK){
            int ce=min<int>(cs+CHUNK,int(jobs.size()));
            atomic<int> index(cs);
            auto task=[&](){
                Solver s(n);
                while(true){
                    int j=index.fetch_add(1);
                    if(j>=ce)break;
                    auto [x,y,u]=jobs[j];
                    scores[j]=s.eval(F.get(x,y,u,d));
                }
            };
            vector<thread> workers;
            for(int j=1;j<nt;j++)workers.emplace_back(task);
            task();
            for(auto &w:workers)w.join();
            ofstream sf("scores.ckpt",ios::app);
            if(cs==0)sf<<"SCORES "<<d<<" "<<jobs.size()<<"\n";
            sf<<"CHUNK "<<cs<<" "<<ce<<"\n";
            for(int j=cs;j<ce;j++)sf<<scores[j]<<"\n";
            sf.flush();sf.close();
        }
        vector<Node> next;
        I mx=0,worst=0,nok=0;U hash=0;
        Node bad{};
        for(int j=0;j<int(jobs.size());j++){
            auto [x,y,u]=jobs[j];I v=scores[j];
            require(v>=0);
            hash=hash*1000003+U(v);
            if(W(v)*303964<W(n)*unit*unit*unit){
                mx=max(mx,v);nok++;
            }else{
                if(v>worst){worst=v;bad=jobs[j];}
                next.push_back({2*x,2*y,u});next.push_back({2*x+1,2*y+1,u});
                for(int a:{0,1})next.push_back({2*x+1-u,2*y+u,a});
            }
        }
        tot+=jobs.size();leaf+=nok;
        cout<<"accepted "<<nok<<" max "<<mx<<" digest "<<hash<<" remaining "<<jobs.size()-nok;
        if(worst)cout<<" worst "<<worst<<" at "<<bad.x<<" "<<bad.y<<" "<<bad.u;
        cout<<" elapsed "<<chrono::duration<double>(Clock::now()-start).count()<<endl;
        if(next.empty()){
            cout<<"PASS triangles "<<tot<<" leaves "<<leaf<<endl;
            return 0;
        }
        jobs.swap(next);
        { // Hafren replay patch: persist next level's job list (atomic rename).
            ofstream ck("ckpt.tmp");
            ck<<2*d<<" "<<min(16384,2*n)<<" "<<tot<<" "<<leaf<<" "<<jobs.size()<<"\n";
            for(auto &jb:jobs)ck<<jb.x<<" "<<jb.y<<" "<<jb.u<<"\n";
            ck.close();
            rename("ckpt.tmp","ckpt.txt");
            string done="scores-D"+to_string(d)+".txt";
            rename("scores.ckpt",done.c_str());
        }
    }
    cerr<<"INCOMPLETE "<<jobs.size()/4<<" unresolved parents\n";
    return 1;
}
