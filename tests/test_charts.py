import pytest
from matplotlib.colors import to_hex
from matplotlib.figure import Figure

from exercises.charts import HIGHLIGHT, MUTED, plot_monthly_revenue, plot_revenue_by_region
from exercises.cleaning import revenue_pivot

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def test_monthly_chart_highlights_the_best_month(tmp_path):
    path = tmp_path / "monthly.png"
    fig = plot_monthly_revenue(["jan", "fev", "mar"], [100, 300, 200], target=250, path=path)

    assert isinstance(fig, Figure)
    ax = fig.axes[0]
    colors = [to_hex(bar.get_facecolor()) for bar in ax.patches]
    assert colors == [MUTED, HIGHLIGHT, MUTED]
    assert "best month fev" in ax.get_title(loc="left")
    assert [line.get_ydata()[0] for line in ax.get_lines()] == [250]
    assert ax.get_ylim()[0] == 0
    assert path.read_bytes().startswith(PNG_SIGNATURE)


def test_monthly_chart_labels_values_and_works_without_target():
    fig = plot_monthly_revenue(["jan", "fev"], [950, 35020.7])
    labels = [text.get_text() for text in fig.axes[0].texts]
    assert labels == ["R$ 950", "R$ 35.0k"]
    assert fig.axes[0].get_lines() == []


@pytest.mark.parametrize(("months", "revenue"), [(["jan"], [1, 2]), ([], [])])
def test_monthly_chart_rejects_bad_input(months, revenue):
    with pytest.raises(ValueError):
        plot_monthly_revenue(months, revenue)


def test_region_chart_from_the_pivot(cleaned, tmp_path):
    path = tmp_path / "regions.png"
    pivot = revenue_pivot(cleaned.clean)
    fig = plot_revenue_by_region(pivot, path=path)

    ax = fig.axes[0]
    regions = [label.get_text() for label in ax.get_yticklabels()]
    assert regions[-1] == "Sul"  # biggest region on top
    assert "Total" not in regions
    products = 5
    assert len(ax.patches) == products * len(regions)
    assert path.read_bytes().startswith(PNG_SIGNATURE)


def test_region_chart_rejects_an_empty_table(cleaned):
    empty = revenue_pivot(cleaned.clean).iloc[0:0, 0:0]
    with pytest.raises(ValueError):
        plot_revenue_by_region(empty)
