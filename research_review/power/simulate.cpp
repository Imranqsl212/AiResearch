// SYNTHETIC DATA only. Standard C++17, no source records, external libraries or network.
#include <algorithm>
#include <array>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <thread>
#include <vector>

using namespace std;
using U = uint64_t;
constexpr int MAX_N = 100;
struct RNG {
    // SplitMix64. One independent stream seed assigned to each grid cell.
    U state;
    double operator()() {
        U x = (state += 0x9e3779b97f4a7c15ULL);
        x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL;
        x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL;
        return ((x ^ (x >> 31)) >> 11) * 0x1.0p-53;
    }
};
struct Job {
    int id, n, reps, mode, missing; // 0 ordinary, 1 duplicated pairs, 2 skew
    U seed;
    double delta, q, f, p, d, h, copy, vw, vs, g, crit;
};
enum {P, M, INVALID, UNKNOWN};
struct Task {
    int verdict[2], action[2][4];
    int loss(int a, int k) const { int x = action[a][k]; return x==INVALID ? 1 : verdict[x]; }
};
Task generate(const Job &j, RNG &r) {
    Task t{};
    if (j.mode == 2) { // asymmetric zero-mean when lambda=.2
        t.verdict[P] = 1;
        bool help = r() < (.25 + j.delta) / 1.25;
        int bad = int(r()*4);
        for (int k=0;k<4;k++) {
            t.action[0][k] = help ? P : M;
            t.action[1][k] = !help && k==bad ? P : M;
        }
        return t;
    }
    double u = r();
    bool diff = u < j.q;
    t.verdict[P] = diff ? (r()<.8) : (u<j.q+j.f);
    t.verdict[M] = diff ? 1-t.verdict[P] : t.verdict[P];
    double g = j.g + (r()<.5 ? -j.h : j.h);
    bool same = r()<j.copy;
    int w=0, s=0;
    for (int k=0;k<4;k++) {
        if (!same || !k) {
            double x = r();
            // Three thresholds for (loss W,loss S) = (1,0), (0,1), (1,1), else (0,0).
            w = (x<(j.d+g)/2 || (x>=j.d && x<j.p+(j.d-g)/2));
            s = (x>=(j.d+g)/2 && x<j.p+(j.d-g)/2);
        }
        // On ties use the same latent choices. Neither valid file changes the loss.
        t.action[0][k] = r()<j.vw ? INVALID : (w==t.verdict[P] ? P : M);
        t.action[1][k] = r()<j.vs ? INVALID : (s==t.verdict[P] ? P : M);
    }
    return t;
}
// Sharp endpoints in quarter units for a single task after masking. A -1 file is unknown.
pair<int,int> bounds(const Task &t) {
    int lo=4, hi=-4;
    for (int p=0;p<=1;p++) for (int m=0;m<=1;m++) {
        if ((t.verdict[P]>=0 && t.verdict[P]!=p) || (t.verdict[M]>=0 && t.verdict[M]!=m)) continue;
        int a=0, b=0;
        int cost[]={p,m,1,min(p,m)};
        for (int k=0;k<4;k++) {
            int w=t.action[0][k], s=t.action[1][k];
            a+=cost[w]-(s==UNKNOWN ? 1 : cost[s]);
            b+=(w==UNKNOWN ? 1 : cost[w])-cost[s];
        }
        lo=min(lo,a); hi=max(hi,b);
    }
    return {lo,hi};
}
struct MaskSummary {
    double width=0, width2=0, right=0, wrong=0, covers=0, direction=0;
    int low=0, high=0;
    void finish(int n, double target, int sum) {
        if (sum<low || sum>high) throw logic_error("truth outside bounds");
        double w=25.*(high-low)/n;
        width+=w; width2+=w*w;
        covers+=low<=0 && high>=0;
        right+=target>0 ? low>0 : (target<0 && high<0);
        wrong+=target>0 ? high<0 : (target<0 && low>0);
        direction+=(low>0 || high<0);
        low=high=0;
    }
};
void mask(Task t, int scheme, MaskSummary &stats, RNG &rng) {
    if (scheme==0 || scheme==1) {
        // Random ordering with a binomial number of unobserved final UIDs.
        for (auto &arm:t.action) for (int &x:arm)
            if (rng()<(scheme==0 ? .05 : .20)) x=UNKNOWN;
    } else if (scheme==2 || scheme==3) {
        for (int &v:t.verdict)
            if (rng()<(scheme==2 ? .05 : (v==1 ? .25 : .02))) v=-1;
    } else if (rng()<.10) {
        t.verdict[0]=t.verdict[1]=-1;
        for (auto &arm:t.action) for (int &x:arm) x=UNKNOWN;
    }
    auto b=bounds(t);
    stats.low+=b.first; stats.high+=b.second;
}
// Adjacent v2 pairs. Index repositories by their random polarity rank. Sample a
// uniform suffix of layout blocks, including only the last arm of a cut block.
void mask_pairs(const Task *rows, int n, double rate, MaskSummary &stats, RNG &rng) {
    int suffix=0, order[4*MAX_N];
    for (int i=0;i<8*n;i++) suffix+=rng()<rate;
    Task panel[MAX_N];
    copy(rows,rows+n,panel);
    for (int i=0;i<4*n;i++) order[i]=i;
    for (int i=0;2*i<suffix;i++) {
        int j=i+int(rng()*(4*n-i));
        swap(order[i],order[j]);
        int repo=order[i]/4, k=order[i]%4;
        int first=(k/2)^(k%2)^(repo%2);
        panel[repo].action[1-first][k]=UNKNOWN;
        if (2*i+1<suffix) panel[repo].action[first][k]=UNKNOWN;
    }
    for (int i=0;i<n;i++) {
        auto b=bounds(panel[i]);
        stats.low+=b.first;
        stats.high+=b.second;
    }
}
// Polynomial powering gives the conditional n-out-of-n empirical bootstrap law.
// Floating arithmetic. No inner Monte Carlo draws. Support is translated to start at zero.
void power(double *out, const double *base, int k, int n) {
    if (n==1) { copy(base,base+k+1,out); return; }
    double tmp[4*MAX_N+1];
    power(tmp,base,k,n/2);
    int end=k*(n/2);
    fill(out,out+2*end+1,0.);
    for (int a=0;a<=end;a++) {
        if (tmp[a]==0) continue;
        for (int b=0;b<=end;b++) out[a+b]+=tmp[a]*tmp[b];
    }
    if (n%2) {
        for (int a=k*n;a>=0;a--) {
            double s=0;
            for (int b=max(0,a-2*end);b<=min(k,a);b++) s+=base[b]*out[a-b];
            out[a]=s;
        }
    }
}
pair<int,int> bootstrap(const int *freq, int n) {
    int l=0,h=8;
    while (!freq[l]) l++;
    while (!freq[h]) h--;
    double base[9], dist[8*MAX_N+1];
    for (int i=l;i<=h;i++) base[i-l]=double(freq[i])/n;
    power(dist,base,h-l,n);
    int a=0,b=0;
    double cdf=0;
    for (int i=0;i<=(h-l)*n;i++) {
        cdf+=dist[i];
        if (cdf<.025-1e-12) a=i+1;
        if (cdf<.975-1e-12) b=i+1;
    }
    if (abs(cdf-1)>1e-10) throw logic_error("bootstrap mass");
    return {a+n*(l-4),b+n*(l-4)};
}
// All sign changes of whole repositories conditional on task magnitudes.
double flip(const int *freq, int total) {
    if (!total) return 1;
    double mass[4*MAX_N+1]={1};
    int top=0;
    for (int v=1;v<=4;v++) for (int i=0;i<freq[4-v]+freq[4+v];i++) {
        for (int x=top;x>=0;x--) {
            mass[x]*=.5;
            mass[x+v]+=mass[x];
        }
        top+=v;
    }
    double p=0;
    for (int x=0;x<=(top-abs(total))/2;x++) p+=mass[x];
    return 2*p;
}
struct Stats {
    double sum=0, sq=0;
    void add(double x) { sum+=x; sq+=x*x; }
    void report(ostream &out,int n) const {
        out<<" "<<sum/n<<" "<<sqrt(max(0.,sq-sum*sum/n)/(n-1)/n);
    }
};
struct Method {
    Stats width;
    int reject=0, covers=0;
    void observe(double lo, double hi, double truth) {
        reject+=lo>1e-10 || hi< -1e-10;
        covers+=lo<=truth+1e-10 && hi>=truth-1e-10;
        width.add(hi-lo);
    }
    void report(ostream &out,int n) const {
        out<<" "<<double(reject)/n<<" "<<double(covers)/n;
        width.report(out,n);
    }
};
double half(int n, int sum, int ss, double critical) {
    return critical * sqrt(max(0.,(ss-double(sum)*sum/n)/(n-1)/n));
}
string simulate(const Job &j) {
    RNG rng{j.seed}, masks{j.seed^0x8c836dbf66f30145ULL};
    int n=j.n, reps=j.reps, flips=0, flat=0;
    array<MaskSummary,7> lost{};
    RNG blocked{j.seed^0x2ad116349b22dc11ULL};
    Task raw[MAX_N];
    Method paired, bootstrap_ci, naive;
    Stats estimate,wmean,smean,disagrees;
    for (int rep=0;rep<reps;rep++) {
        int freq[9]={}, sum=0, ss=0, w=0,s=0,disc=0;
        Task t{};
        for (int i=0;i<n;i++) {
            if (j.mode!=1 || i%2==0) t=generate(j,rng);
            int z=0;
            for (int k=0;k<4;k++) {
                int a=t.loss(0,k), b=t.loss(1,k);
                z+=a-b; disc+=a!=b; w+=a; s+=b;
            }
            freq[z+4]++; sum+=z; ss+=z*z;
            if (j.missing) {
                raw[i]=t;
                for (int a=0;a<5;a++) mask(t,a,lost[a],masks);
            }
        }
        if (j.missing) {
            mask_pairs(raw,n,.05,lost[5],blocked);
            mask_pairs(raw,n,.20,lost[6],blocked);
            for (auto &v:lost) v.finish(n,j.delta,sum);
        }
        double y=25.*sum/n;
        estimate.add(y); wmean.add(25.*w/n); smean.add(25.*s/n); disagrees.add(25.*disc/n);
        double h=25*half(n,sum,ss,j.crit);
        flat+=ss*n==sum*sum;
        paired.observe(y-h,y+h,100*j.delta);
        double bad=100*half(4*n,sum,disc,1.959963984540054);
        naive.observe(y-bad,y+bad,100*j.delta);
        auto b=bootstrap(freq,n);
        bootstrap_ci.observe(25.*b.first/n,25.*b.second/n,100*j.delta);
        flips+=flip(freq,sum)<=.05;
    }
    ostringstream out;
    out<<setprecision(14)<<j.id;
    for (const auto &x:{estimate,wmean,smean,disagrees}) x.report(out,reps);
    for (const auto &method:{paired,bootstrap_ci,naive}) method.report(out,reps);
    out<<" "<<double(flips)/reps<<" "<<double(flat)/reps;
    if (j.missing) for (auto &v:lost) {
        Stats{v.width,v.width2}.report(out,reps);
        out<<" "<<v.covers/reps<<" "<<v.right/reps<<" "<<v.wrong/reps<<" "<<v.direction/reps;
    }
    return out.str();
}
int main(int argc,char **argv) {
    if (argc>1 && string(argv[1])=="--check") {
        // Feed fabricated task fixtures and histograms from the independent Python suite.
        char op;
        while (cin>>op) {
            if (op=='B') {
                Task t;
                cin>>t.verdict[0]>>t.verdict[1];
                for (auto &a:t.action) for (auto &x:a) cin>>x;
                auto b=bounds(t);
                cout<<b.first<<" "<<b.second<<"\n";
            } else {
                int f[9],n=0,s=0;
                for (int k=0;k<9;k++) { cin>>f[k]; n+=f[k]; s+=(k-4)*f[k]; }
                if (n<1 || n>MAX_N) return 1;
                auto b=bootstrap(f,n);
                cout<<b.first<<" "<<b.second<<" "<<setprecision(16)<<flip(f,s)<<"\n";
            }
        }
        return 0;
    }
    vector<Job> jobs;
    Job j{};
    while (cin>>j.id>>j.n>>j.reps>>j.mode>>j.missing>>j.seed>>j.delta>>j.q>>j.f
              >>j.p>>j.d>>j.h>>j.copy>>j.vw>>j.vs>>j.g>>j.crit) {
        if (j.n<2 || j.n>MAX_N || j.reps<2) return 1;
        jobs.push_back(j);
    }
    atomic<size_t> index{0};
    vector<string> results(jobs.size());
    vector<thread> pool;
    int workers=argc>1 ? stoi(argv[1]) : 2;
    if (workers<1 || workers>32) return 1;
    for (int k=0;k<workers;k++) pool.emplace_back([&] {
        while (true) {
            auto i=index.fetch_add(1);
            if (i>=jobs.size()) break;
            results[i]=simulate(jobs[i]);
        }
    });
    for (auto &worker:pool) worker.join();
    for (const auto &line:results) cout<<line<<"\n";
}
