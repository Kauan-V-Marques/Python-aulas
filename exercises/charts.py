"""Lesson 6: charts with matplotlib.

The functions build a ``Figure`` object directly instead of using the global
``pyplot`` state. That keeps them safe to call from scripts, tests and
servers (no window is opened and figures don't leak between calls), and the
caller decides whether to show, save or embed the chart.

Chart choices follow simple rules: bars start at zero, the value that
matters is highlighted and every other bar is muted, and labels carry the
numbers so the reader doesn't need to read the axis.
"""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

import pandas as pd
from matplotlib.figure import Figure

HIGHLIGHT = "#1f6feb"
MUTED = "#b6c2cf"
TARGET = "#d1242f"


def _money(value: float) -> str:
    """Short money label: ``R$ 35.0k`` or ``R$ 950``.

    >>> _money(35020.7), _money(950)
    ('R$ 35.0k', 'R$ 950')
    """
    return f"R$ {value / 1000:.1f}k" if abs(value) >= 1000 else f"R$ {value:.0f}"


def plot_monthly_revenue(
    months: Sequence[str],
    revenue: Sequence[float],
    target: float | None = None,
    path: str | Path | None = None,
) -> Figure:
    """Bar chart of revenue per month with the best month highlighted.

    Draws a dashed line at ``target`` when given, and saves a PNG to ``path``
    when given. Returns the figure.
    """
    if len(months) != len(revenue):
        raise ValueError("months and revenue must have the same length")
    if not months:
        raise ValueError("nothing to plot")

    best = max(range(len(revenue)), key=revenue.__getitem__)
    colors = [HIGHLIGHT if i == best else MUTED for i in range(len(revenue))]

    fig = Figure(figsize=(8, 4.5), layout="constrained")
    ax = fig.add_subplot()
    bars = ax.bar(list(months), list(revenue), color=colors)
    ax.bar_label(bars, labels=[_money(v) for v in revenue], padding=3, fontsize=9)
    if target is not None:
        ax.axhline(target, color=TARGET, linestyle="--", linewidth=1.2, label="target")
        ax.legend(frameon=False, loc="upper left")
    ax.set_title(f"Monthly revenue: best month {months[best]}", loc="left", fontweight="bold")
    ax.set_ylabel("Revenue (R$)")
    ax.set_ylim(0, max(max(revenue), target or 0) * 1.15)
    ax.spines[["top", "right"]].set_visible(False)

    if path is not None:
        fig.savefig(path, dpi=120)
    return fig


def plot_revenue_by_region(pivot: pd.DataFrame, path: str | Path | None = None) -> Figure:
    """Horizontal stacked bars: revenue per region split by product.

    Accepts the table from :func:`exercises.cleaning.revenue_pivot` (the
    ``Total`` row and column are ignored). Regions are sorted by revenue.
    """
    table = pivot.drop(index="Total", columns="Total", errors="ignore")
    if table.empty:
        raise ValueError("nothing to plot")
    table = table.loc[table.sum(axis=1).sort_values().index]

    fig = Figure(figsize=(8, 4.5), layout="constrained")
    ax = fig.add_subplot()
    left = pd.Series(0.0, index=table.index)
    for product in table.columns:
        ax.barh(table.index, table[product], left=left, label=str(product))
        left = left + table[product]
    for y, total in enumerate(left):
        ax.text(total, y, f" {_money(total)}", va="center", fontsize=9)
    ax.set_title("Revenue by region and product", loc="left", fontweight="bold")
    ax.set_xlabel("Revenue (R$)")
    ax.set_xlim(0, left.max() * 1.15)
    ax.legend(frameon=False, ncols=min(len(table.columns), 5), loc="lower right", fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)

    if path is not None:
        fig.savefig(path, dpi=120)
    return fig
