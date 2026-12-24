# tvai: everyday commands. `make` or `make help` lists them.
# Nothing here installs, deletes audio, unmounts the card or writes to it (`push-dry` only lists).

PY      := python3
VENV_PY := vendor/rocksdb/.venv/bin/python

PORT    ?= 8765
PATTERN ?= A01
DATE    ?= $(shell date +%F)

# Tests that read or write Tonverk projects need rocksdict from the venv; the rest use the system Python.
PROJECT_TESTS := $(filter-out tests/check_tvproj_render_tracks.py,\
                 $(wildcard tests/check_tvproj*.py tests/check_tvsong.py tests/check_tvparams.py \
                 tests/check_guitar_jam.py))
STUDIO_TESTS  := $(wildcard tests/check_studio_*.py)
OTHER_TESTS   := $(filter-out $(PROJECT_TESTS) $(STUDIO_TESTS),$(wildcard tests/check_*.py))

.DEFAULT_GOAL := help
.PHONY: help studio ui backup review push-dry list check test test-studio test-projects test-audio

help: ## List the targets
	@grep -hE '^[a-z-]+:.*?## ' $(MAKEFILE_LIST) | awk -F ':.*?## ' '{printf "  make %-14s %s\n", $$1, $$2}'
	@echo
	@echo '  Variables: PORT=$(PORT) PATTERN=$(PATTERN) DATE=$(DATE) SRC="<local project copy>"'

studio: ## Open tvai Studio in the browser (PORT=)
	$(PY) tvai.py studio --port $(PORT) --open

ui: ## Open Studio on one project (SRC=, PATTERN=, PORT=)
	@test -n "$(SRC)" || { echo 'Give SRC="backups/card/<backup>/<project>"'; exit 2; }
	$(PY) tvai.py ui "$(SRC)" --pattern $(PATTERN) --port $(PORT) --open

backup: ## Back up the card's User/Projects, byte-checked (mounts the card)
	$(PY) tvai.py backup

review: ## Review one pattern of a local copy (SRC=, PATTERN=)
	@test -n "$(SRC)" || { echo 'Give SRC="backups/card/<backup>/<project>"'; exit 2; }
	$(PY) tvai.py review "$(SRC)" --pattern $(PATTERN)

push-dry: ## List what push would copy, without copying (DATE=; mounts the card)
	$(PY) tvai.py push --date $(DATE) --dry-run

list: ## Show the sample library
	$(PY) tvai.py list

check: ## Syntax check of the Python and page scripts
	$(PY) -c "import ast, pathlib; [ast.parse(f.read_text(), str(f)) for d in ('.', 'tools', 'tools/studio', 'tests') for f in pathlib.Path(d).glob('*.py')]"
	@if command -v node >/dev/null; then for f in tools/studio/static/*.js; do node --check $$f || exit 1; done; \
	else echo "skip  page scripts: node is not installed"; fi
	@echo "syntax ok"

# $(call run,interpreter,files): runs every file, prints the ones that fail with their output, fails at the end.
# Exit code 77 means the test needs something this computer does not have (tests/needs.py): skipped, not failed.
define run
	@command -v $(1) >/dev/null || { echo "skip  $(words $(2)) tests: $(1) is missing (README, Setup)"; exit 0; }; \
	ok=0; skip=0; fail=0; for t in $(2); do \
	  out=$$($(1) $$t 2>&1); code=$$?; \
	  case $$code in \
	    0) ok=$$((ok+1)); echo "ok    $$t";; \
	    77) skip=$$((skip+1)); echo "skip  $$t: $$(echo "$$out" | tail -n 1)";; \
	    *) fail=$$((fail+1)); echo "FAIL  $$t"; echo "$$out";; \
	  esac; \
	done; echo "$$ok ok, $$skip skipped, $$fail failed"; test $$fail -eq 0
endef

test-studio: ## Test the Studio page (no card, no models)
	$(call run,$(PY),$(STUDIO_TESTS))

test-projects: ## Test the project readers and writers (most need the maintainer's backups)
	$(call run,$(VENV_PY),$(PROJECT_TESTS))

test-audio: ## Test sample preparation, songs and the card tools
	$(call run,$(PY),$(OTHER_TESTS))

# Every suite runs even when an earlier one fails (one red file used to hide the rest, 2026-12-24). The totals add up
# the suites' own count lines, so skipped tests are counted, not hidden. Exit 1 if any suite failed.
test: ## Everything above, then the totals
	@{ for t in check test-studio test-projects test-audio; do \
	    $(MAKE) --no-print-directory $$t || echo "FAILED  make $$t"; done; } 2>&1 | \
	awk '{ print; fflush() } \
	  /^[0-9]+ ok, [0-9]+ skipped, [0-9]+ failed$$/ { o += $$1; s += $$3; f += $$5 } \
	  /^skip  [0-9]+ tests: / { s += $$2 } \
	  /^FAILED  make / { bad = 1 } \
	  END { printf "total: %d ok, %d skipped, %d failed\n", o, s, f; exit bad }'
