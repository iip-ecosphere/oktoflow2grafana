CONTAINER_CMD ?= docker

APP_NAME := regap-app
PACKAGE_NAME := $(subst -,_,$(APP_NAME))

BUILD_DIR := ./build
DIST_DIR := ./dist
SRC_DIR := ./$(PACKAGE_NAME)
TESTS_DIR := ./tests

VERSION ?= $(shell git describe --tags --always --dirty || echo 0.0.0)
LICENSE := UNLICENSED

SRC := $(shell find "$(SRC_DIR)" -type f -name '*.py')
TESTS := $(shell find "$(TESTS_DIR)" -type f -name 'test_*.py')
WHEEL := $(DIST_DIR)/$(APP_NAME)-$(VERSION)-py3-none-any.whl

export SOURCE_DATE_EPOCH ?= $(shell git log --pretty='%ct' -n1 HEAD || echo 0)

.PHONY: debug
debug:
	echo "Version: ${VERSION}"

.PHONY: clean-pyc
clean-pyc:
	rm -rf __pycache__ */__pycache__  */*/__pycache__ */*/*/__pycache__

.PHONY: clean
clean: clean-pyc
	rm -rf .venv

.PHONY: clean-full
clean-full: clean
	rm -rf $(BUILD_DIR)
	rm -rf $(DIST_DIR)
	rm -rf .eggs *.egg-info */*.egg-info */*/*.egg-info
	rm -rf .pytest_cache

.git/hooks/pre-commit:
	mkdir -p $(shell dirname $@)
	echo "#!/bin/sh\n\nmake format\n" > $@
	chmod +x $@

.PHONY: venv
venv:
	uv sync

.PHONY: venv-dev
venv-dev:
	uv sync --group dev

.PHONY: venv-update
venv-update:
	uv lock --upgrade

.PHONY: venv-dev-update
venv-dev-update:
	uv lock --upgrade --group dev

.PHONY: venv-check-lock
venv-check-lock:
	uv lock --check

uv.lock: pyproject.toml
	uv lock

.PHONY: format
format:
	uv run ruff check --select I --fix $(SRC) $(TESTS)
	uv run ruff format $(SRC) $(TESTS)

.PHONY: lint
lint:
	uv run ruff check $(SRC) $(TESTS)

.PHONY: lint-fix
lint-fix:
	uv run ruff check --fix $(SRC) $(TESTS)

.PHONY: check
check: format lint

.PHONY: run
run:
	uv run python -m $(PACKAGE_NAME)

.PHONY: unittests
unittests: $(SRC)
	mkdir -p docs/reports/tests
	uv run python -m nose2 \
		--start-dir tests \
		--plugin nose2.plugins.junitxml \
		--junit-xml \
		--junit-xml-path docs/reports/tests/test_results.xml \
		--with-coverage \
		--coverage-config .coveragerc \
		--coverage-report xml \
		--coverage-report term

.phony: bin
bin: $(DIST_DIR)/$(APP_NAME)

.PHONY: wheel
wheel: $(WHEEL)

$(WHEEL): $(SRC) pyproject.toml
	uv run python -m pip wheel -w $(DIST_DIR) .

.PHONY: container-image-base
container-image-base: uv.lock
	$(CONTAINER_CMD) build --load --target base -t iip-ecosphere/$(APP_NAME)-base:latest -f container/containerfile .

.PHONY: container-image-release
container-image-release: container-image-base uv.lock
	$(CONTAINER_CMD) build --load --progress=plain --target release -t iip-ecosphere/$(APP_NAME):$(VERSION) -t iip-ecosphere/$(APP_NAME):latest -f container/containerfile .

.PHONY: rebuild-image
rebuild-image: container-image-release

.PHONY: run-container-image-release
run-container-image-release: container-image-release
	$(CONTAINER_CMD) run --rm -it -p 8080:8080/tcp iip-ecosphere/$(APP_NAME):latest

.PHONY: run-container-project
run-container-project: container-compose.yaml container-image-release
	sudo chmod -R a+rwX container
	$(CONTAINER_CMD) compose -f container-compose.yaml up

README.pdf: $(VENV_DEV_MARKER) README.md
	uv run pandoc README.md -o $(@)

dist/$(APP_NAME)-$(VERSION).tar.zst:
	git archive -o $@ HEAD
