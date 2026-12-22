"""Lesson 5: consuming a public REST API with the standard library.

Two free Brazilian APIs are used as examples: the AwesomeAPI exchange rates
(``economia.awesomeapi.com.br``) and the BrasilAPI postal code lookup
(``brasilapi.com.br``). Only ``urllib`` and ``json`` are needed.

What a robust client does, and this module shows:

- validates the input **before** spending a network call;
- sets a timeout, so a slow server can't hang the program;
- retries temporary failures (connection errors, HTTP 429 and 5xx) with
  exponential backoff, but fails fast on client errors such as 404;
- checks that the response has the fields it needs and converts them to
  proper types (``float``, ``datetime``) in one place.

The network call is injected (``opener``), so the tests replace it with a
fake and never touch the internet.
"""

from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

EXCHANGE_URL = "https://economia.awesomeapi.com.br/json/last/{pair}"
CEP_URL = "https://brasilapi.com.br/api/cep/v1/{cep}"
RETRY_STATUS = {429, 500, 502, 503, 504}
USER_AGENT = "python-aulas-lesson/1.0"

Opener = Callable[..., Any]


class ApiError(RuntimeError):
    """The API could not be reached or returned something unusable."""


def fetch_json(
    url: str,
    *,
    timeout: float = 10,
    retries: int = 3,
    backoff: float = 0.5,
    opener: Opener = urllib.request.urlopen,
    sleep: Callable[[float], None] = time.sleep,
) -> Any:
    """GET ``url`` and decode the JSON body, retrying temporary failures.

    Waits ``backoff``, ``2 * backoff``, ``4 * backoff``... between attempts.
    Raises :class:`ApiError` for a client error (4xx other than 429), invalid
    JSON or when every attempt failed.
    """
    if retries < 1:
        raise ValueError("retries must be at least 1")
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    last_error: Exception | None = None
    for attempt in range(retries):
        if attempt:
            sleep(backoff * 2 ** (attempt - 1))
        try:
            with opener(request, timeout=timeout) as response:
                body = response.read()
        except urllib.error.HTTPError as error:
            if error.code not in RETRY_STATUS:
                raise ApiError(f"HTTP {error.code} for {url}") from error
            last_error = error
        except (urllib.error.URLError, TimeoutError) as error:
            last_error = error
        else:
            try:
                return json.loads(body)
            except json.JSONDecodeError as error:
                raise ApiError(f"invalid JSON from {url}") from error
    raise ApiError(f"giving up on {url} after {retries} attempts: {last_error}")


@dataclass(frozen=True)
class ExchangeRate:
    """One quote: how many ``target`` units one ``source`` unit buys."""

    source: str
    target: str
    bid: float
    quoted_at: datetime

    def convert(self, amount: float) -> float:
        """Convert ``amount`` in ``source`` currency to ``target``.

        >>> rate = ExchangeRate("USD", "BRL", 5.0, datetime(2024, 1, 1, tzinfo=timezone.utc))
        >>> rate.convert(10), rate.invert().convert(10)
        (50.0, 2.0)
        """
        return round(amount * self.bid, 2)

    def invert(self) -> ExchangeRate:
        """The opposite quote (``BRL -> USD`` from ``USD -> BRL``)."""
        return ExchangeRate(self.target, self.source, 1 / self.bid, self.quoted_at)


def parse_exchange_rate(payload: dict[str, Any], pair: str) -> ExchangeRate:
    """Build an :class:`ExchangeRate` from the AwesomeAPI response for ``pair``."""
    key = pair.replace("-", "")
    try:
        quote = payload[key]
        bid = float(quote["bid"])
        quoted_at = datetime.fromtimestamp(int(quote["timestamp"]), tz=timezone.utc)
        return ExchangeRate(quote["code"], quote["codein"], bid, quoted_at)
    except (KeyError, TypeError, ValueError) as error:
        raise ApiError(f"unexpected exchange rate payload for {pair}") from error


def get_exchange_rate(pair: str = "USD-BRL", **fetch_options: Any) -> ExchangeRate:
    """Latest quote for a currency pair such as ``USD-BRL`` or ``EUR-BRL``."""
    pair = pair.strip().upper()
    if not re.fullmatch(r"[A-Z]{3}-[A-Z]{3}", pair):
        raise ValueError(f"currency pair must look like USD-BRL (got {pair!r})")
    payload = fetch_json(EXCHANGE_URL.format(pair=pair), **fetch_options)
    return parse_exchange_rate(payload, pair)


def normalize_cep(cep: str) -> str:
    """Keep the 8 digits of a Brazilian postal code (CEP).

    >>> normalize_cep("01310-100")
    '01310100'
    """
    digits = re.sub(r"\D", "", cep)
    if len(digits) != 8:
        raise ValueError(f"a CEP has 8 digits (got {cep!r})")
    return digits


def get_address(cep: str, **fetch_options: Any) -> dict[str, str]:
    """Street, neighborhood, city and state for a CEP (BrasilAPI)."""
    payload = fetch_json(CEP_URL.format(cep=normalize_cep(cep)), **fetch_options)
    try:
        return {
            "cep": payload["cep"],
            "rua": payload.get("street") or "",
            "bairro": payload.get("neighborhood") or "",
            "cidade": payload["city"],
            "uf": payload["state"],
        }
    except (KeyError, TypeError) as error:
        raise ApiError(f"unexpected CEP payload for {cep}") from error
