from types import SimpleNamespace

import pytest

from synmerco import Synmerco


@pytest.mark.parametrize(
    ("method", "transport"),
    [("GET", "get"), ("POST", "post"), ("DELETE", "delete")],
)
def test_request_applies_timeout_override(monkeypatch, method, transport):
    observed = {}

    def fake_request(*args, **kwargs):
        observed.update(kwargs)
        return SimpleNamespace(status_code=200, text="{}", json=lambda: {})

    monkeypatch.setattr(f"synmerco.client.requests.{transport}", fake_request)
    client = Synmerco(api_key="test-key", timeout=30)

    client._request(method, "/test", timeout=5)

    assert observed["timeout"] == 5
