import io
import json
import urllib.error
from datetime import datetime, timezone

import pytest

from exercises import api


class FakeResponse(io.BytesIO):
    """Stands in for the object returned by urlopen (a context manager with read())."""

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class FakeOpener:
    """Returns (or raises) the queued outcomes in order and records each call."""

    def __init__(self, *outcomes):
        self.outcomes = list(outcomes)
        self.calls = []

    def __call__(self, request, timeout):
        self.calls.append((request, timeout))
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        body = outcome if isinstance(outcome, bytes) else json.dumps(outcome).encode()
        return FakeResponse(body)


def http_error(code):
    return urllib.error.HTTPError("https://x", code, "error", {}, None)


QUOTE = {
    "USDBRL": {
        "code": "USD",
        "codein": "BRL",
        "name": "Dólar Americano/Real Brasileiro",
        "bid": "5.4321",
        "timestamp": "1704067200",
    }
}


def no_sleep(_seconds):
    pass


def test_fetch_json_decodes_and_sends_timeout_and_user_agent():
    opener = FakeOpener({"ok": True})
    assert api.fetch_json("https://example.test/a", opener=opener, timeout=3) == {"ok": True}
    request, timeout = opener.calls[0]
    assert timeout == 3
    assert request.get_header("User-agent") == api.USER_AGENT


def test_fetch_json_retries_temporary_failures_with_backoff():
    waits = []
    opener = FakeOpener(http_error(503), urllib.error.URLError("reset"), {"ok": 1})
    assert api.fetch_json("https://x", opener=opener, backoff=0.5, sleep=waits.append) == {"ok": 1}
    assert len(opener.calls) == 3
    assert waits == [0.5, 1.0]


def test_fetch_json_retries_rate_limit_and_timeouts():
    opener = FakeOpener(http_error(429), TimeoutError(), {"ok": 2})
    assert api.fetch_json("https://x", opener=opener, sleep=no_sleep) == {"ok": 2}


def test_fetch_json_gives_up_after_the_last_attempt():
    opener = FakeOpener(http_error(500), http_error(502))
    with pytest.raises(api.ApiError, match="after 2 attempts"):
        api.fetch_json("https://x", opener=opener, retries=2, sleep=no_sleep)


def test_fetch_json_does_not_retry_client_errors():
    opener = FakeOpener(http_error(404), {"never": "used"})
    with pytest.raises(api.ApiError, match="HTTP 404"):
        api.fetch_json("https://x", opener=opener, sleep=no_sleep)
    assert len(opener.calls) == 1


def test_fetch_json_rejects_invalid_json():
    with pytest.raises(api.ApiError, match="invalid JSON"):
        api.fetch_json("https://x", opener=FakeOpener(b"<html>"), sleep=no_sleep)


def test_fetch_json_needs_at_least_one_attempt():
    with pytest.raises(ValueError):
        api.fetch_json("https://x", retries=0)


def test_get_exchange_rate_parses_the_quote():
    opener = FakeOpener(QUOTE)
    rate = api.get_exchange_rate(" usd-brl ", opener=opener)
    assert rate == api.ExchangeRate("USD", "BRL", 5.4321, datetime(2024, 1, 1, tzinfo=timezone.utc))
    assert opener.calls[0][0].full_url == "https://economia.awesomeapi.com.br/json/last/USD-BRL"
    assert rate.convert(100) == 543.21
    assert rate.invert().convert(543.21) == pytest.approx(100, abs=0.01)


@pytest.mark.parametrize("pair", ["USDBRL", "US-BRL", "", "USD-BRL-EUR"])
def test_get_exchange_rate_validates_the_pair_before_calling(pair):
    opener = FakeOpener()
    with pytest.raises(ValueError):
        api.get_exchange_rate(pair, opener=opener)
    assert opener.calls == []


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"USDBRL": {"code": "USD"}},
        {"USDBRL": {**QUOTE["USDBRL"], "bid": "n/a"}},
        {"USDBRL": None},
    ],
)
def test_unexpected_exchange_payload_raises_api_error(payload):
    with pytest.raises(api.ApiError, match="unexpected"):
        api.parse_exchange_rate(payload, "USD-BRL")


def test_get_address():
    payload = {
        "cep": "01310100",
        "state": "SP",
        "city": "São Paulo",
        "neighborhood": "Bela Vista",
        "street": "Avenida Paulista",
    }
    opener = FakeOpener(payload)
    address = api.get_address("01310-100", opener=opener)
    assert address == {
        "cep": "01310100",
        "rua": "Avenida Paulista",
        "bairro": "Bela Vista",
        "cidade": "São Paulo",
        "uf": "SP",
    }
    assert opener.calls[0][0].full_url.endswith("/cep/v1/01310100")


def test_get_address_tolerates_missing_street_but_not_missing_city():
    assert (
        api.get_address(
            "01310100", opener=FakeOpener({"cep": "01310100", "city": "X", "state": "SP"})
        )["rua"]
        == ""
    )
    with pytest.raises(api.ApiError):
        api.get_address("01310100", opener=FakeOpener({"cep": "01310100"}))


@pytest.mark.parametrize("cep", ["1234567", "123456789", "abcdefgh"])
def test_invalid_cep_is_refused_without_a_request(cep):
    opener = FakeOpener()
    with pytest.raises(ValueError, match="8 digits"):
        api.get_address(cep, opener=opener)
    assert opener.calls == []
