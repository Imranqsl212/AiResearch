# Invoke from the repository root with make -f paper/astra/Makefile TARGET
PYTHON ?= python3
RENDER ?= $(PYTHON)
OFF = $(PYTHON) -B -S
A = paper/astra

.PHONY: verify full quick history fixtures tables figures pdf packets all
verify:
	$(OFF) -m paper.astra.replay
full:
	$(OFF) -m paper.astra.replay --full
quick:
	$(OFF) -m unittest -q paper.astra.test_replay paper.astra.lab.test_factorial paper.astra.corpus.test_controls
	$(OFF) -m paper.astra.behavior
history:
	$(OFF) -m paper.c5.verify_feedback
	$(OFF) $(A)/history/bindings.py
	$(OFF) $(A)/history/packets.py
	$(OFF) -m unittest -q $$(cat $(A)/history/modules.txt) tests.test_astra_history
fixtures:
	$(OFF) $(A)/history/fixtures.py
	$(OFF) -m unittest -v $$(cat $(A)/history/modules.txt) tests.test_astra_history
tables:
	$(OFF) -m paper.astra.tables
figures:
	$(RENDER) -B -m paper.astra.figures
pdf: tables figures
	$(RENDER) -B -m paper.astra.render
packets: pdf
	$(RENDER) -B -m paper.astra.pack
all: full quick history packets
