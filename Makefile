PYTHON ?= python3
CONTAINER_CMD ?= docker

APP_NAME := regap-app
PACKAGE_NAME := $(subst -,_,$(APP_NAME))

DIST_DIR := ./dist
SRC_DIR := ./$(PACKAGE_NAME)
BUILD_DIR := ./build
TESTS_DIR := ./tests
DIST_DIR := ./dist

VENV := ./venv
VENV_ACTIVATE := $(VENV)/bin/activate
VENV_DEV_MARKER := $(VENV)/development
VENV_MARKER := $(VENV)/base

VERSION ?= $(shell git describe --tags --always --dirty)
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
	-deactivate
	rm -rf $(VENV)
		rm -rf $(BUILD_DIR)

.PHONY: clean-full
clean-full: clean
	rm -rf $(DIST_DIR)
	rm -rf .eggs *.egg-info */*.egg-info */*/*.egg-info
	rm -rf .pytest_cache

$(VENV_ACTIVATE):
	$(PYTHON) -m venv $(VENV)

.PHONY: venv
venv: $(VENV_MARKER)

$(VENV_MARKER): $(VENV_ACTIVATE)
	rm -f $(VENV_DEV_MARKER)
	. $(VENV_ACTIVATE) && $(PYTHON) -m pip install -e .
	touch $(VENV_MARKER)

.PHONY: venv-dev
venv-dev: $(VENV_DEV_MARKER)

$(VENV_DEV_MARKER): $(VENV_ACTIVATE) $(VENV_MARKER)
	. $(VENV_ACTIVATE) && $(PYTHON) -m pip install -e .[dev]
	touch $(VENV_DEV_MARKER)

requirements.txt: pyproject.toml $(VENV_MARKER)
	make clean
	make venv
	. $(VENV_ACTIVATE) && $(PYTHON) -m pip freeze --exclude $(APP_NAME) > $(@)

requirements-dev.txt: pyproject.toml $(VENV_DEV_MARKER)
	. $(VENV_ACTIVATE) && $(PYTHON) -m pip install -e .[dev]
	. $(VENV_ACTIVATE) && $(PYTHON) -m pip freeze --exclude $(APP_NAME) > $(@)

.PHONY: format
format: $(VENV_DEV_MARKER)
	. $(VENV_ACTIVATE) && ruff check --select I --fix $(SRC) $(TESTS)
	. $(VENV_ACTIVATE) && ruff format $(SRC) $(TESTS)

.PHONY: lint
lint: $(VENV_DEV_MARKER)
	. $(VENV_ACTIVATE) && ruff check $(SRC) $(TESTS)

.PHONY: lint-fix
lint-fix: $(VENV_DEV_MARKER)
	. $(VENV_ACTIVATE) && ruff check --fix $(SRC) $(TESTS)

.PHONY: check
check: $(VENV_DEV_MARKER) format lint

.PHONY: unittests
unittests: $(VENV_DEV_MARKER) $(SRC)
	mkdir -p docs/reports/tests
	. $(VENV)/bin/activate && $(PYTHON) -m nose2 \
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

$(DIST_DIR)/$(APP_NAME): $(VENV_DEV_MARKER) $(SRC)
	mkdir -p "$(DIST_DIR)"
	. $(VENV)/bin/activate && $(PYTHON) -m nuitka \
		--onefile \
		--static-libpython=yes \
		--include-package=pygments \
		--include-package-data=nicegui \
		--output-dir=$(DIST_DIR) \
		--output-filename=$(APP_NAME) \
		$(SRC_DIR)/main.py

.PHONY: wheel
wheel: $(WHEEL)

$(WHEEL): $(SRC) pyproject.toml $(VENV)
	. $(VENV)/bin/activate && $(PYTHON) -m pip wheel -w $(DIST_DIR) .

.PHONY: container-image-base
container-image-base: requirements.txt
	$(CONTAINER_CMD) build --load --target base -t bitmotec/$(APP_NAME)-base:latest -f container/containerfile .

.PHONY: container-image-release
container-image-release: container-image-base requirements.txt $(BIN)
	$(CONTAINER_CMD) build --load --progress=plain --target release --build-arg BIN=$(BIN) -t bitmotec/$(APP_NAME):$(VERSION) -t bitmotec/$(APP_NAME):latest -f container/containerfile .

.PHONY: run-container-image-release
run-container-image-release: container-image-release
	$(CONTAINER_CMD) run --rm -it -p 8080:8080/tcp bitmotec/$(APP_NAME):latest

.PHONY: run-container-project
run-container-project: container-compose.yaml container-image-release
	$(CONTAINER_CMD) compose up

README.pdf: $(VENV_DEV_MARKER) README.md
	. $(VENV)/bin/activate && pandoc README.md -o $(@)
