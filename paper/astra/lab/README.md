# An offline lab for evidence and action

Run from the project root. Python 3.12 or 3.14 is sufficient. Do not give a model access to this directory.

```sh
python3 -B -S -m paper.astra.lab.example
python3 -B -S -m paper.astra.lab.score
python3 -B -S -m paper.astra.lab.factorial --check
```

The first command uses a stub twice on byte-identical text with two different sealed targets. Replace the callable in [example.py](example.py) with a separately authorized text-in, text-out adapter. Never pass the Row or path to a model. Grade malformed output as invalid and report coverage separately. For deployment simulations the prospective scorer models no applied edit after invalid output. The [technical pilot](pilot.md) instead counts invalid output as an unsuccessful assignment. Do not pool these endpoints.

The second command uses [the saved local ledger](attempts.jsonl) and [cached behavioral receipts](sandbox.json). The third validates the [expanded protocol](FACTORS.md) and simulated reference policies. These commands do not launch a model. To re-execute the archived file extractions in a disposable copy after checking isolation, use `python3 -B -S -m paper.astra.lab.score --isolated`. The macOS path sets a deny-all profile after driver startup and before loading the replacement, with periodic RSS checks. Only the macOS route was exercised here. The alternate Docker path needs a preinstalled image. Neither route is a certification for arbitrary code.

The trial journal has one durable started event before each send and one terminal event, keyed by trial and stage. Prompt and response hashes bind UTF-8 bytes. An unmatched start, uncertain status, duplicate completion, modified prompt or corrupt line stops recovery. Never delete a failure or reissue an ambiguous send. The frozen local client requires `--run-local`, an operator-provided Ollama loopback instance on 11684 and the exact local manifest. A completed ledger yields no new sends. To experiment elsewhere use a separate session store, new frozen plan and independently approved budget. No access to tool calls, ambient files, history or evaluator state is needed.
