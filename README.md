# Python: from first steps to a data pipeline

![Python](https://img.shields.io/badge/Python-3.10%20|%203.12%20|%203.13-3776AB?logo=python&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-F37626?logo=jupyter&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-2%20|%203-150458?logo=pandas&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-sqlite3-003B57?logo=sqlite&logoColor=white)
![Tests](https://github.com/Kauan-V-Marques/Python-aulas/actions/workflows/tests.yml/badge.svg)

A record of my first steps in Python (2023): the exercises and examples I wrote while following the Hashtag
Treinamentos Python course. The examples use everyday business situations such as sales targets, revenue,
products and inventory.

Later I came back to these exercises and rewrote the main ones as **reusable, type-hinted and tested
functions**, fixing the bugs I found along the way. Then I extended them into a **learning path** that ends
with the daily work of a data analyst: cleaning a messy spreadsheet with pandas, storing it in SQL, calling a
REST API and charting the result, all tied together in a small tested pipeline. The 2023 notebooks were kept
as they were, as a record of where I started.

## Learning path

| # | Lesson | Where | Concepts |
|---|---|---|---|
| 1 | Variables, input and decisions | [Part 1 notebook](parte-1-variaveis-input-e-if.ipynb), [`sales.py`](exercises/sales.py) | types, `input`, `if` / `elif` / `else`, functions that return instead of print |
| 2 | Strings, lists and loops | [Part 2 notebook](parte-2-strings-listas-e-for.ipynb), [`inventory.py`](exercises/inventory.py), [`text.py`](exercises/text.py) | string methods, lists, `for`, `enumerate`, nested lists, input validation |
| 3 | Cleaning data with pandas | [`cleaning.py`](exercises/cleaning.py) | reading text-only, parsing Brazilian numbers and dates, normalizing names, deduplication, rejected rows with a reason, `groupby`, `pivot_table` |
| 4 | SQL with `sqlite3` | [`database.py`](exercises/database.py) | normalized schema, `CHECK` and foreign keys, transactions, parameterized queries, `RANK`, `LAG`, running totals, top-N per group |
| 5 | Consuming a REST API | [`api.py`](exercises/api.py) | `urllib`, timeouts, retries with exponential backoff, 4xx vs 5xx, validating payloads, dependency injection for tests |
| 6 | Charts with matplotlib | [`charts.py`](exercises/charts.py) | object-oriented `Figure` API, highlighting what matters, saving PNGs |
| 7 | Capstone pipeline | [`pipeline.py`](exercises/pipeline.py), [Part 3 notebook](parte-3-dados-pandas-sql-e-graficos.ipynb) | wiring the lessons into a CLI: CSV → pandas → SQLite → report and charts |

Every lesson has its tests in [`tests/`](tests) and runnable examples in the docstrings.

## How the repository is organized

```mermaid
flowchart LR
    nb1["parte-1 / parte-2 notebooks<br/>basics (2023)"] --> ex["exercises/<br/>sales, inventory, text"]
    csv["data/vendas_2024_bruto.csv<br/>messy synthetic export"] --> clean["cleaning.py<br/>pandas"]
    clean --> db["database.py<br/>sqlite3 + SQL"]
    api["api.py<br/>exchange rate"] --> pipe
    clean --> charts["charts.py<br/>matplotlib"]
    db --> pipe["pipeline.py<br/>report + charts"]
    charts --> pipe
    ex --> tests["tests/ + doctests<br/>pytest, 99% coverage"]
    pipe --> tests
    tests --> ci["GitHub Actions<br/>ruff, pytest, notebook run<br/>Python 3.10 / 3.12 / 3.13"]
```

## Notebooks

| Notebook | Topics | Open |
|---|---|---|
| [Part 1](parte-1-variaveis-input-e-if.ipynb) | `print`, variables and types (`int`, `float`, `str`, `bool`), `input`, `format`, comparison operators, `if` / `elif` / `else` | [![Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Kauan-V-Marques/Python-aulas/blob/main/parte-1-variaveis-input-e-if.ipynb) |
| [Part 2](parte-2-strings-listas-e-for.ipynb) | string methods, text formatting, lists (`index`, `append`, `remove`, `pop`, `split`, `sum`, `max`, `min`), copying lists, `for` loops, `enumerate`, nested lists (inventory control) | [![Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Kauan-V-Marques/Python-aulas/blob/main/parte-2-strings-listas-e-for.ipynb) |
| [Part 3](parte-3-dados-pandas-sql-e-graficos.ipynb) | guided tour of lessons 3 to 7: cleaning with pandas, SQLite, an API call with retries (offline, with a fake response) and charts, plus practice exercises | [![Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Kauan-V-Marques/Python-aulas/blob/main/parte-3-dados-pandas-sql-e-graficos.ipynb) |

Parts 1 and 2 are in Portuguese and some cells call `input()` and wait for a value. Part 3 is in English, is
saved with its outputs (tables and charts render on GitHub) and is re-executed from top to bottom by CI, so it
can't go stale. Open them with the Colab badges or locally with `pip install notebook && jupyter notebook`.

## Modules

| Module | Functions |
|---|---|
| [`exercises/sales.py`](exercises/sales.py) | `tiered_bonus`, `flat_bonus`, `count_above_target`, `sellers_who_hit_target`, `best_and_worst_month`, `year_over_year_growth`, `revenue_by_product` |
| [`exercises/inventory.py`](exercises/inventory.py) | `stock_lookup`, `needs_restock`, `items_below_minimum`, `factories_below_minimum` |
| [`exercises/text.py`](exercises/text.py) | `email_domain`, `email_provider`, `looks_like_email`, `financial_summary` |
| [`exercises/cleaning.py`](exercises/cleaning.py) | `parse_brl`, `parse_date`, `parse_quantity`, `normalize_name`, `read_raw_sales`, `clean_sales`, `monthly_summary`, `revenue_pivot` |
| [`exercises/database.py`](exercises/database.py) | `connect`, `create_schema`, `load_sales`, `revenue_by_seller`, `monthly_revenue`, `best_product_by_region`, `sales_of_seller` |
| [`exercises/api.py`](exercises/api.py) | `fetch_json`, `get_exchange_rate`, `ExchangeRate.convert` / `invert`, `get_address`, `normalize_cep` |
| [`exercises/charts.py`](exercises/charts.py) | `plot_monthly_revenue`, `plot_revenue_by_region` |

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

## Data lessons (3 to 7)

The data in [`data/vendas_2024_bruto.csv`](data/vendas_2024_bruto.csv) is a synthetic sales export with the
problems a real one has: `;` separators, dates as `05/03/2024` and `2024-03-05`, prices as `R$ 349.00`,
`1199,00` and `4.299,90`, names typed as `JOÃO SILVA ` or `joão  silva`, two duplicated sales, empty regions
and six rows that can't be trusted (a price of `abc`, a quantity of `dois`, 31 February...).

**Cleaning.** Everything is read as text and each column has a parser that returns `None` instead of
guessing. `parse_brl` uses one rule for every money format: the last separator followed by exactly two
digits is the decimal one, so `1.199` is one thousand one hundred ninety-nine and `89.90` is eighty-nine.
Invalid rows are not dropped quietly: they come back in `result.rejected` with the original text and a
reason. Duplicates are found **after** normalization, when `joão silva` and `JOÃO SILVA ` are the same seller.

**SQL.** The clean rows go into a normalized SQLite schema whose `CHECK` constraints refuse a zero quantity,
a negative price or a date that isn't ISO. The load is one transaction, so a bad row rolls back the whole
batch. Queries use window functions (`RANK`, `LAG`, running `SUM() OVER`, `ROW_NUMBER` for the best product
per region), and the tests check that SQL and pandas agree on the monthly revenue to the cent.

**API.** `fetch_json` only uses the standard library: it sends a timeout and a User-Agent, retries connection
errors, HTTP 429 and 5xx with exponential backoff, fails immediately on other 4xx and on invalid JSON, and
validates inputs (`USD-BRL`, an 8-digit CEP) before any request. The network call is a parameter, so the 23
API tests run offline against a fake.

**Charts.** Built with the object-oriented `Figure` API (no global `pyplot` state): bars start at zero, the
best month is highlighted and the others muted, values are labeled, and an optional target line is drawn.

**Capstone.** `python -m exercises.pipeline` chains everything:

```bash
python -m exercises.pipeline                                      # report only, database in memory
python -m exercises.pipeline --db vendas.sqlite --charts charts --usd-rate 5.5
python -m exercises.pipeline --fetch-rate                         # live USD-BRL rate (needs internet)
```

```text
== Cleaning ==
Rows read: 52 | rejected: 6 | duplicates removed: 2 | clean: 44
  rejected (invalid date): 1
  rejected (invalid price): 1
  rejected (invalid quantity): 2
  rejected (missing product): 1
  rejected (missing seller): 1
== Database ==
Rows loaded into SQLite: 44
Monthly revenue:
  2024-01:   2,884.90  running    2,884.90
  2024-02:  35,020.70  running   37,905.60 (+1113.9%)
  ...
Top seller: Julia Prado with 42,546.80 in 10 sales
Total revenue: R$ 113,494.30
Total revenue: US$ 20,635.33 (rate 5.5000 BRL per USD)
Charts saved to charts
```

## Running the checks

```bash
pip install -r requirements-dev.txt   # pandas and matplotlib + pytest, pytest-cov, ruff
ruff check . && ruff format --check .
pytest                     # 179 unit tests + doctests
pytest --cov               # with coverage (the build requires at least 95%; it is at 99%)
```

The same commands are available as `make install`, `make lint`, `make test`, `make cov`, `make report`,
`make pipeline` and `make run-notebook`. GitHub Actions runs lint, format check, tests with coverage and smoke
tests of both CLIs on Python 3.10, 3.12 and 3.13 (which also covers pandas 2 and pandas 3), and re-executes the
part 3 notebook in a separate job.

## Project structure

```text
parte-1-variaveis-input-e-if.ipynb   original notebook, part 1
parte-2-strings-listas-e-for.ipynb   original notebook, part 2
parte-3-dados-pandas-sql-e-graficos.ipynb   guided tour of the data lessons, with outputs
data/vendas_2024_bruto.csv           messy synthetic sales export used by lessons 3 to 7
exercises/                           one module per lesson + report CLI (__main__) + pipeline CLI
tests/                               pytest suite (shared fixtures in conftest.py)
pyproject.toml                       dependencies, pytest, coverage and ruff configuration
requirements*.txt, Makefile          runtime and development dependencies, shortcuts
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
encontrados e adicionei um relatório em linha de comando (`python -m exercises`). Depois estendi tudo em uma
trilha de aprendizado de dados: limpeza de uma planilha bagunçada com pandas, SQL com sqlite3, consumo de API
REST com retentativas e gráficos com matplotlib, unidos em um pipeline testado (`python -m exercises.pipeline`)
e em um terceiro notebook. Os notebooks originais ficaram como estavam, como registro do começo.

</details>
