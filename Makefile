PY ?= python
BPY ?= python3.11
DESIGNS ?= D1 D2 D3 D4

all: patterns textures sketches renders print booklets webapp test

patterns:
	$(PY) -m dressgen.build $(DESIGNS)
textures:
	$(PY) -m dressgen.textures $(DESIGNS)
sketches:
	$(PY) -m dressgen.flats $(DESIGNS)
renders:
	for d in $(DESIGNS); do RES_PCT=80 $(BPY) blender/scene.py $$d --samples 48; done
print:
	$(PY) -m dressgen.printclean $(DESIGNS)
booklets:
	$(PY) -m dressgen.booklet $(DESIGNS)
webapp:
	$(PY) -m dressgen.web
test:
	$(PY) -m pytest -q tests
.PHONY: all patterns textures sketches renders print booklets webapp test
