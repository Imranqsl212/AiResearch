# One or two reads of a ten-bit history

A low history has four ones and a high history has six. All other information is fixed, as in the [history tests](../identification/README.md). The table gives the **fewest distinct histories** for which the best classifier makes errors with probability **2/5**. The minima hold for both fixed and adaptive reads. Balance means each class has probability $1/2$.

| Read budget | Class balance | Arbitrary positive probabilities | Equal probabilities |
|---|---|---:|---:|
| 1 | Optional | 4 | 5 |
| 1 | Required | 5 | 10 |
| 2 | Automatic | 8 | 10 |

## One read

Encode each low history by its four ones and each high history by its four zeros. Call this four-set a block. Reading point $i$ and predicting high on one and low on zero makes errors on exactly the blocks containing $i$. Their combined probability $d_i$ averages $4/10$ over the ten points. Thus no test can force more than $2/5$ errors, and equality requires every $d_i=2/5$. It also requires each class to have mass at least $2/5$ since a constant prediction is allowed. These conditions suffice. The only remaining one-bit rule reverses the bit and errs with probability $3/5$.

Suppose at most four distinct blocks carry mass. Their at most 16 incidences cover ten points, so some point occurs just once. Its block has mass $2/5$ and all other blocks avoid its four points. On the remaining six points, each point is omitted by mass $3/5-2/5=1/5$ of the remaining blocks. Each such block omits two points, so weighs at most $1/5$. There must be exactly three of them, all of mass $1/5$, omitting disjoint pairs.

This gives the four-history construction. Take the isolated block low and the other three high. With just four histories no subset of their masses sums to $1/2$. Splitting one of the three lighter blocks equally between its low and high orientations gives five histories and class balance. If equal numbers of distinct histories per class are also required, six suffice and are necessary by parity. Split the isolated block and one light block equally between orientations and assign the other two opposite labels.

With $n$ equally likely histories, $2n/5$ must be integral, and balance also requires even $n$. Partition the ten points into five pairs arranged in a cycle. Use the five unions of consecutive pairs, taking two low and three high. For a balanced ten-history test take both orientations of every union.

## Two reads

Suppose no fixed pair beats the error $2/5$. On any pair $i,j$, predicting from either bit alone is optimal. Wherever those predictions disagree, the low and high masses must tie. Otherwise changing one prediction just on that word improves it.

Let $l_i,h_i$ denote the low and high masses of blocks containing $i$, and $a,b$ the two class masses respectively. Sum the ties for observed words $x_i=1,x_j=0$ over all $j\ne i$. A low history with $x_i=1$ has six choices of $j$, and a high one has four. Hence

$$
6l_i=4(b-h_i).
$$

Summing over $i$ gives $24a=24b$. Thus $a=b=1/2$, and $l_i+h_i=2/5$ forces $l_i=h_i=1/5$. Within each class separately the conditional block mass through each point is therefore $2/5$. The one-read incidence bound requires at least four histories per class, or five if equiprobable.

Write $l_{ij},h_{ij}$ for the corresponding block masses through both points. The tie on 10 says $l_i-l_{ij}=h_j-h_{ij}$, so $l_{ij}=h_{ij}$. Conversely, equal class masses, $l_i=h_i=1/5$ and equal pair masses give low minus high differences $(1/10,0,0,-1/10)$ on words $(00,01,10,11)$. Each pair then has optimal error $2/5$. Both support bounds are attained by taking each block of the respective four- or five-block construction in **both** orientations, halving its mass.

An adaptive rule cannot improve on the first bit here. Any improvement on one branch could also be made with a fixed pair by choosing that branch's second point and ignoring it on the other branch. Randomizing among rules cannot lower their minimum error. Away from this optimum, adaptivity can help. On the six-history example above the best fixed pair errs with probability $3/10$ and the best two-read tree with $2/10$.

## Check the constructions

Run `python3.11 -B -S paper/astra_next/first_two/verify.py` from the repository root. The offline checker uses integer weights and minimizes loss within every answer cell for all ten single reads, 45 fixed pairs and 810 ordered two-read trees with distinct reads on each path. A rule can ignore any spare read.
