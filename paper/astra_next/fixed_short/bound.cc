// Exclude the indicated class sizes by enumerating the smaller family.
// A low block gives its four ones. A high block gives its four zeros.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <numeric>
#include <string>
#include <unordered_set>
#include <vector>

namespace {
using Word = std::uint64_t;
constexpr int full = 1023;
constexpr int blocks = 210;
constexpr int max_targets = 252;
constexpr int max_low = 8;
std::vector<int> fours;
std::array<int, max_low> low;
bool plain = false;

struct Mask {
    Word w[4]{};

    void add(int i) { w[i / 64] |= Word(1) << (i % 64); }

    void merge(const Mask& x) {
        for (int i = 0; i < 4; ++i) w[i] |= x.w[i];
    }

    void remove(const Mask& x) {
        for (int i = 0; i < 4; ++i) w[i] &= ~x.w[i];
    }

    bool empty() const { return !(w[0] | w[1] | w[2] | w[3]); }

    template<class F>
    void each(F visit) const {
        for (int i = 0; i < 4; ++i)
            for (Word x = w[i]; x; x &= x - 1)
                visit(64 * i + __builtin_ctzll(x));
    }
};

struct Cover {
    int n = 0;
    Mask all, supersets[1024], hits[1024], together[max_targets];
    int count[max_targets]{}, choices[max_targets][blocks];
    Word visits = 0;

    void init(int d) {
        for (int t = 0; t <= full; ++t) {
            if (__builtin_popcount(t) != 10 - d) continue;
            all.add(n);
            for (int z = t; z; z = (z - 1) & t) supersets[z].add(n);
            ++n;
        }
    }

    bool search(Mask left, int budget) {
        ++visits;
        if (left.empty()) return true;
        if (!budget) return false;

        // Each chosen target in the packing needs a separate high block.
        Mask pool = left;
        int pivot = -1, packed = 0;
        while (!pool.empty()) {
            if (++packed > budget) return false;
            int best = -1;
            pool.each([&](int t) {
                if (best == -1 || count[t] < count[best]) best = t;
            });
            if (!count[best]) return false;
            if (pivot == -1) pivot = best;
            pool.remove(together[best]);
        }

        for (int j = 0; j < count[pivot]; ++j) {
            int h = choices[pivot][j];
            Mask rest = left;
            rest.remove(hits[h]);
            if (search(rest, budget - 1)) return true;
        }
        return false;
    }

    bool possible(int a, int b) {
        std::fill(count, count + n, 0);
        std::fill(together, together + n, Mask{});
        for (int h : fours) {
            Mask m;
            for (int j = 0; j < a; ++j)
                m.merge(supersets[full ^ low[j] ^ h]);
            hits[h] = m;
            m.each([&](int t) {
                choices[t][count[t]++] = h;
                together[t].merge(m);
            });
        }
        return search(all, b);
    }
};

Cover solver[8];
// Entry [d][a] is the number of high blocks to exclude. Zero skips a test.
constexpr int budgets[8][8] = {
    {}, {}, {}, {}, {},
    {0, 8, 7, 0, 5},
    {0, 11, 10, 9, 8, 6},
    {0, 15, 14, 13, 12, 11, 10, 9}
};
Word bases[8], calls[8][8];
std::vector<int> additions[512];
int score[max_low], weight[1024][1024];
bool present[1024];
std::unordered_set<Word> seen[6];

// Check the total number of labeled families represented, with exact integers.
// The scale is the product of lcm(1,...,j) for j from 1 through 7.
constexpr Word scale = 1 * 2 * 6 * 12 * 60 * 60 * 420;
__uint128_t represented[8];
int column_orders[512];

// Up to five rows, the sorted columns fit into 50 bits.
// Minimize this encoding over every row order.
bool fresh(int a, int& divisor) {
    std::array<int, 5> order;
    std::iota(order.begin(), order.end(), 0);
    Word least = ~Word(0);
    do {
        std::array<int, 10> columns{};
        for (int i = 0; i < a; ++i)
            for (int j = 0; j < 10; ++j)
                columns[j] |= ((low[order[i]] >> j) & 1) << i;
        std::sort(columns.begin(), columns.end());
        Word key = 0;
        for (int x : columns) key = (key << a) | x;
        if (key < least) {
            least = key;
            divisor = 0;
        }
        if (key == least) ++divisor;
    } while (std::next_permutation(order.begin(), order.begin() + a));
    return seen[a].insert(least).second;
}

void explore(int a, int same, int divisor) {
    if (!plain && a >= 2 && a <= 5 && !fresh(a, divisor)) return;
    if (scale % divisor) std::exit(3);
    represented[a] += (scale / divisor) * column_orders[same];
    ++bases[a];
    for (int d = 5; d <= 7; ++d) {
        int b = budgets[d][a];
        if (!b) continue;
        auto& test = solver[d];
        test.visits = 0;
        if (test.possible(a, b)) {
            std::cerr << "Unexpected cover at " << d << " reads for "
                      << a << " low and " << b << " high blocks\n";
            std::exit(1);
        }
        calls[d][a] += test.visits;
    }
    if (a == 7) return;
    for (int u : additions[same]) {
        if (present[u]) continue;
        // Only add a minimum-score row of the enlarged family. Allow ties.
        int s = 0;
        for (int i = 0; i < a; ++i) s += weight[u][low[i]];
        bool keep = true;
        int ties = 1;
        for (int i = 0; i < a; ++i) {
            int other = score[i] + weight[u][low[i]];
            if (other < s) keep = false;
            if (other == s) ++ties;
        }
        if (!keep) continue;
        present[u] = true;
        low[a] = u;
        score[a] = s;
        for (int i = 0; i < a; ++i) score[i] += weight[u][low[i]];
        explore(a + 1, same & ~(u ^ (u >> 1)), divisor * ties);
        for (int i = 0; i < a; ++i) score[i] -= weight[u][low[i]];
        present[u] = false;
    }
}
} // namespace

int main(int argc, char** argv) {
    for (int x = 0; x <= full; ++x)
        if (__builtin_popcount(x) == 4) fours.push_back(x);
    for (int d = 5; d <= 7; ++d) solver[d].init(d);
    if (argc == 2 && std::string(argv[1]) == "--controls") {
        // Feed the independently checked witness families to the cover search.
        int d, a, b;
        while (std::cin >> d >> a >> b) {
            if (d < 5 || d > 7 || a < 1 || a > max_low || b < 1 || b > 8) return 2;
            for (int i = 0; i < a; ++i)
                if (!(std::cin >> low[i]) || low[i] < 0 || low[i] > full ||
                    __builtin_popcount(low[i]) != 4) return 2;
            if (!solver[d].possible(a, b)) return 1;
            std::cout << d << ' ' << a << ' ' << b << '\n';
        }
        return 0;
    }
    plain = argc == 2 && std::string(argv[1]) == "--plain";
    if (argc != 1 && !plain) return 2;
    for (int u : fours) {
        for (int v : fours) weight[u][v] = 1 << (3 * __builtin_popcount(u & v));
        // A new row cannot have 0 then 1 at adjacent identical columns.
        for (int same = 0; same < 512; ++same)
            if (!(same & ~u & (u >> 1))) additions[same].push_back(u);
    }
    for (int same = 0; same < 512; ++same) {
        int repeat = 1, run = 1;
        for (int i = 0; i < 9; ++i) {
            if (same & (1 << i)) repeat *= ++run;
            else run = 1;
        }
        column_orders[same] = 3628800 / repeat; // 10! divided by run factorials
    }
    explore(0, 511, 1);
    Word expected = 1;
    for (int a = 0; a <= 7; ++a) {
        if (represented[a] != __uint128_t(scale) * expected) {
            std::cerr << "Wrong labeled family count at size " << a << '\n';
            return 3;
        }
        expected = expected * (blocks - a) / (a + 1);
    }
    std::cout << "reads low high families search_calls\n";
    for (int d = 5; d <= 7; ++d)
        for (int a = 1; a <= 7; ++a)
            if (budgets[d][a])
                std::cout << d << ' ' << a << ' ' << budgets[d][a] << ' '
                          << bases[a] << ' ' << calls[d][a] << '\n';
}
