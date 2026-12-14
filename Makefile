# world-kit. Sources: shared/ (the build library, palette, shared drawings, check) and families/<family>/
# (each family's build script and drawings). Built and committed: export/<family>/ (GLBs and kit.json),
# textures/, blend/. Generated, not committed: export/kit.json (the merged index) and renders/.
SHELL := /bin/bash
BLENDER ?= blender
FAMILY ?= houses
PORT ?= 5194
# BLEND=1 also rewrites blend/<family>.blend; each save rewrites the whole file, so plain builds leave it alone
export BLEND
FAMILIES = $(notdir $(wildcard families/*))
# a build fails if Blender or the script does (--python-exit-code), and prints only its summary lines
BUILD = set -o pipefail; $(BLENDER) -b --factory-startup --python-exit-code 1 -P families/$(1)/build.py 2>&1 | { grep -E "BUILT|META|Error|Traceback" || true; }

build:            ## build one family, then the index and the check: make build FAMILY=props
	$(call BUILD,$(FAMILY))
	python3 shared/merge_meta.py
	python3 shared/check_kit.py

build-all:        ## the shared drawings and every family
	python3 shared/draw.py
	for f in $(FAMILIES); do $(call BUILD,$$f) || exit 1; done
	python3 shared/merge_meta.py
	python3 shared/check_kit.py

textures:         ## redraw the shared drawings
	python3 shared/draw.py

index:            ## rebuild export/kit.json from every family's kit.json
	python3 shared/merge_meta.py

check: index      ## fail if any piece breaks a convention; make check FAMILY=props checks one
	python3 shared/check_kit.py $(if $(filter command line,$(origin FAMILY)),$(FAMILY),)

node_modules:
	bun install

chromium: node_modules   # the headless browser render and look drive (once; quick when it's there)
	bunx playwright install chromium

# each family's sheet scene, for make preview
SHEET_houses = kit
SHEET_attachments = attachments
SHEET_figures = figures
SHEET = $(or $(SHEET_$(FAMILY)),$(FAMILY))
preview: node_modules index   ## look through the pixel pass at the game camera: PIECE=cart_a, FAMILY=props (its sheet) or SCENE=corner&seed=7
	bun rig/scripts/ingest.ts
	cd $(if $(PIECE),rig/render,rig) && $(if $(PIECE),../../,../)node_modules/.bin/vite --port $(PORT) --open '/?scene=$(if $(SCENE),$(SCENE),$(if $(PIECE),piece:$(PIECE),$(SHEET)))'

serve: node_modules index     ## the rig without opening a browser: make serve PORT=5195, then /?scene=<name>
	bun rig/scripts/ingest.ts
	cd rig && ../node_modules/.bin/vite --port $(PORT) --strictPort

render: chromium index    ## thumbnails into renders/: make render PIECES="barrel_a cart_a" (or ALL=1)
	bun rig/render/render.ts $(if $(ALL),--all,$(PIECES))

recipes: chromium index  ## check the recipes (recipes/recipes.ts) and render every one's thumbnail, demos too, into renders/recipes/ (local; CI publishes only recipes/gallery.ts): make recipes (or NAMES="chapel")
	bun recipes/check.ts
	bun rig/render/render.ts --recipes $(NAMES)

look: chromium index      ## a review sheet of pieces (or scenes) from every yaw, day and dusk: make look PIECES="cart_a recipe:chapel" OUT=look.png
	bun rig/render/look.ts $(or $(OUT),look.png) $(PIECES)

SEEDS ?= 1-60
qa: index         ## the town generator's headless placement checks over many seeds: make qa SEEDS=1-60
	bun gen/scripts/qa-check.ts $(SEEDS) $(if $(LIST),--list $(LIST),)
	bun gen/scripts/qa-depth.ts $(SEEDS)
	bun gen/scripts/qa-views.ts $(SEEDS) --both

VERSION = $(shell cat shared/VERSION)
release:          ## after bumping shared/VERSION: rebuild everything (with the .blend files) and snapshot releases/kit-<VERSION>.json
	$(MAKE) build-all BLEND=1
	mkdir -p releases && cp export/kit.json releases/kit-$(VERSION).json
	@echo "now commit export/ textures/ blend/ releases/, tag v$(VERSION) and push with --tags"

figures: node_modules index   ## the figures through the rig's pixel pass (renders/figures/: lineup, far zoom, dusk, moves) and Blender clip sheets: make figures LOOKS=vanguard,lancer
	URL=http://127.0.0.1:$(PORT)/ LOOKS=$(or $(LOOKS),vanguard) bun tools/figures/shots.ts renders/figures
	for lk in $$(echo $(or $(LOOKS),vanguard) | tr , ' '); do $(BLENDER) -b --factory-startup -P tools/figures/look.py -- clips renders/figures/clips_$$lk.png $$lk medium >/dev/null 2>&1 && echo renders/figures/clips_$$lk.png; done

.PHONY: figures build build-all textures index check chromium preview serve render recipes look qa release
