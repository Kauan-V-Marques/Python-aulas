import pytest

from exercises.text import email_domain, email_provider, financial_summary, looks_like_email


@pytest.mark.parametrize(
    ("email", "domain"),
    [
        ("lira@gmail.com", "gmail.com"),
        ("  Kauan@Yahoo.com.br ", "yahoo.com.br"),
    ],
)
def test_email_domain(email, domain):
    assert email_domain(email) == domain


@pytest.mark.parametrize("email", ["lira.gmail.com", "@gmail.com", "lira@"])
def test_email_domain_rejects_invalid(email):
    with pytest.raises(ValueError):
        email_domain(email)


def test_email_provider():
    assert email_provider("lira@yahoo.com.br") == "yahoo"


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("lira@gmail.com", True),
        ("lira.gmail.com", False),
        ("li ra@gmail.com", False),
        ("a@@gmail.com", False),
        ("lira@gmail", False),
    ],
)
def test_looks_like_email(text, expected):
    assert looks_like_email(text) is expected


def test_financial_summary_formats_values():
    assert financial_summary(1300, 500) == "Revenue 1,300.00 | Profit +800.00 | Margin 61.5%"


def test_financial_summary_shows_negative_profit():
    assert "Profit -230.00" in financial_summary(270, 500)


def test_financial_summary_rejects_zero_revenue():
    with pytest.raises(ValueError):
        financial_summary(0, 100)


@pytest.mark.parametrize("value", [None, 42, ["a@b.com"]])
def test_looks_like_email_handles_non_strings(value):
    assert looks_like_email(value) is False


def test_email_domain_rejects_non_strings():
    with pytest.raises(TypeError):
        email_domain(None)


def test_email_domain_uses_the_last_at_sign():
    # rpartition keeps everything after the last "@" as the domain
    assert email_domain("weird@name@gmail.com") == "gmail.com"


def test_financial_summary_with_large_values_and_zero_cost():
    assert financial_summary(1_234_567.891, 0) == (
        "Revenue 1,234,567.89 | Profit +1,234,567.89 | Margin 100.0%"
    )
