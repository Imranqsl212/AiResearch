# Invoke from the repository root. Default and full checks do not call a model.
PYTHON ?= python3
RENDER ?= $(PYTHON)
TEXFLAGS ?=
PKG = paper.astra_next
OFF = $(PYTHON) -B -S -m $(PKG)
REPLAY = $(OFF).replay
DOC = $(RENDER) -B -m $(PKG)

.PHONY: metadata check-metadata central verify full quick design tests history panel tables figures pdf check-pdf demo inspect packets check-packets exhaustive all
verify:
	$(REPLAY)
central:
	$(PYTHON) -I -B -S paper/astra_next/table_check/verify.py
	$(OFF).central.derive
full:
	$(REPLAY) --full
quick:
	$(REPLAY) --quick
design:
	$(REPLAY) --design
tests:
	$(REPLAY) --tests
exhaustive:
	$(PYTHON) -I -B -S paper/astra_next/fixed_short/certificate.py --exhaustive
	$(PYTHON) -I -B -S paper/astra_next/fixed_short_audit/classify.py < paper/astra_next/fixed_short/orbits.txt
	$(PYTHON) -I -B -S paper/astra_next/eight_audit/certificate.py --exhaustive
panel:
	$(REPLAY) --panel
history:
	$(PYTHON) -B -S -m paper.astra.replay --full
	$(MAKE) -f paper/astra/Makefile PYTHON=$(PYTHON) history
tables:
	$(OFF).article.compose --write
	$(OFF).claims --write
	$(OFF).supplement.compose --write
	$(OFF).fieldguide.sheet --write
figures:
	$(DOC).article.figures
pdf: tables figures
	$(DOC).article.build $(TEXFLAGS) --write
	$(DOC).supplement.render --write
	$(DOC).fieldguide.render --write
check-pdf:
	$(DOC).article.figures --check
	$(DOC).article.check_figure_errors
	$(DOC).article.build $(TEXFLAGS) --compare
	$(DOC).supplement.render
	$(DOC).fieldguide.render
demo:
	$(OFF).demo.examples --write
	$(OFF).demo.build --write
	$(OFF).demo.releases --write
	$(OFF).demo.clients --write
	$(OFF).demo.orders --write
	$(OFF).demo.ask --write
	$(OFF).demo.callers --write
	node paper/astra_next/demo/check_ask.cjs
	node paper/astra_next/demo/check_orders.cjs
	node paper/astra_next/demo/check_versions.cjs
	node paper/astra_next/demo/check_clients.cjs
	node paper/astra_next/demo/check.cjs --sealed
inspect:
	$(OFF).explorer.build --write
	node paper/astra_next/explorer/check.cjs
metadata:
	$(PYTHON) -I -B -S paper/astra_next/release/metadata.py --write
check-metadata:
	$(PYTHON) -I -B -S paper/astra_next/release/metadata.py --bundles
packets: metadata
	$(DOC).release.pack
	$(PYTHON) -I -B -S paper/astra_next/release/metadata.py --bundles --write
check-packets: check-metadata
	$(DOC).release.pack --verify
all: full history pdf demo packets check-packets
