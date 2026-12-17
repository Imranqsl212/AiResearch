# Run from the checkout root. All targets are serial. None queries a model.
# A reader with an extracted research ZIP can use the Python commands in its README.
.NOTPARALLEL:
PYTHON ?= python3.11
RENDER ?= $(PYTHON)
OLDPYTHON ?= $(PYTHON)
NODE ?= node
TEXFLAGS ?=
CACHE ?=
J = paper/astra_tse
P = paper.astra_tse
OFF = $(PYTHON) -B -S -m $(P)
DOC = $(RENDER) -B -m $(P)

.PHONY: verify quick central tests project-checks demo talk full pilot planning forms history history-c5 cache-check \
        tables sources figures pdf check-pdf compare-pdf packets check-packets metadata \
        check-metadata check-links rebuild all

verify:
	$(OFF).verify

central:
	$(PYTHON) -I -B -S $(J)/output/headline.zip

quick: central
	$(PYTHON) -B -S -m unittest $(P).checks.test_integrity $(P).checks.test_buffer

tests:
	$(OFF).verify --only tests

demo:
	$(OFF).demo.build
	$(NODE) $(J)/demo/check.cjs
	$(OFF).demo.decisions
	$(NODE) $(J)/demo/test-decisions.cjs

pilot:
	$(OFF).future.prepare
	$(OFF).future.package
	$(PYTHON) -I -B -S $(J)/future/caller-pilot.zip verify

talk:
	$(OFF).talk.evidence
	$(OFF).talk.audit

planning:
	$(OFF).planning.joint
	$(PYTHON) -B -S -m unittest $(P).planning.test_joint

forms:
	$(OFF).human.forms
	$(PYTHON) -B -S -m unittest $(P).human.test_forms

project-checks:
	$(PYTHON) -B -S -m unittest $(P).release.test_editorial

# Historical verification is separate. Use a matching version and environment.
history:
	$(OLDPYTHON) -B -S -m paper.astra_next.replay

history-c5:
	$(OLDPYTHON) -B -S -m paper.c5.verify_feedback

# Reads local archives. This target never imports or installs a dependency.
cache-check:
	@test -n "$(CACHE)" || { echo "Set CACHE to the source archive directory" >&2; exit 2; }
	$(OFF).distribution.sources --cache "$(CACHE)"
	$(OFF).checks.source_audit "$(CACHE)" --search
	$(OFF).test_usage.scan "$(CACHE)"
	$(OFF).test_usage.audit_tokens "$(CACHE)"
	$(OFF).test_usage.shard --cache "$(CACHE)"
	$(OFF).witness.collect --check-trees "$(CACHE)"
	$(OFF).release.upstream --cache "$(CACHE)"

tables:
	$(OFF).verify --only records tables estimates independent --write
	$(OFF).planning.joint --write

sources:
	$(OFF).verify --only article --write

figures:
	$(DOC).artwork.draw --write

pdf:
	$(DOC).text.pdf --write $(TEXFLAGS)
	$(DOC).supplement.pdf --write

check-pdf:
	$(DOC).text.pdf
	$(DOC).supplement.pdf
	$(DOC).distribution.media
	$(DOC).talk.developer

compare-pdf:
	$(DOC).artwork.draw
	$(DOC).text.pdf --compare $(TEXFLAGS)
	$(DOC).supplement.pdf --compare
	$(DOC).release.source --compare $(TEXFLAGS)

packets:
	$(OFF).distribution.quick --write
	$(OFF).distribution.bundle --write
	$(OFF).release.source --write
	$(OFF).future.package --write
	$(OFF).human.forms --write

check-packets:
	$(OFF).distribution.quick
	$(OFF).distribution.bundle
	$(OFF).release.source
	$(OFF).future.package

metadata:
	$(OFF).release.metadata --write

check-metadata:
	$(OFF).release.metadata
	$(OFF).release.upstream

check-links:
	$(OFF).release.links

full: verify project-checks check-packets check-metadata pilot planning forms demo talk check-links

# Rebuild only in a working checkout. Every writer is followed by a check.
rebuild: tables sources figures pdf packets metadata full check-pdf

all: full
