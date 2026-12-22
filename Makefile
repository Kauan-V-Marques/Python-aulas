PYTHON ?= python

.PHONY: help install lint format test cov report pipeline notebook run-notebook clean

help:  ## List the available targets
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-9s %s\n", $$1, $$2}'

install:  ## Install the development tools
	$(PYTHON) -m pip install -r requirements-dev.txt

lint:  ## Lint and check formatting (same as CI)
	ruff check .
	ruff format --check .

format:  ## Auto-format and fix lint issues
	ruff format .
	ruff check --fix .

test:  ## Run unit tests and doctests
	pytest

cov:  ## Run the tests with a coverage report
	pytest --cov --cov-report=term-missing

report:  ## Print the business report built from the notebook data
	$(PYTHON) -m exercises

pipeline:  ## Run the capstone pipeline (clean -> SQLite -> charts)
	$(PYTHON) -m exercises.pipeline --db vendas.sqlite --charts charts --usd-rate 5.5

notebook:  ## Open the notebooks in Jupyter
	$(PYTHON) -m pip install notebook
	$(PYTHON) -m jupyter notebook

run-notebook:  ## Re-execute the part 3 notebook in place (refreshes its outputs)
	$(PYTHON) -m pip install nbconvert ipykernel
	$(PYTHON) -m jupyter nbconvert --to notebook --execute --inplace parte-3-dados-pandas-sql-e-graficos.ipynb

clean:  ## Remove caches
	rm -rf .pytest_cache .ruff_cache .coverage htmlcov coverage.xml charts vendas.sqlite
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
