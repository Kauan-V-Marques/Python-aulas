"""String exercises from part 2, refactored into pure functions.

The notebook read e-mail parts with fixed slices such as ``email[11:15]``,
which only worked for one specific address. These helpers split on ``@``
instead, so they work for any e-mail.
"""

from __future__ import annotations


def email_domain(email: str) -> str:
    """Return the domain of an e-mail address, e.g. ``"gmail.com"``.

    Raises ``ValueError`` if the address does not look like ``user@domain``.
    """
    user, sep, domain = email.strip().rpartition("@")
    if not sep or not user or not domain:
        raise ValueError(f"invalid e-mail address: {email!r}")
    return domain.lower()


def email_provider(email: str) -> str:
    """Return the provider name of an e-mail, e.g. ``"gmail"`` for ``a@gmail.com.br``."""
    return email_domain(email).split(".")[0]


def looks_like_email(text: str) -> bool:
    """Basic e-mail check used in the notebook (``'@' in text``), made a bit stricter.

    Requires exactly one ``@``, a non-empty user part and a dot in the domain.
    """
    text = text.strip()
    if text.count("@") != 1 or " " in text:
        return False
    user, domain = text.split("@")
    return bool(user) and "." in domain.strip(".")


def financial_summary(revenue: float, cost: float) -> str:
    """Return a one-line summary with revenue, profit and margin (part 2, ``format``).

    Uses the format specifiers studied in the notebook: ``:,`` for thousands,
    ``:+`` for the sign of the profit and ``:.1%`` for the margin.
    """
    if revenue <= 0:
        raise ValueError("revenue must be positive to compute a margin")
    profit = revenue - cost
    margin = profit / revenue
    return f"Revenue {revenue:,.2f} | Profit {profit:+,.2f} | Margin {margin:.1%}"
