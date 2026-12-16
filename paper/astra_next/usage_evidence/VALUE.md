# When would a second example change a deployment?

The [release exercise](../demo/versions.html) illustrates a distinction that matters even for a perfect debugger. Learning the identity of the running code can be worth **zero** even though its identity is uncertain and a client's answer would be valuable.

Assume a uniform request among $K\ge 2$ releases. A runner uses the requested release with probability $q$ and each other release with probability $b=(1-q)/(K-1)$. Its version stays fixed through the session. All outputs are exact. The first output agrees with a nonempty set $C$ of $c$ releases. A second input splits $C$ into $\ell$ nonempty return classes. We may deploy any one of the $K$ releases, including a release outside $C$. A wrong deployment costs 100, the same for any pair of releases. No test or action changes the request.

## Best chance of a correct deployment

The executing release is uniform by symmetry. After the first return it is uniform on $C$. Conditional on executing release $z$, the probability of request $j$ is $b+(q-b)1[j=z]$ by Bayes' rule. For a return class $B$ of size $s$ the probability of $j$ given that class is therefore

$$
b + \frac{q-b}{s}\,1[j\in B].
$$

The best attainable accuracy $A(\ell)$ after seeing the second return is

$$
A(\ell)=
\begin{cases}
 b+(q-b)\ell/c & q\ge 1/K,\\
 1/K & q<1/K,\ c=K,\ \ell=1,\\
 b & \text{otherwise}.
\end{cases}
$$

For $q\ge b$, pick any member of each class and sum its accuracy weighted by $s/c$. For $q<b$, pick outside that class whenever possible. This gives $b$ for every proper class. Only a single class containing all $K$ leaves no such release. In that case every request retains probability $1/K$.

Deploying now has expected loss $100(1-A(1))$. Add a fee $f$ to $100(1-A(\ell))$ for a second run. A question with a guaranteed accurate answer costs only its fee $h$. Choose the least costly action, allowing ties. The gross value of the second run is $100(A(\ell)-A(1))$. For $q>1/K$ it depends only on how many classes the input creates. For $q<1/K$ even a perfect split is worthless once the first output has ruled out at least one version. For instance, with three releases and $q=0.2$ after `xml_parser`, picking the ruled-out 2.5.3 already achieves 40%. A query that reveals whether 2.6.4 or 2.8.0 ran cannot beat 40%. A perfect client answer is worth 60 points.

## Try the three actions

Start with `XMLParser` returning `xml_parser`, $q=0.4$, $f=2$ and $h=63$. In each row the eligible releases are a prefix of 2.5.3, 2.6.4, 2.8.0 and 2.8.1, each a distinct choice. Even when a probe has no hyphen, 2.8.1 remains a separate possible request in the four-release rows.

| Releases | Second input | Compatible | Classes | Act now | Second run | Ask | Best |
|---:|---|---:|---:|---:|---:|---:|---|
| 2 | `V2-a` | 1 | 1 | 40 | 42 | 63 | Act now |
| 3 | `V2-a` | 2 | 2 | 65 | 62 | 63 | Second run |
| 4 | `SomethingV2` | 3 | 2 | 73⅓ | 68⅔ | 63 | Ask |
| 4 | `V2-a` | 3 | 3 | 73⅓ | 62 | 63 | Second run |

This comparison holds the first return fixed. Changing $K$ also changes the request distribution and the runner's substitution law. Reusing the same execution differs from drawing a fresh version for each query. An unreliable client, asymmetric loss, correlated substitution or restrictions on the deployable versions require a new calculation. The behavior flags used by the browser are restricted to ASCII letters, digits, underscores and hyphens. All request and fee examples here are hypothetical.

## Two implementations

[Python](value.py) checks the formula using integer ticket counts and rational arithmetic. For each $K=2,3,4$ it covers all nonempty compatible sets, every partition of the releases and each integer percentage. There are $101(3\cdot2+7\cdot5+15\cdot15)=26{,}866$ checks, including repeated induced partitions. The [browser test](../demo/check_versions.cjs) checks the actual decision code against integer forms of the equation, including branch-specific ties. It also compares four vectors of 19,596 outputs against the [release fingerprints](README.md).

~~~sh
python3 -B -S -m paper.astra_next.usage_evidence.value
python3 -B -S -m paper.astra_next.demo.releases
node paper/astra_next/demo/check_versions.cjs
~~~
