# The web page of the game: make image, make run. The game itself: prototype/README.md
TAG    ?= rel-1
PORT   ?= 8090

.DEFAULT_GOAL := help
.PHONY: help image run
help: ## This list
	@grep -hE '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-10s %s\n", $$1, $$2}'
image: ## Builds the image of the page
	docker build -t seidr:$(TAG) -t seidr:latest site
run: image ## Serves it here, at http://localhost:8090
	docker run --rm --read-only --tmpfs /tmp:size=2m --cap-drop ALL -m 32m --memory-swap 32m -p 127.0.0.1:$(PORT):8080 seidr:$(TAG)
# what is of this computer only
-include local.mk
