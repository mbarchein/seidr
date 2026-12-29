# The web page of the game: make image, make run. On itch.io: make itch. The game itself: prototype/README.md
REL    := $(shell cat prototype/VERSION)
TAG    ?= rel-$(REL)
PORT   ?= 8090
ITCH   ?= mbarchein/seidr

.DEFAULT_GOAL := help
.PHONY: help game image run itch-build itch
help: ## This list
	@grep -hE '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-10s %s\n", $$1, $$2}'
game: ## Builds the game and its tape, and puts them in the page
	docker run --rm --network none -u $(shell id -u):$(shell id -g) -e HOME=/tmp -v $(CURDIR)/prototype:/work -w /work reliquia-dev sh -c "./tools/build.sh && python3 tools/mktape.py"
	python3 site/build.py game
image: game ## Builds the image of the page
	docker build --build-arg REL=$(REL) -t seidr:$(TAG) -t seidr:latest site
run: image ## Serves it here, at http://localhost:8090
	docker run --rm --read-only --tmpfs /tmp:size=2m --cap-drop ALL -m 32m --memory-swap 32m -p 127.0.0.1:$(PORT):8080 seidr:$(TAG)
itch-build: game ## Writes what goes to itch.io in itch/build
	itch/build.sh
itch: itch-build ## Uploads it to itch.io, with the key in itch/.key
	@test -s itch/.key || { echo "No key: keep it in itch/.key"; exit 1; }
	docker build -q -t seidr-butler itch
	@for c in html5 tape; do BUTLER_API_KEY="$$(tr -d '\n' < itch/.key)" docker run --rm -e BUTLER_API_KEY -v $(CURDIR)/itch/build/$$c:/w:ro seidr-butler push /w $(ITCH):$$c --userversion $(REL) || exit 1; done
# what is of this computer only
-include local.mk
