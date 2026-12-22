"""Capstone: a small end-to-end data pipeline, ``python -m exercises.pipeline``.

    raw CSV --clean (pandas)--> clean rows --load (sqlite3)--> SQL queries
                                     \\--> charts (matplotlib)

Every step is a function from the previous lessons; this module only wires
them together and prints a report. Optionally converts the total revenue to
another currency with a rate given on the command line or fetched from the
exchange rate API (``--fetch-rate``, needs internet).
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from pathlib import Path

from exercises import api, charts, cleaning, database

DEFAULT_CSV = Path(__file__).resolve().parent.parent / "data" / "vendas_2024_bruto.csv"


def run(
    csv_path: str | Path = DEFAULT_CSV,
    db_path: str | Path = ":memory:",
    chart_dir: str | Path | None = None,
    usd_rate: float | None = None,
) -> list[str]:
    """Run the whole pipeline and return the report lines."""
    result = cleaning.clean_sales(cleaning.read_raw_sales(csv_path))

    conn = database.connect(db_path)
    try:
        database.create_schema(conn)
        loaded = database.load_sales(conn, result.clean.to_dict("records"))
        months = database.monthly_revenue(conn)
        sellers = database.revenue_by_seller(conn)
        regions = database.best_product_by_region(conn)
    finally:
        conn.close()

    report = result.report
    lines = [
        "== Cleaning ==",
        f"Rows read: {report['rows_read']} | rejected: {report['rejected']}"
        f" | duplicates removed: {report['duplicates_removed']} | clean: {report['rows_clean']}",
    ]
    for reason, count in result.rejected["motivo"].value_counts().sort_index().items():
        lines.append(f"  rejected ({reason}): {count}")

    lines += ["== Database ==", f"Rows loaded into SQLite: {loaded}", "Monthly revenue:"]
    for row in months:
        growth = "" if row["crescimento"] is None else f" ({row['crescimento']:+.1%})"
        lines.append(
            f"  {row['mes']}: {row['receita']:>10,.2f}  running {row['acumulado']:>11,.2f}{growth}"
        )
    top = sellers[0]
    lines.append(
        f"Top seller: {top['vendedor']} with {top['receita']:,.2f} in {top['vendas']} sales"
    )
    lines.append("Best product by region:")
    lines += [f"  {r['regiao']}: {r['produto']} ({r['receita']:,.2f})" for r in regions]

    total = round(float(result.clean["receita"].sum()), 2)
    lines.append(f"Total revenue: R$ {total:,.2f}")
    if usd_rate is not None:
        converted = total / usd_rate
        lines.append(f"Total revenue: US$ {converted:,.2f} (rate {usd_rate:.4f} BRL per USD)")

    if chart_dir is not None:
        folder = Path(chart_dir)
        folder.mkdir(parents=True, exist_ok=True)
        monthly = cleaning.monthly_summary(result.clean)
        charts.plot_monthly_revenue(
            list(monthly["mes"]), list(monthly["receita"]), path=folder / "receita_mensal.png"
        )
        charts.plot_revenue_by_region(
            cleaning.revenue_pivot(result.clean), path=folder / "receita_por_regiao.png"
        )
        lines.append(f"Charts saved to {folder}")
    return lines


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m exercises.pipeline", description=__doc__.split("\n")[0]
    )
    parser.add_argument("csv", nargs="?", default=str(DEFAULT_CSV), help="raw sales CSV (;)")
    parser.add_argument("--db", default=":memory:", help="SQLite file (default: in memory)")
    parser.add_argument("--charts", metavar="DIR", help="folder where the PNG charts are saved")
    rate = parser.add_mutually_exclusive_group()
    rate.add_argument("--usd-rate", type=float, help="BRL per USD used to convert the total")
    rate.add_argument("--fetch-rate", action="store_true", help="fetch today's USD-BRL rate")
    args = parser.parse_args(argv)

    if not Path(args.csv).is_file():
        parser.error(f"file not found: {args.csv}")
    if args.usd_rate is not None and args.usd_rate <= 0:
        parser.error("--usd-rate must be positive")

    usd_rate = args.usd_rate
    if args.fetch_rate:
        try:
            usd_rate = api.get_exchange_rate("USD-BRL").bid
        except api.ApiError as error:
            parser.exit(1, f"could not fetch the exchange rate: {error}\n")

    print("\n".join(run(args.csv, args.db, args.charts, usd_rate)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
