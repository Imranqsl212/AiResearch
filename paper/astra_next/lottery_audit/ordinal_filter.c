// Independent coefficient filter for the two ordinal events.
// The driver ordinal_verify.py supplies a prime and a primitive 401st root.
#include <assert.h>
#include <inttypes.h>
#include <stdio.h>

typedef uint32_t U;
typedef uint64_t W;
enum { N = 401, D0 = -30, D1 = 49, WIDTH = D1 - D0 + 1 };
static const int bounds[2] = {50, 25};
static const int raw[5] = {1, 4, 5, 6, 9};
typedef U Line[WIDTH];

int index_mod(int x) {
    int r = x % N;
    return r < 0 ? r + N : r;
}

U power(U x, int e, U p) {
    U v = 1;
    for (; e; e >>= 1, x = (W)x * x % p)
        if (e & 1) v = (W)v * x % p;
    return v;
}

void evaluate(U p, U omega, int blocks) {
    // At most 80 products are added before reduction, so 64 bits suffice.
    assert(p < 400000000 && (p - 1) % N == 0);
    assert(omega != 1 && power(omega, N, p) == 1);
    assert(1 <= blocks && blocks <= 40);
    U root[N];
    root[0] = 1;
    for (int i = 1; i < N; ++i) root[i] = (W)root[i-1] * omega % p;
    Line phase[N];
    for (int b = 0; b < N; ++b)
        for (int d = D0; d <= D1; ++d)
            phase[b][d-D0] = root[index_mod(10*b*d)];

    // Choose the other S messages from the twelve unscored messages.
    // Pad with zeroes so neutral[6+k-i] is C(12,k-i) for all k and i.
    U neutral[25] = {0};
    neutral[6] = 1;
    for (int j = 1; j <= 12; ++j)
        neutral[6+j] = neutral[5+j] * (13-j) / j;

    U total[2][19] = {{0}};
    for (int h = 0; h < N; ++h) {
        // At frequencies (a,b) with h = a+b, the indicator has phase
        // omega^(-h*x + 10*b*d), where d = (x-y)/10.
        U prefix[451] = {0};
        for (int x = 0; x < 450; ++x)
            prefix[x+1] = (prefix[x] + root[index_mod(-h*x)]) % p;
        Line intervals[2] = {{0}};
        for (int q = 0; q < 2; ++q) {
            for (int d = D0; d <= D1; ++d) {
                const int lower = 10*d - bounds[q] + 1;
                const int lo = lower > 50 ? lower : 50;
                const int hi = 200 + 5*d;
                if (lo <= hi)
                    intervals[q][d-D0] = (prefix[hi+1] + p - prefix[lo]) % p;
            }
        }
        for (int b = 0; b < N; ++b) {
            U indicator[2];
            for (int q = 0; q < 2; ++q) {
                W sum = 0;
                for (int i = 0; i < WIDTH; ++i)
                    sum += (W)phase[b][i] * intervals[q][i];
                indicator[q] = sum % p;
            }
            // Start with every message at D (both scores are zero).
            // Mark each switch to S by z and the phase of its score change.
            U active[7] = {1};
            for (int i = 0; i < 6; ++i) {
                int e = i < 5 ? h*raw[i] - 10*b : -25*h + 50*b;
                U factor = root[index_mod(e)];
                for (int j = i+1; j > 0; --j)
                    active[j] = (active[j] + (W)factor*active[j-1]) % p;
            }
            for (int k = 0; k <= 18; ++k) {
                W coefficient = 0;
                for (int i = 0; i <= 6; ++i)
                    coefficient += (W)active[i] * neutral[6+k-i];
                const U v = power(coefficient % p, blocks, p);
                for (int q = 0; q < 2; ++q)
                    total[q][k] = (total[q][k] + (W)indicator[q]*v) % p;
            }
        }
    }
    const U inverse = power(N*N, p-2, p);
    printf("%" PRIu32, p);
    for (int q = 0; q < 2; ++q)
        for (int k = 0; k <= 18; ++k)
            printf(" %" PRIu64, (W)total[q][k] * inverse % p);
    putchar('\n');
}

int main(void) {
    U prime, root;
    int blocks;
    while (scanf("%" SCNu32 " %" SCNu32 " %d", &prime, &root, &blocks) == 3)
        evaluate(prime, root, blocks);
    return 0;
}
