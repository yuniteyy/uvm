PYTHON ?= python3
export PYTHONPATH := src

.PHONY: asm vm test lint demo

asm:
	$(PYTHON) -m uvm asm $(ARGS)

vm:
	$(PYTHON) -m uvm vm $(ARGS)

test:
	$(PYTHON) -m unittest discover -s tests -v

lint:
	$(PYTHON) -m flake8 src tests

demo:
	sh scripts/run_all.sh
