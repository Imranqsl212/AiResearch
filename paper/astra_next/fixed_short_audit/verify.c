/* Independent finite check for ten-bit rows of weights four and six. */
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define CHECK(test) do { if (!(test)) { \
    fprintf(stderr, "Failed line %d, %s\n", __LINE__, #test); exit(1); \
} } while (0)

enum { FULL = 1023, N = 210, MAXP = 252, FACT = 3628800 };
static int low[N], high[N], row[8], index_of[1024];
static const int total[3] = {9, 12, 16};
static int families[9], extendible[3][9];
static bool all;

/* A set contains indices of actual weight-six words. */
typedef struct { uint64_t w[4]; } Set;
static Set join(Set a, Set b) {
    for (int i = 0; i < 4; ++i) a.w[i] |= b.w[i];
    return a;
}
static Set meet(Set a, Set b) {
    for (int i = 0; i < 4; ++i) a.w[i] &= b.w[i];
    return a;
}
static Set diff(Set a, Set b) {
    for (int i = 0; i < 4; ++i) a.w[i] &= ~b.w[i];
    return a;
}
static bool empty(Set a) { return !(a.w[0] | a.w[1] | a.w[2] | a.w[3]); }
static int size(Set a) {
    return __builtin_popcountll(a.w[0]) + __builtin_popcountll(a.w[1])
         + __builtin_popcountll(a.w[2]) + __builtin_popcountll(a.w[3]);
}
static int pc(int n) { return __builtin_popcount(n); }

/* t indexes the three read budgets 5, 6 and 7. */
static Set match[3][N][MAXP];
static int projections[3];
static void prepare(void) {
    int a = 0, b = 0;
    for (int w = 0; w <= FULL; ++w) {
        if (pc(w) == 4) { index_of[w] = a; low[a++] = w; }
        if (pc(w) == 6) high[b++] = w;
    }
    CHECK(a == N && b == N);
    for (int p = 0; p <= FULL; ++p) {
        int t = pc(p) - 5;
        if (t < 0 || t > 2) continue;
        int q = projections[t]++;
        for (int i = 0; i < N; ++i)
            for (int h = 0; h < N; ++h)
                if ((p & low[i]) == (p & high[h]))
                    match[t][i][q].w[h / 64] |= UINT64_C(1) << (h % 64);
    }
    CHECK(projections[0] == 252 && projections[1] == 210 && projections[2] == 120);
}

/* One high word must be chosen from each disjoint domain. */
static Set domain[15], pending[MAXP];
static int limit, count, chosen;
static bool assign(int i, int k) {
    for (; i < count; ++i) {
        Set c = pending[i];
        int j = 0;
        while (j < k && !empty(diff(domain[j], c))) ++j;
        if (j < k) continue;  /* Every choice in this domain works. */
        for (j = 0; j < k; ++j) {
            Set old = domain[j], in = meet(old, c);
            if (empty(in)) continue;
            domain[j] = in;
            if (assign(i + 1, k)) return true;
            domain[j] = diff(old, c);
            if (assign(i, k)) return true;
            domain[j] = old;
            return false;
        }
        if (k == limit) return false;
        domain[k++] = c;
    }
    chosen = k;
    return true;
}

static bool extends(int t, int a, int b) {
    /* Bucket the sets of matching high words by size. Index 0 ends a list. */
    int head[N + 1] = {0}, next[MAXP + 1], largest = 0;
    Set options[MAXP + 1];
    for (int i = 1; i <= projections[t]; ++i) {
        Set c = {{0}};
        for (int j = 0; j < a; ++j) c = join(c, match[t][index_of[row[j]]][i - 1]);
        int s = size(c);
        if (s == 0) return false;
        options[i] = c;
        next[i] = head[s];
        head[s] = i;
        if (s > largest) largest = s;
    }
    Set used = {{0}};
    int k = 0;
    limit = b;
    count = 0;
    for (int s = 1; s <= largest; ++s) {
        for (int i = head[s]; i; i = next[i]) {
            Set c = options[i];
            if (empty(meet(c, used))) {
                if (k == b) return false;
                domain[k++] = c;
                used = join(used, c);
            } else pending[count++] = c;
        }
    }
    return assign(0, k);
}

/* Materialize a solution and check every projection again without the table. */
static void witness(int t, int a, int b) {
    int h[15];
    for (int i = 0; i < chosen; ++i) {
        int j = 0;
        while (j < N && !(domain[i].w[j / 64] >> (j % 64) & 1)) ++j;
        CHECK(j < N);
        h[i] = high[j];
        for (int r = 0; r < i; ++r) CHECK(h[i] != h[r]);
    }
    for (int p = 0; p <= FULL; ++p) if (pc(p) == t + 5) {
        bool collision = false;
        for (int i = 0; i < a; ++i)
            for (int j = 0; j < chosen; ++j)
                if (!(p & (row[i] ^ h[j]))) collision = true;
        CHECK(collision);
    }
    if (all || !extendible[t][a] || chosen != b) {
        printf("reads %d   low", t + 5);
        for (int i = 0; i < a; ++i) printf(" %d", row[i]);
        printf("   high");
        for (int i = 0; i < chosen; ++i) printf(" %d", h[i]);
        puts("");
    }
    CHECK(chosen == b);
}

static void test(int a) {
    ++families[a];
    for (int t = 0; t < 3; ++t) {
        if (2 * a > total[t] + 1) continue;
        int b = total[t] - a;
        if (b < a) b = a;  /* First balanced size above the odd total. */
        if (!all && a == b && extendible[t][a]) continue;
        if (!extends(t, a, b)) continue;
        witness(t, a, b);
        ++extendible[t][a];
        if (a < b) CHECK(!extends(t, a, b - 1));
    }
}

/* Cells of equivalent input positions, in decreasing significance order. */
typedef struct { int n, mask[10]; } Cells;
static const Cells initial = {1, {FULL}};
static Cells split(Cells c, int x) {
    Cells r = {0};
    for (int i = 0; i < c.n; ++i) {
        int m = c.mask[i];
        if (m & ~x) r.mask[r.n++] = m & ~x;
        if (m & x)  r.mask[r.n++] = m & x;
    }
    return r;
}
static int least(Cells c, int x) {
    int y = 0;
    for (int i = 0; i < c.n; ++i) {
        int m = c.mask[i];
        y = (y << pc(m)) | ((1 << pc(m & x)) - 1);
    }
    return y;
}
static bool canonical(int i, int remaining, Cells c) {
    for (int r = remaining; r; r &= r - 1) {
        int x = row[__builtin_ctz(r)], y = least(c, x);
        if (y < row[i]) return false;
        if (y == row[i] && (remaining & (remaining - 1))
            && !canonical(i + 1, remaining ^ (r & -r), split(c, x))) return false;
    }
    return true;
}
static void generate(int n, int start, Cells c) {
    for (int j = start; j < N; ++j) {
        if (n == 7 && !all && extendible[2][8]) return;
        int x = row[n] = low[j];
        if (least(c, x) != x || !canonical(0, (2 << n) - 1, initial)) continue;
        test(n + 1);
        if (n < 7) generate(n + 1, j + 1, split(c, x));
    }
}

/* Burnside's lemma supplies a separate orbit count for every low size. */
static int perm[10], multiplicity[11];
static uint64_t fixed[9];
static void burnside(int n, int min_length, int divisor) {
    if (n < 10) {
        for (int len = min_length; n + len <= 10; ++len) {
            for (int i = 0; i < len; ++i) perm[n + i] = n + (i + 1) % len;
            ++multiplicity[len];
            burnside(n + len, len, divisor * len * multiplicity[len]);
            --multiplicity[len];
        }
        return;
    }
    bool seen[1024] = {0};
    uint64_t f[9] = {1};
    for (int i = 0; i < N; ++i) if (!seen[low[i]]) {
        int x = low[i], len = 0;
        do {
            seen[x] = true;
            ++len;
            int y = 0;
            for (int j = 0; j < 10; ++j) if (x & (1 << j)) y |= 1 << perm[j];
            x = y;
        } while (x != low[i]);
        for (int a = 8; a >= len; --a) f[a] += f[a - len];
    }
    CHECK(FACT % divisor == 0);
    uint64_t weight = FACT / divisor;
    for (int a = 0; a <= 8; ++a) {
        CHECK(f[a] <= (UINT64_MAX - fixed[a]) / weight);
        fixed[a] += weight * f[a];
    }
}

int main(int argc, char **argv) {
    all = argc == 2 && !strcmp(argv[1], "--all");
    CHECK(argc == 1 || all);
    prepare();
    burnside(0, 1, 1);
    generate(0, 0, initial);
    CHECK(fixed[0] == FACT);
    const int expected[3][9] = {
        {0, 0, 0, 3, 0, 471},
        {0, 0, 0, 0, 0, 3, 56},
        {0, 0, 0, 0, 0, 0, 0, 0, 4}
    };
    puts("size   low orbits   extendible at 5, 6, 7 reads (* stops at first)");
    for (int a = 1; a <= 8; ++a) {
        if (a <= 7 || all) CHECK(fixed[a] == (uint64_t)FACT * families[a]);
        printf("%4d   %10d%s ", a, families[a], a == 8 && !all ? "*" : " ");
        for (int t = 0; t < 3; ++t) {
            if (2 * a > total[t] + 1) { printf("   - "); continue; }
            bool partial = !all && 2 * a >= total[t];
            printf("%4d%s", extendible[t][a], partial ? "*" : " ");
            CHECK(extendible[t][a] == (partial ? 1 : expected[t][a]));
        }
        puts("");
    }
    puts("Minimum totals 9 12 16. Balanced minima 10 12 16.");
}
