"""Lesson 4: storing and querying the clean data with SQL (``sqlite3``).

SQLite ships with Python, so this lesson needs no server. It shows the habits
that matter on any database:

- a normalized schema with keys and ``CHECK`` constraints, so bad data is
  refused by the database itself;
- parameterized queries (``?``) instead of string formatting, which makes SQL
  injection impossible;
- loading inside a transaction: either every row goes in or none does;
- aggregations and window functions (``SUM() OVER``, ``LAG``, ``ROW_NUMBER``)
  to answer business questions in SQL.
"""

from __future__ import annotations

import sqlite3
from collections.abc import Iterable, Mapping
from datetime import date, datetime
from pathlib import Path
from typing import Any

SCHEMA = """
CREATE TABLE IF NOT EXISTS vendedores (
    id   INTEGER PRIMARY KEY,
    nome TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS produtos (
    id   INTEGER PRIMARY KEY,
    nome TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS vendas (
    id             INTEGER PRIMARY KEY,
    data           TEXT    NOT NULL CHECK (data IS date(data)),
    vendedor_id    INTEGER NOT NULL REFERENCES vendedores (id),
    produto_id     INTEGER NOT NULL REFERENCES produtos (id),
    regiao         TEXT    NOT NULL,
    quantidade     INTEGER NOT NULL CHECK (quantidade > 0),
    preco_unitario REAL    NOT NULL CHECK (preco_unitario >= 0)
);
CREATE INDEX IF NOT EXISTS idx_vendas_data ON vendas (data);
"""

REQUIRED_FIELDS = ("data", "vendedor", "regiao", "produto", "quantidade", "preco_unitario")


def connect(path: str | Path = ":memory:") -> sqlite3.Connection:
    """Open a connection with foreign keys on and rows accessible by name.

    >>> conn = connect()
    >>> conn.execute("PRAGMA foreign_keys").fetchone()[0]
    1
    >>> conn.close()
    """
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_schema(conn: sqlite3.Connection) -> None:
    """Create the tables (safe to call more than once)."""
    conn.executescript(SCHEMA)


def _iso_date(value: Any) -> str:
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    return str(value)


def _get_or_create(conn: sqlite3.Connection, table: str, name: str) -> int:
    # The table name comes from this module, never from the user; values always use "?"
    conn.execute(f"INSERT OR IGNORE INTO {table} (nome) VALUES (?)", (name,))
    return conn.execute(f"SELECT id FROM {table} WHERE nome = ?", (name,)).fetchone()[0]


def load_sales(conn: sqlite3.Connection, records: Iterable[Mapping[str, Any]]) -> int:
    """Insert sales records in a single transaction and return how many were loaded.

    Each record needs the keys in :data:`REQUIRED_FIELDS`. If any record is
    missing a field or is refused by a constraint, the whole batch is rolled
    back and the error is raised, so the table never ends up half loaded.

    >>> conn = connect(); create_schema(conn)
    >>> load_sales(conn, [{"data": "2024-01-05", "vendedor": "Ana", "regiao": "Sul",
    ...                    "produto": "Mouse", "quantidade": 2, "preco_unitario": 89.9}])
    1
    >>> conn.close()
    """
    rows = []
    with conn:  # commits on success, rolls back on any exception
        for number, record in enumerate(records, start=1):
            missing = [name for name in REQUIRED_FIELDS if name not in record]
            if missing:
                raise ValueError(f"record {number} is missing: {', '.join(missing)}")
            rows.append(
                (
                    _iso_date(record["data"]),
                    _get_or_create(conn, "vendedores", str(record["vendedor"])),
                    _get_or_create(conn, "produtos", str(record["produto"])),
                    str(record["regiao"]),
                    int(record["quantidade"]),
                    float(record["preco_unitario"]),
                )
            )
        conn.executemany(
            "INSERT INTO vendas (data, vendedor_id, produto_id, regiao, quantidade, preco_unitario)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            rows,
        )
    return len(rows)


def _as_dicts(cursor: sqlite3.Cursor) -> list[dict[str, Any]]:
    return [dict(row) for row in cursor.fetchall()]


def revenue_by_seller(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    """Revenue and number of sales per seller, best first, with a rank."""
    return _as_dicts(
        conn.execute(
            """
            SELECT RANK() OVER (ORDER BY SUM(v.quantidade * v.preco_unitario) DESC) AS posicao,
                   s.nome                                                       AS vendedor,
                   COUNT(*)                                                     AS vendas,
                   ROUND(SUM(v.quantidade * v.preco_unitario), 2)               AS receita
              FROM vendas v
              JOIN vendedores s ON s.id = v.vendedor_id
             GROUP BY s.id
             ORDER BY posicao, vendedor
            """
        )
    )


def monthly_revenue(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    """Revenue per month with a running total and growth over the previous month."""
    return _as_dicts(
        conn.execute(
            """
            WITH mensal AS (
                SELECT strftime('%Y-%m', data)                  AS mes,
                       SUM(quantidade * preco_unitario)         AS receita
                  FROM vendas
                 GROUP BY mes
            )
            SELECT mes,
                   ROUND(receita, 2)                                     AS receita,
                   ROUND(SUM(receita) OVER (ORDER BY mes), 2)            AS acumulado,
                   ROUND(receita / LAG(receita) OVER (ORDER BY mes) - 1, 4) AS crescimento
              FROM mensal
             ORDER BY mes
            """
        )
    )


def best_product_by_region(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    """The product with the highest revenue in each region (top-1 per group)."""
    return _as_dicts(
        conn.execute(
            """
            WITH ranking AS (
                SELECT v.regiao,
                       p.nome                                           AS produto,
                       ROUND(SUM(v.quantidade * v.preco_unitario), 2)  AS receita,
                       ROW_NUMBER() OVER (PARTITION BY v.regiao
                                          ORDER BY SUM(v.quantidade * v.preco_unitario) DESC,
                                                   p.nome)            AS ordem
                  FROM vendas v
                  JOIN produtos p ON p.id = v.produto_id
                 GROUP BY v.regiao, p.id
            )
            SELECT regiao, produto, receita FROM ranking WHERE ordem = 1 ORDER BY regiao
            """
        )
    )


def sales_of_seller(conn: sqlite3.Connection, seller: str) -> list[dict[str, Any]]:
    """All sales of one seller. The name is a bound parameter, never pasted into SQL.

    >>> conn = connect(); create_schema(conn)
    >>> sales_of_seller(conn, "x' OR '1'='1")
    []
    >>> conn.close()
    """
    return _as_dicts(
        conn.execute(
            """
            SELECT v.data, p.nome AS produto, v.quantidade, v.preco_unitario
              FROM vendas v
              JOIN vendedores s ON s.id = v.vendedor_id
              JOIN produtos p   ON p.id = v.produto_id
             WHERE s.nome = ?
             ORDER BY v.data, v.id
            """,
            (seller,),
        )
    )
