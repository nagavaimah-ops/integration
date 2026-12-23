from types import SimpleNamespace

import pytest

from synmerco import Synmerco


@pytest.mark.parametrize(
    ("method", "transport"),
    [("GET", "get"), ("POST", "post"), ("DELETE", "delete")],
)
@pytest.mark.parametrize(("timeout", "expected"), [(None, 30), (5, 5)])
def test_request_uses_configured_or_overridden_timeout(monkeypatch, method, transport, timeout, expected):
    observed = {}

    def fake_request(*args, **kwargs):
        observed.update(kwargs)
        return SimpleNamespace(status_code=200, text="{}", json=lambda: {})

    monkeypatch.setattr(f"synmerco.client.requests.{transport}", fake_request)
    client = Synmerco(api_key="test-key", timeout=30)

    client._request(method, "/test", timeout=timeout)

    assert observed["timeout"] == expected


def test_list_intents_browses_without_authentication(monkeypatch):
    observed = {}

    def fake_get(url, **kwargs):
        observed.update(url=url, **kwargs)
        return SimpleNamespace(status_code=200, text="{}", json=lambda: {"intents": []})

    monkeypatch.setattr("synmerco.client.requests.get", fake_get)
    client = Synmerco(api_key="test-key", base_url="https://example.test")

    assert client.list_intents(capability="research") == {"intents": []}
    assert observed["url"] == "https://example.test/v1/intents?limit=20&capability=research"
    assert "Authorization" not in observed["headers"]
