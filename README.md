# Python: primeiros estudos

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-F37626?logo=jupyter&logoColor=white)
![Tests](https://github.com/Kauan-V-Marques/Python-aulas/actions/workflows/tests.yml/badge.svg)

Registro dos meus primeiros passos em Python (2023), com os exercícios e exemplos que fiz acompanhando o curso de Python da Hashtag Treinamentos. Os exemplos usam situações do dia a dia de uma empresa, como metas de vendas, faturamento, produtos e estoque.

## Conteúdo

| Notebook | Assuntos | Abrir |
|---|---|---|
| [Parte 1](parte-1-variaveis-input-e-if.ipynb) | `print`, variáveis e tipos (`int`, `float`, `str`, `bool`), `input`, formatação com `format`, operadores de comparação, `if` / `elif` / `else` | [![Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Kauan-V-Marques/Python-aulas/blob/main/parte-1-variaveis-input-e-if.ipynb) |
| [Parte 2](parte-2-strings-listas-e-for.ipynb) | métodos de string, formatação de texto, listas (`index`, `append`, `remove`, `pop`, `split`, `sum`, `max`, `min`), cópia de listas, laço `for`, `enumerate`, listas dentro de listas (controle de estoque) | [![Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Kauan-V-Marques/Python-aulas/blob/main/parte-2-strings-listas-e-for.ipynb) |

## Como abrir

- **No navegador:** clique em "Open in Colab" na tabela acima.
- **No computador:** com Python instalado, rode `pip install notebook` e depois `jupyter notebook` nesta pasta.

Algumas células usam `input()` e esperam que você digite um valor para continuar.

## Exercícios revisados (com testes)

Voltei aos exercícios dos notebooks e reescrevi os principais como funções reutilizáveis, com type hints, docstrings e testes automatizados. Os notebooks ficaram como estavam, como registro do começo.

| Módulo | Funções |
|---|---|
| [`exercises/sales.py`](exercises/sales.py) | `tiered_bonus`, `flat_bonus`, `count_above_target`, `best_and_worst_month`, `year_over_year_growth` |
| [`exercises/inventory.py`](exercises/inventory.py) | `stock_lookup`, `needs_restock`, `factories_below_minimum` |
| [`exercises/text.py`](exercises/text.py) | `email_domain`, `email_provider`, `looks_like_email`, `financial_summary` |

Na revisão também corrigi dois problemas dos notebooks: o bônus calculado com `bonus + 0.03 * jogos` (sem atribuição, o valor era descartado) e a lista de fábricas abaixo do estoque mínimo, que repetia a mesma fábrica uma vez para cada item. Nos exercícios de texto, o servidor do e-mail era lido com uma fatia fixa (`email[11:15]`), que só funcionava para um endereço específico; agora ele é obtido separando no `@`.

```bash
pip install -r requirements-dev.txt
ruff check .
pytest -v
```

O lint (ruff) e os testes rodam a cada push no GitHub Actions (Python 3.10 e 3.12).

## Onde isso me levou

Esses estudos foram a base para projetos maiores em Python, como o [AGV teleoperado com realidade aumentada](https://github.com/Kauan-V-Marques/AGV) (Flask, OpenCV e Kinect).

---

<details>
<summary>English</summary>

### Python: first steps

A record of my first steps in Python (2023): exercises and examples from the Hashtag Treinamentos Python course, built around everyday business cases such as sales targets, revenue, products and inventory.

- **Part 1:** `print`, variables and types, `input`, string formatting, comparison operators, `if` / `elif` / `else`
- **Part 2:** string methods, lists and their methods, list copies, `for` loops, `enumerate`, nested lists

The main exercises were later revisited as reusable, type-hinted functions in [`exercises/`](exercises/) with a pytest suite that runs on GitHub Actions (`pip install -r requirements-dev.txt && pytest`).

Open the notebooks directly in Google Colab using the badges above. These studies laid the groundwork for larger Python projects such as my [teleoperated AGV with augmented reality](https://github.com/Kauan-V-Marques/AGV).

</details>
