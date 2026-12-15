# Selected histories revisited

[Local protocol](PROTOCOL.md) · [Original responses and probability bounds](../noise_floor/README.md) · [Independent proof from the displayed positions](../reissue_check/README.md)

The two rosters use the exact earlier one-turn inputs for a separate experiment. The bytes in draw.json come solely from a fresh study-specific random stream. Their SHA-256 digest is 966b1eaaded4e02875cba4742eccffc122abd6164e53e2862d704f818828acaf. Recorded order and digest support replay. The two rosters commit to a sampling design that can yield the same history several times. They do not certify that randomness was private or independent. Do not reuse this now-disclosed order to claim a new private draw.

From the review root, the following check the assignment and eligibility without opening new answers.

~~~sh
python3 -B -S -m paper.astra_next.reissue.design
python3 -I -B -S paper/astra_next/reissue_check/audit.py --design
python3 -B -S -m unittest paper.astra_next.reissue.test_design paper.astra_next.reissue_check.test_audit
~~~

After both rosters close, the following check the result. An initial export adds --write to the first command once. The full study replay also checks the two summaries against one another. The count of 130 draws is separate from the 11,040 original deliveries.

~~~sh
python3 -B -S -m paper.astra_next.reissue.score
python3 -I -B -S paper/astra_next/reissue_check/audit.py --sealed
~~~

Read --progress instead of a score for an incomplete delivery. No command here initiates requests or redraws samples.
