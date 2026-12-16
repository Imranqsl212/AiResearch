// Minimum number of histories forcing one error at eight fixed positions.
// The incidence forest and the covering subproblem are explained in README.md.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <string>
#include <vector>

using Mask = std::uint64_t;
using std::vector;
using std::array;
using Tree = std::array<vector<int>, 2>;

constexpr int ALL = (1 << 9) - 1;   // ordinary points, omitting the pivot
constexpr Mask GOAL = (Mask(1) << 36) - 1; // their unordered pairs
constexpr int M = 15;

static int size(int x){ return __builtin_popcount(x); }
static int count(Mask x){ return __builtin_popcountll(x); }
static int first(Mask x){ return __builtin_ctzll(x); }
static void check(bool b) {
    if (!b) { std::cerr << "Internal check failed\n"; std::abort(); }
}

// A representative of each colored tree. Recursive code: each vertex
// is parentheses enclosing the sorted encodings of all its child subtrees.
struct Graph {
    array<vector<int>,10> adj;
    vector<int> low;
    std::string encode(int v, int parent) const {
        vector<std::string> children;
        for (int w: adj[v]) if (w != parent) children.push_back(encode(w,v));
        std::sort(children.begin(), children.end());
        std::string s = "(";
        for (const auto &c: children) s += c;
        return s + ")";
    }

    // Number the edge (u,v) by max(u,v)-1, using increasing preorder.
    // A block contains a coordinate iff its distance to the edge is odd.
    int mask(int v, int parent=-1, int parity=0) const {
        int answer = 0;
        for (int w: adj[v]) if (w != parent) {
            answer |= parity << (std::max(v,w)-1);
            answer |= mask(w,v,parity^1);
        }
        return answer;
    }
};

vector<Tree> trees[11];
vector<std::string> rooted[11];
vector<int> interchangeable[11];

static void root_shapes(int order, int left, const std::string &lower, const std::string &prefix) {
    if (left) {
        for (int n=1; n<=left; ++n)
            for (const auto &child: rooted[n])
                if (child>=lower) root_shapes(order,left-n,child,prefix+child);
        return;
    }
    const std::string code = "("+prefix+")";
    rooted[order].push_back(code);
    if (order==1) return;
    Graph g;
    int next=0;
    vector<int> path;
    for (char c: code) {
        if (c==')') { path.pop_back(); continue; }
        int v=next++;
        if (path.size()%2==0) g.low.push_back(v);
        if (!path.empty()) {
            int p=path.back();
            g.adj[p].push_back(v);
            g.adj[v].push_back(p);
        }
        path.push_back(v);
    }
    if (g.low.size()>5 || order-g.low.size()>5) return;
    for (int v:g.low) if (g.encode(v,-1)<code) return;
    Tree blocks;
    for (int v=0; v<order; ++v) {
        int side = std::find(g.low.begin(),g.low.end(),v)==g.low.end();
        blocks[side].push_back(g.mask(v));
    }
    for (const auto &side:blocks) for (int row:side) check(size(row)+1==int(side.size()));
    trees[order].push_back(blocks);
}

struct Piece {
    int block;
    int card;
};
vector<Piece> options[2][512];
Mask edge[512];

static void setup() {
    trees[1].push_back(Tree{vector<int>{0},vector<int>{}});
    trees[1].push_back(Tree{vector<int>{},vector<int>{0}});
    int expected[11]={0,2,1,2,3,6,10,20,34,56,65};
    for (int n=1;n<=10;++n) {
        root_shapes(n,n-1,"","");
        check(int(trees[n].size())==expected[n]);
        for (const Tree &t:trees[n]) {
            int swaps=0;
            for (int i=0;i+1<n-1;++i) {
                bool ok=true;
                for (auto &side:t) for (int b:side) {
                    int permuted=((b>>i)&1)==((b>>(i+1))&1) ? b : (b^(3<<i));
                    if (std::find(side.begin(),side.end(),permuted)==side.end()) ok=false;
                }
                if (ok) swaps|=1<<i;
            }
            interchangeable[n].push_back(swaps);
        }
    }
    int i = 0;
    for (int x=1;x<=ALL;++x) if (size(x)==2) edge[x]=Mask(1)<<i++;
    check(i==36);
    for (int side=0;side<2;++side) {
        int card=84*side;
        for (int x=1;x<=ALL;++x) if (size(x)==3) {
            for (int b=1;b<=ALL;++b)
                if (size(b)==4 && !(b&x)) options[1-side][b].push_back({x,card});
            ++card;
        }
        check(card==84*(side+1));
    }
}

struct Layout {
    int count[2]{};
    int row[2][M]{};
    int degree[36]{};
    int link[36][M]{};
    bool used[2][512]{};
    // Each pivot-containing row chooses a side and an ordinary triple.
    // link[e] lists their indices for every pair e that they cover.
    int cardinality[168]{};
    int histogram[M+1]{}; // only positive indices matter
    Mask cards[168]{};

    void add(int side,int b) {
        check(!used[side][b]);
        used[side][b]=true;
        row[side][count[side]++]=b;
        for (auto p: options[side][b]) {
            int k=cardinality[p.card]++;
            --histogram[k];
            ++histogram[k+1];
            Mask label=edge[ALL^b^p.block];
            cards[p.card] |= label;
            int f=first(label);
            link[f][degree[f]++]=p.card;
        }
    }
    // Pop in reverse order of insertion. Each label gets at most one
    // contribution from this particular old row.
    void pop(int side) {
        int b=row[side][--count[side]];
        used[side][b]=false;
        for (auto p:options[side][b]) {
            int k=cardinality[p.card]--;
            --histogram[k];
            ++histogram[k-1];
            Mask label=edge[ALL^b^p.block];
            cards[p.card] ^= label;
            int f=first(label);
            check(link[f][--degree[f]]==p.card);
        }
    }
    // Optimistic bound before accounting for common labels.
    bool enough(int d) const {
        int cap=0;
        for (int k=std::max(count[0],count[1]); k>0 && d>0; --k) {
            int take=std::min(d,histogram[k]);
            cap+=take*k;
            d-=take;
        }
        return cap>=36;
    }
};

// Build a collection of pairs of which no added row can cover two.
static bool packed(const Layout &L, int d) {
    Mask rem=GOAL;
    while (rem) {
        if (d--==0) return true;
        int e=first(rem);
        Mask mask=0;
        for (int i=0;i<L.degree[e];++i) mask |= L.cards[L.link[e][i]];
        rem &= ~mask;
    }
    return false;
}

// The independent-label filter is only a lower bound. Exhaust the remaining
// choices recursively when it cannot rule a base out.
static bool cover(const Layout &L, Mask left, int d) {
    if (!left) return true;
    if (d<=0) return false;
    int pivot=-1;
    Mask rem=left;
    for (int step=0; rem; ++step) {
        if (step>=d) return false;
        int best=-1, amount=37;
        Mask neighbors=0;
        for (Mask z=rem; z; z&=z-1) {
            int e=first(z);
            Mask joined=0;
            for (int j=0;j<L.degree[e];++j)
                joined|=L.cards[L.link[e][j]];
            int k=count(joined&rem);
            if (k<amount) {best=e;neighbors=joined;amount=k;}
        }
        check(best>=0 && amount>0);
        if (pivot<0) pivot=best;
        rem &= ~neighbors;
    }
    for (int j=0;j<L.degree[pivot];++j) {
        Mask selected=L.cards[L.link[pivot][j]];
        if (cover(L,left&~selected,d-1)) return true;
    }
    return false;
}

// Positive controls. In the balanced example, 3 and 4 have highest degree.
// Relabel each as the last coordinate, then solve for its eleven additions.
static void witness() {
    const Tree example = {{
        {92,216,29,792,356,344,340,326,332,284,649,657},
        {354,664,102,153,674,537,294,163,547,673,643,705}
    }};
    for (int pivot: {3,4}) {
        Layout L;
        for (int side=0;side<2;++side) for (int row:example[side]) {
            if ((row>>pivot)&1) continue;
            L.add(side, (row&ALL)|((row>>9)<<pivot));
        }
        check(L.count[0]+L.count[1]==13);
        check(L.enough(11) && !packed(L,11) && cover(L,GOAL,11));
    }
}

struct Summary {
    Mask raw=0,enough=0,hard=0;
    int total;
    int budget;
    bool plain=false;
};

static void trial(const Layout &L, Summary &s) {
    ++s.raw;
    if (!L.enough(s.budget)) return;
    ++s.enough;
    if (packed(L,s.budget)) return;
    ++s.hard;
    if (cover(L,GOAL,s.budget)) {
        std::cerr << "Feasible base, " << s.total << " rows, " << s.budget << " more:\n";
        for (int h=0;h<2;++h) {
            for (int i=0;i<L.count[h];++i) std::cerr<<L.row[h][i]<<" ";
            std::cerr<<"\n";
        }
        std::exit(2);
    }
}


// Nonincreasing component orders, then nondecreasing shape indices.
static void enumerate(Layout &L, Summary &s, int rem, int parts, int previous,
                      int previous_index, int prior_mask, int shift, int equal=255, int swaps=0) {
    if (parts==0) {
        check(rem==0 && shift==9);
        if (L.count[0]<=L.count[1]) trial(L,s);
        return;
    }
    for (int k=(rem+parts-1)/parts; k<=std::min(rem-parts+1,previous); ++k) {
        const int foreign=ALL^(((1<<(k-1))-1)<<shift);
        for (int index=(previous==k?previous_index:0);index<int(trees[k].size());++index) {
            const Tree &t=trees[k][index];
            const int target=5-t[0].size();
            if (parts==1 && L.count[0]+int(t[0].size()) > s.total/2) continue;
            // Identical isolated vertices are ordered by decreasing external
            // mask. At the first difference of still exchangeable bits,
            // the more significant bit must be the one present.
            const int high=(k==1 && previous==1 && index==previous_index)?prior_mask:512;
            int next_swaps=s.plain ? 0 : swaps|(interchangeable[k][index]<<shift);
            for (int f=foreign;;f=(f-1)&foreign) {
                if (size(f)==target && f<high && !(f & ~(f>>1) & swaps)) {
                    int old[2]={L.count[0],L.count[1]};
                    bool ok=true;
                    for (int h=0;h<2 && ok;++h) {
                        int base=h?(foreign^f):f;
                        for (int b:t[h]) {
                            int value=(b<<shift)|base;
                            if (L.used[h][value]) { ok=false;break; }
                            L.add(h,value);
                        }
                    }
                    int unchanged=equal & ~(f^(f>>1));
                    if (ok) enumerate(L,s,rem-k,parts-1,k,index,f,shift+k-1,
                                      unchanged,next_swaps & unchanged);
                    for (int h=1;h>=0;--h) while (L.count[h]>old[h]) L.pop(h);
                }
                if (f==0) break;
            }
        }
    }
}

int main(int argc,char **argv) {
    setup();
    int m=23;
    bool plain = argc==2 && std::string(argv[1])=="--plain";
    check(argc==1 || plain);
    witness();
    check(m>=18 && m<=23);
    int max_n=3*m/5;
    for (int n=10;n<=max_n;++n) {
        Layout L;
        Summary s;
        s.plain=plain;
        s.total=n;
        s.budget=m-n;
        enumerate(L,s,n,n-9,10,0,-1,0);
        std::cout<<n<<" avoid pivot, "<<s.budget<<" contain it, "<<s.raw
                 <<" cases, "<<s.enough<<" pass size bound, "<<s.hard<<" not packed, 0 covers"<<std::endl;
        check(s.raw>0);
    }
    std::cout << "One forced fixed-eight error requires at least "<<m+1<<" histories.\n";
}
