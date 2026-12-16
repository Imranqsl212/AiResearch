// Independent finite check. All masks here are projections of actual binary words.
// The high words are not stored as sets of zero positions.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>

namespace {
using Bits = std::uint64_t;
using std::vector;
using Matrix = vector<int>;
using Vertices = std::array<int, 10>;
constexpr Bits everything = (Bits(1) << 36) - 1;
constexpr int points = 511;
void verify(bool a) { if (!a) { std::fputs("check failed\n", stderr); std::abort(); } }
int weight(Bits x) { return __builtin_popcountll(x); }
int first(Bits x) { return __builtin_ctzll(x); }
Bits bit(int i) { return Bits(1) << i; }

// A colored tree is a binary matrix with low rows and high columns.
// Compare all column permutations after sorting the rows.
bool canonical(const Matrix &rows, int b) {
    vector<int> image;
    for (int j = 0; j < b; ++j) image.push_back(1 << j);
    Matrix q(rows);
    do {
        for (int i = 0; i < int(rows.size()); ++i) {
            q[i] = 0;
            for (int j = 0; j < b; ++j)
                if (rows[i] & (1 << j)) q[i] |= image[j];
        }
        std::sort(q.begin(), q.end());
        if (q < rows) return false;
    } while (std::next_permutation(image.begin(), image.end()));
    return true;
}

int flood(const Vertices &neighbors, int seed) {
    int more = 1 << seed, seen = 0;
    while (more) {
        int v = first(more);
        seen |= 1 << v;
        more = (more | neighbors[v]) & ~seen;
    }
    return seen;
}

struct Component {
    int a, b;               // low and high vertex counts
    Vertices coordinates;   // words restricted to this tree's labels
    int size() const { return a + b; }
};
vector<Component> shapes;

// Generate row-sorted incidence matrices with a+b-1 entries equal to one.
void matrices(int a, int b, Matrix &rows, int entries) {
    int missing = a - int(rows.size());
    if (entries < missing || entries > b * missing) return;
    if (missing) {
        for (int r = rows.empty() ? 1 : rows.back(); r < (1 << b); ++r) {
            rows.push_back(r);
            matrices(a,b,rows,entries-weight(r));
            rows.pop_back();
        }
        return;
    }
    Vertices neighbors{};
    for (int x=0; x<a; ++x) {
        neighbors[x] = rows[x] << a;
        for (int y=a; y<a+b; ++y)
            if (neighbors[x] & (1 << y)) neighbors[y] |= 1 << x;
    }
    if (weight(flood(neighbors,0)) != a+b || !canonical(rows,b)) return;

    // Deleting an edge produces two components. Its bit is one exactly on
    // the component containing the high endpoint. Every other bit is unchanged.
    Component c{a,b,{}};
    int id = 0;
    for (int x=0; x<a; ++x) for (int y=a; y<a+b; ++y) {
        if (!(neighbors[x] & (1 << y))) continue;
        auto cut = neighbors;
        cut[x] ^= 1 << y;
        cut[y] ^= 1 << x;
        int ones = flood(cut,y);
        verify(!(ones & (1<<x)));
        for (int v=0; v<a+b; ++v)
            if (ones & (1<<v)) c.coordinates[v] |= 1 << id;
        ++id;
    }
    verify(id == a+b-1);
    for (int v=0; v<a+b; ++v)
        verify(weight(c.coordinates[v]) == a - (v<a));
    shapes.push_back(c);
}

void all_shapes() {
    Matrix rows;
    for (int n=10; n>1; --n) {
        for (int a=1; a<=5; ++a) if (n-a>=1 && n-a<=5)
            matrices(a,n-a,rows,n-1);
    }
    shapes.push_back({1,0,{}});
    shapes.push_back({0,1,{}});
    std::printf("Component shapes by size");
    for (int n=1; n<=10; ++n) {
        int count = 0;
        for (auto &c:shapes) count += c.size() == n;
        std::printf(" %d",count);
    }
    std::puts("");
}

// A base word has weight four or five. The other possible words have
// weights three and six. A collision on omitting an ordinary pair occurs
// exactly at Hamming distance two, with opposite full-word labels.
struct Incidence { int pair, word; };
std::array<Incidence,10> choices[512];

void incidence() {
    int diff[512]{}, e=0;
    for (int x=0; x<9; ++x) for (int y=x+1; y<9; ++y)
        diff[(1<<x)|(1<<y)] = e++;
    verify(e==36);
    for (int u=0; u<=points; ++u) {
        if (weight(u)!=4 && weight(u)!=5) continue;
        int n=0;
        for (int w=0; w<=points; ++w) {
            if (weight(w)!=(weight(u)==4 ? 6 : 3) || weight(w^u)!=2) continue;
            verify(n<10);
            choices[u][n++] = {diff[w^u],w};
        }
        verify(n==10);
    }
}

struct List {
    int n=0;
    int v[13]{};
};
struct State {
    bool has[512]{};
    Bits sets[512]{};
    List support[36];

    void add(int u) {
        verify(!has[u]);
        has[u]=true;
        for (auto x:choices[u]) {
            verify(!(sets[x.word] & bit(x.pair)));
            sets[x.word] |= bit(x.pair);
            auto &s = support[x.pair];
            verify(s.n<13);
            s.v[s.n++] = x.word;
        }
    }
    void undo(int u) {
        verify(has[u]);
        has[u]=false;
        for (auto x:choices[u]) {
            verify(sets[x.word] & bit(x.pair));
            sets[x.word] &= ~bit(x.pair);
            auto &s = support[x.pair];
            verify(s.n>0 && s.v[s.n-1]==x.word);
            --s.n;
        }
    }
    // Closed neighborhood of possible co-coverage.
    Bits near(int i) const {
        Bits ans=bit(i);
        const List &s = support[i];
        for (int j=0; j<s.n; ++j) ans |= sets[s.v[j]];
        return ans;
    }
};

bool greedy(const State &s,int ask) {
    Bits left = everything;
    while (left) {
        if (--ask==0) return true;
        left &= ~s.near(first(left));
    }
    return false;
}

// Find an independent set of 'ask' labels among 'unseen'. Branch on including
// a minimum-degree vertex or excluding it. There is no capacity bound.
struct CoCoverage {
    Bits closed[36];
    explicit CoCoverage(const State &s) {
        for (int e=0;e<36;++e) closed[e]=s.near(e);
    }
    Bits independent(Bits unseen,int ask) const {
        if (weight(unseen)<ask) return 0;
        if (ask==1) return bit(first(unseen));
        int candidate=-1, best=37;
        for (Bits x=unseen;x;x&=x-1) {
            int v=first(x), deg=weight(closed[v]&unseen);
            if (deg<best) { candidate=v; best=deg; }
        }
        // A lone vertex can always be included. If it has one neighbor,
        // exchanging that neighbor for this vertex cannot reduce the size.
        Bits rest=independent(unseen & ~closed[candidate],ask-1);
        if (rest) return rest | bit(candidate);
        return best>2 ? independent(unseen & ~bit(candidate),ask) : 0;
    }
};

// Exact cover fallback. In a cover of 'left' a mask covering a selected
// pair can always be replaced by an inclusion-maximal such mask.
bool possible(const State &s, Bits left, int d) {
    if (!left) return true;
    if (!d) return false;
    int best=14;
    Bits options[13]{};
    for (Bits x=left;x;x&=x-1) {
        const List &pool=s.support[first(x)];
        Bits candidates[13];
        int n=0;
        for (int j=0;j<pool.n;++j) {
            Bits a=s.sets[pool.v[j]]&left;
            if (a==left) return true;
            bool skip=false;
            for (int k=0;k<n;++k) if (!(a & ~candidates[k])) { skip=true; break; }
            if (skip) continue;
            for (int k=0;k<n;) {
                if (!(candidates[k] & ~a)) candidates[k]=candidates[--n];
                else ++k;
            }
            candidates[n++]=a;
        }
        if (n==0) return false;
        if (n<best) {
            best=n;
            std::copy_n(candidates,n,options);
        }
    }
    if (d==1) return false;
    for (int j=0;j<best;++j)
        if (possible(s,left & ~options[j],d-1)) return true;
    return false;
}

struct Layout {
    int n;
    vector<Vertices> assignments;
};
struct Statistics {
    long long total=0, packed=0, searched=0;
};
struct Counter {
    State s;
    vector<int> forest;
    Statistics stats;
    int extras;

    void examine() {
        ++stats.total;
        if (greedy(s,extras+1)) return;
        ++stats.packed;
        if (Bits certificate=CoCoverage(s).independent(everything,extras+1)) {
            verify(weight(certificate)==extras+1);
            for (Bits labels:s.sets) verify(weight(labels & certificate)<=1);
            return;
        }
        ++stats.searched;
        std::printf("base");
        for (int w=0; w<=points; ++w) if (s.has[w]) std::printf(" %d",w);
        std::puts("");
        if (possible(s,everything,extras)) {
            std::fputs("Unexpected base words",stderr);
            for (int w=0; w<=points; ++w) if (s.has[w]) std::fprintf(stderr," %d",w);
            std::fputs("\n",stderr);
            std::abort();
        }
    }

    // Keep distinct words. For identical isolates, one increasing ordering
    // of their assigned words is enough. Other repeated shapes are unrestricted.
    void fill(const vector<Layout> &parts, int k, int begin) {
        auto &p=parts[k];
        for (int i=begin; i<int(p.assignments.size()); ++i) {
            const auto &words=p.assignments[i];
            int j=0;
            for (; j<p.n && !s.has[words[j]]; ++j) s.add(words[j]);
            if (j==p.n) {
                if (k+1==int(parts.size())) examine();
                else fill(parts,k+1,(p.n==1 && forest[k]==forest[k+1]) ? i+1 : 0);
            }
            while (j) s.undo(words[--j]);
        }
    }

    void label() {
        vector<Layout> parts;
        int offset=0;
        for (int index:forest) {
            auto &c=shapes[index];
            Layout p{c.size(),{}};
            int internal=((1<<(p.n-1))-1) << offset;
            for (int extra=0; extra<=points; ++extra) {
                if ((extra&internal) || weight(extra)!=5-c.a) continue;
                Vertices words{};
                for (int i=0; i<p.n; ++i) {
                    int w=(c.coordinates[i]<<offset)|extra;
                    verify(weight(w)==4+(i>=c.a));
                    words[i]=w;
                }
                p.assignments.push_back(words);
            }
            verify(!p.assignments.empty());
            parts.push_back(p);
            offset+=p.n-1;
        }
        verify(offset==9);
        fill(parts,0,0);
    }

    // Enumerate nondecreasing tree index lists with exactly nine edges.
    void combine(int start,int components,int edges,int low_minus_high) {
        if (!components) {
            if (!edges && low_minus_high<=0) label();
            return;
        }
        for (int i=start;i<int(shapes.size());++i) {
            auto &c=shapes[i];
            int m=c.size()-1;
            if (m*components<edges) break;
            if (m>edges) continue;
            forest.push_back(i);
            combine(i,components-1,edges-m,low_minus_high+c.a-c.b);
            forest.pop_back();
        }
    }
};

void controls() {
    int projections[24]{};
    for (auto &v:projections) {
        verify(std::scanf("%d",&v)==1 && v>=0 && v<1024);
        verify(weight(v)==4 || weight(v)==6);
    }
    // The input is the published 24-row construction. Both chosen pivots
    // lead to thirteen base words and a cover by eleven additional words.
    for (int pivot: {3,4}) {
        State s;
        vector<int> added;
        for (int x:projections) {
            int u = (x & ((1<<pivot)-1)) | ((x>>(pivot+1))<<pivot);
            if (weight(u)==4 || weight(u)==5) {
                verify(!s.has[u]);
                s.add(u);
            } else added.push_back(u);
        }
        verify(added.size()==11);
        Bits labels=0;
        for (int u:added) labels |= s.sets[u];
        verify(labels==everything && !greedy(s,12));
        verify(!CoCoverage(s).independent(everything,12));
        verify(possible(s,everything,11));
    }
    std::puts("Both positive controls passed.");
}
}  // namespace

int main(int argc, char **argv) {
    verify(argc==2);
    int last=std::atoi(argv[1]);
    verify(last>=10 && last<=13);
    all_shapes();
    incidence();
    controls();
    std::puts("base_size  bases  beyond_greedy  beyond_independent");
    for (int n=10; n<=last; ++n) {
        Counter run;
        run.extras=23-n;
        run.combine(0,n-9,9,0);
        auto g=run.stats;
        std::printf("%d %lld %lld %lld\n",n,g.total,g.packed,g.searched);
        std::fflush(stdout);
        constexpr long long plain[] = {65,13194,3859714,369368966};
        verify(g.total==plain[n-10]);
    }
    std::puts(last==13 ? "No cover on 23 histories." : "Partial check only.");
}
