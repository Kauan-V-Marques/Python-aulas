# Python: first steps

![Python](https://img.shields.io/badge/Python-3.10%20|%203.12%20|%203.13-3776AB?logo=python&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-F37626?logo=jupyter&logoColor=white)
![Tests](https://github.com/Kauan-V-Marques/Python-aulas/actions/workflows/tests.yml/badge.svg)

A record of my first steps in Python (2023): the exercises and examples I wrote while following the Hashtag
Treinamentos Python course. The examples use everyday business situations such as sales targets, revenue,
products and inventory.

Later I came back to these exercises and rewrote the main ones as **reusable, type-hinted and tested
functions**, fixing the bugs I found along the way. The notebooks were kept as they were, as a record of
where I started.

## How the repository is organized

```mermaid
flowchart LR
    nb1["parte-1 notebook<br/>variables, input, if"] --> ex
    nb2["parte-2 notebook<br/>strings, lists, for"] --> ex
    ex["exercises/<br/>pure functions<br/>type hints + docstrings"] --> tests["tests/ + doctests<br/>pytest"]
    ex --> cli["python -m exercises<br/>report on the notebook data"]
    tests --> ci["GitHub Actions<br/>ruff + pytest + coverage<br/>Python 3.10 / 3.12 / 3.13"]
```

## Notebooks

| Notebook | Topics | Open |
|---|---|---|
| [Part 1](parte-1-variaveis-input-e-if.ipynb) | `print`, variables and types (`int`, `float`, `str`, `bool`), `input`, `format`, comparison operators, `if` / `elif` / `else` | [![Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Kauan-V-Marques/Python-aulas/blob/main/parte-1-variaveis-input-e-if.ipynb) |
| [Part 2](parte-2-strings-listas-e-for.ipynb) | string methods, text formatting, lists (`index`, `append`, `remove`, `pop`, `split`, `sum`, `max`, `min`), copying lists, `for` loops, `enumerate`, nested lists (inventory control) | [![Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Kauan-V-Marques/Python-aulas/blob/main/parte-2-strings-listas-e-for.ipynb) |

The notebooks are in Portuguese. Open them in the browser with the Colab badges, or locally with
`pip install notebook && jupyter notebook`. Some cells call `input()` and wait for a value.

## Revisited exercises

| Module | Functions |
|---|---|
| [`exercises/sales.py`](exercises/sales.py) | `tiered_bonus`, `flat_bonus`, `count_above_target`, `sellers_who_hit_target`, `best_and_worst_month`, `year_over_year_growth`, `revenue_by_product` |
| [`exercises/inventory.py`](exercises/inventory.py) | `stock_lookup`, `needs_restock`, `items_below_minimum`, `factories_below_minimum` |
| [`exercises/text.py`](exercises/text.py) | `email_domain`, `email_provider`, `looks_like_email`, `financial_summary` |

Every function returns a value instead of printing, has a docstring with a runnable example (checked as a
doctest) and raises a clear `ValueError` for invalid input (mismatched lists, negative quantities, a
non-positive target, a rate outside 0–1...).

### Bugs fixed during the review

| Where | Problem in the original code | Fix |
|---|---|---|
| Part 1, game bonus | `bonus + 0.03 * jogos` without assignment, so the result was discarded | the bonus functions always assign and return the value |
| Part 2, factories | a factory was printed once for **each** item below the minimum | `factories_below_minimum` lists each factory once, in order |
| Part 2, e-mail | the provider was read with a fixed slice (`email[11:15]`) that only worked for one address | split on the last `@` |
| `needs_restock` | custom minimums like `{"Bebidas": 10}` never matched, because only the category was normalized | category and keys are both case/space-insensitive |
| `stock_lookup` | lists of different lengths could return the wrong quantity or raise `IndexError` | validated up front |

### Report on the notebook data

```bash
python -m exercises                  # default target 10,000 and minimum stock 50
python -m exercises --target 20000 --minimum 30
```

```text
== Sales ==
Best month: nov | worst month: dez
Sellers who hit the 10,000 target: 3 of 6 (João, Julia, Ana)
  iphone: +70.5% vs. last year
  ...
== Inventory ==
  dolly: only 20 units (minimum 50)
  red bull: only 23 units (minimum 50)
Factories with items below the minimum: Lira Manufacturing, Python Manufaturas
```

## Running the checks

```bash
pip install -r requirements-dev.txt
ruff check . && ruff format --check .
pytest                     # unit tests + doctests
pytest --cov               # with coverage (the build requires at least 95%)
```

The same commands are available as `make install`, `make lint`, `make test`, `make cov` and `make report`.
GitHub Actions runs lint, format check, tests with coverage and a smoke test of the report CLI on every push,
on Python 3.10, 3.12 and 3.13.

## Project structure

```text
parte-1-variaveis-input-e-if.ipynb   original notebook, part 1
parte-2-strings-listas-e-for.ipynb   original notebook, part 2
exercises/                           revisited exercises (sales, inventory, text) + report CLI
tests/                               pytest suite
pyproject.toml                       pytest, coverage and ruff configuration
requirements-dev.txt, Makefile       development tools and shortcuts
```

## Where this led me

These studies were the foundation for larger Python projects, such as the
[teleoperated AGV with augmented reality](https://github.com/Kauan-V-Marques/AGV) (Flask, OpenCV and Kinect).

---

<details>
<summary>Resumo em português</summary>

Registro dos meus primeiros passos em Python (2023), com os exercícios do curso da Hashtag Treinamentos
sobre metas de vendas, faturamento, produtos e estoque. Depois reescrevi os principais exercícios como
funções com type hints, docstrings, validação de entrada e testes (incluindo doctests), corrigi os bugs
encontrados e adicionei um relatório em linha de comando (`python -m exercises`). Os notebooks ficaram
como estavam, como registro do começo.

</details>
