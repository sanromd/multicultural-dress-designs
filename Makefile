# The engine lives in the atelier submodule; outputs go to ./designs/<slug>/.
# First time: git submodule update --init
PY ?= python
BPY ?= python3.11
DESIGNS ?= D1 D2 D3 D4
ENGINE := atelier
RUN := DRESSGEN_PROJECT=$(CURDIR) PYTHONPATH=$(CURDIR)/$(ENGINE)

all: patterns textures sketches prompts renders print booklets test

patterns:
	$(RUN) $(PY) -m dressgen.build $(DESIGNS)
textures:
	$(RUN) $(PY) -m dressgen.textures $(DESIGNS)
sketches:
	$(RUN) $(PY) -m dressgen.flats $(DESIGNS)
prompts:
	$(RUN) $(PY) -m dressgen.prompts
renders:
	for d in $(DESIGNS); do $(RUN) RES_PCT=80 $(BPY) $(ENGINE)/blender/scene.py $$d --samples 48; done
print:
	$(RUN) $(PY) -m dressgen.printclean $(DESIGNS)
booklets:
	$(RUN) $(PY) -m dressgen.booklet $(DESIGNS)
test:
	cd $(ENGINE) && $(PY) -m pytest -q tests
.PHONY: all patterns textures sketches prompts renders print booklets test
