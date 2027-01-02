import importlib.util
import json
import threading
from datetime import datetime
from http.server import HTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen

import pytest

spec = importlib.util.spec_from_file_location("vercel_widget", Path(__file__).parents[1] / "site/api/widget.py")
endpoint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(endpoint)


@pytest.fixture
def url():
    server = HTTPServer(("127.0.0.1", 0), endpoint.handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}/api/widget"
    server.shutdown()
    server.server_close()


@pytest.mark.parametrize(("hour", "minute", "seconds"), [(0, 0, 25201), (6, 59, 61), (7, 0, 60), (23, 59, 60)])
def test_answers_are_kept_overnight_and_for_a_minute_by_day(hour, minute, seconds):
    assert endpoint.cache_seconds(datetime(2027, 1, 2, hour, minute, tzinfo=endpoint.INDIA)) == seconds


def test_serves_the_summary(monkeypatch, url):
    monkeypatch.setattr(endpoint, "fetch_summary", lambda today, **_: {"steps": [], "runs": []})
    with urlopen(url) as response:
        assert json.load(response) == {"steps": [], "runs": []}
        assert "s-maxage=" in response.headers["Cache-Control"]


def test_failure_is_not_cached_and_hides_the_reason(monkeypatch, url):
    def fail(today, **_):
        raise RuntimeError("secret detail")

    monkeypatch.setattr(endpoint, "fetch_summary", fail)
    with pytest.raises(HTTPError) as error:
        urlopen(url)
    assert error.value.code == 502
    assert error.value.headers["Cache-Control"] == "no-store"
    assert b"secret" not in error.value.read()


def test_query_strings_never_reach_garmin(monkeypatch, url):
    monkeypatch.setattr(endpoint, "fetch_summary", lambda *_, **__: pytest.fail("called Garmin"))
    with pytest.raises(HTTPError) as error:
        urlopen(url + "?x=1")
    assert error.value.code == 404
