# Short announcement for author review

Can a coding assistant tell whether a trace shows what a client wants or what just went wrong?

Across 60 Python packages, Qwen3 4B with letter replies followed all four direct orders at 50 installations. It made all four optimal inferences at none. In 107 of 120 pairs, the model repeated its answer when the preferred file changed.

Our [research draft](../output/article.pdf) examines one interface selected after collection. A [MessagePack example](../witness/README.md) shows how a passing test can hide the difference between two files. The [offline exercise](../demo/index.html) lets you decide when to keep, switch or ask. The [reproduction kit](../output/study.zip) works without a model or an account.
