# What a truthful example can settle

This is a comparison with prior results, without a priority claim. Assume two known deterministic versions, equally likely client targets $T$, and a producer $P$ with $\Pr(P=i\mid T=i)=q$ for each $i$. The initial displayed input is selected independently of both variables. The display faithfully reports $f_P(x)$. Loss is one for choosing the wrong target and zero otherwise.

## Which question does each observation answer?

* **Do the versions differ here?** [DeMillo, Lipton and Sayward, April 1978, p. 36](https://www.inf.pucrs.br/~zorzo/cs/demillo-mutants.pdf#page=3) distinguish inadequate tests from equivalent mutants. [Voas, August 1992, abstract](https://doi.org/10.1109/32.153381) separates execution, state infection and propagation. [Taneja and Xie, ASE, September 2008, §I](https://taoxiease.github.io/publications/ase08-diffgen.pdf#page=1) explain why executing a changed statement can leave observed behavior unchanged. A state difference must reach an observation. Their comparisons include receiver state. Here only displayed returns count, so a probe is diagnostic exactly when $f_0(x)\ne f_1(x)$.
* **Who produced this example?** [Wagner et al., 11 March 2022, Fig. 2a–b](https://www.nature.com/articles/s41597-022-01163-2.pdf#page=5) show how DataLad records a process in a commit and re-executes it using its identifier. In our model an authenticated revision identifying $P$ and a diagnostic rerun of that same producer reveal the same bit. Merely executing both candidates establishes their disagreement while leaving the historical producer unknown.
* **Which behavior does the client want?** [Jha et al., ICSE, May 2010, §§4.3–4.4](https://www.microsoft.com/en-us/research/wp-content/uploads/2016/12/icse10_synthesis.pdf#page=5) find an input separating candidates consistent with prior examples and query an oracle for its intended output. [Xin and Reiss, ISSTA, July 2017, §1](https://cs.brown.edu/people/qxin/papers/testgen_issta17.pdf#page=1) use a separate correctness oracle to judge behavioral differences exposed by generated tests. That distinction matters whenever the producer can disagree with the client.

A shared return leaves target risk $1/2$. Knowing $P$ gives risk $e=\min(q,1-q)$, a gain of $|q-1/2|$ against guessing. With a perfect client answer available at price $a\ge0$, the best terminal losses are $L_0=\min(1/2,a)$ before and $L_1=\min(e,a)$ after producer identification, by the [Bayes reject rule given by Bartlett and Wegkamp, August 2008, p. 1824, Eq. (2) and following text](https://www.jmlr.org/papers/volume9/bartlett08a/bartlett08a.pdf#page=2). Thus the relevant reward is $B=L_0-L_1$ when the question stays available.

## Paying for probes

If we can choose a known diagnostic input, one rerun suffices. For blind search let $N$ remaining inputs contain $D>0$ diagnostic ones in uniform random order. Pay $c\ge0$ per probe. Assume misses convey no information beyond their count. Let $H$ be the position of the first hit. A deterministic policy needs only a cutoff $t$ on the string of misses. Randomization averages cutoff values. Expected gain over stopping now is

$$
G_t=B\Pr(H\le t)-c\,\mathbb E[\min(H,t)],\qquad
G_{t+1}-G_t=\Pr(H>t)\left(\frac{BD}{N-t}-c\right).
$$

For known $D$ the increment can change sign only from negative to positive over $0\le t\le N-D$. Hence either stopping now or probing until success is optimal. The latter costs $c(N+1)/(D+1)$ in expectation and is worthwhile if that cost is at most $B$. With $D=0$ stop immediately.

* The exact mean already appears in random testing. See [Chen, Huang and Zhou, JISE 27 (2011) text, §4.1, p. 1462](https://www.researchgate.net/publication/225561883_Adaptive_Random_Testing_Through_Iterative_Partitioning) and [O’Neill, 25 August 2025, Theorem 2](https://link.springer.com/article/10.1007/s44199-025-00125-y) with minimum rank one and sample size $D$. The first link hosts the 2011 journal article under a 2006 conference listing.
* The objective is the [single-job profit problem of Scully, Harchol-Balter and Scheller-Wolf, 2018 preprint, Definition 3.1 and Proposition 3.6](https://ziv.codes/scully_optimal_2018/scully_optimal_2018.pdf#page=7) with reward $B/c$ and unit time cost when $c>0$. [Aalto and Scully, 7 April 2022, §2, Lemma 2](https://link.springer.com/article/10.1007/s11134-022-09760-z) give the reciprocal-mean Gittins index under decreasing mean residual lifetime. Here the conditional mean wait after $t$ misses is $(N-t+1)/(D+1)$. The increment argument verifies the discrete case directly.

**Hidden counts can favor a strict cutoff.** If $D$ is unknown, replace $D$ in the increment by $\mathbb E[D\mid H>t]$. The resulting conditional hit probability can fall. Suppose $N=4$ and $D$ is equally likely to be one or four, independently of target and producer. Take $B>0$ and $c=3B/5$. One probe gains $(5/8-3/5)B=B/40$. A miss implies one hit among three, with mean remaining cost $2c>B$, so stopping then is optimal. Committing to success gains $B-7c/4=-B/20$. When a prior predates a randomly drawn shared example, first condition it on that miss.
