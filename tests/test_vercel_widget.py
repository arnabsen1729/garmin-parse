import importlib.util
import json
import threading
from datetime import datetime
from http.server import HTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen

import pytest

from garmin_parse.decoy import build_decoy

SECRET = "s" * 32
spec = importlib.util.spec_from_file_location("vercel_widget", Path(__file__).parents[1] / "site/api/[name].py")
endpoint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(endpoint)


@pytest.fixture
def url(monkeypatch):
    monkeypatch.setenv("WIDGET_SECRET_NAME", SECRET)
    server = HTTPServer(("127.0.0.1", 0), endpoint.handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}/api/"
    server.shutdown()
    server.server_close()


@pytest.mark.parametrize(("hour", "minute", "seconds"), [(0, 0, 25201), (6, 59, 61), (7, 0, 60), (23, 59, 60)])
def test_answers_are_kept_overnight_and_for_a_minute_by_day(hour, minute, seconds):
    assert endpoint.cache_seconds(datetime(2027, 1, 2, hour, minute, tzinfo=endpoint.INDIA)) == seconds


def test_serves_the_summary(monkeypatch, url):
    monkeypatch.setattr(endpoint, "fetch_summary", lambda today, **_: {"steps": [], "runs": []})
    with urlopen(url + SECRET) as response:
        assert json.load(response) == {"steps": [], "runs": []}
        assert "s-maxage=" in response.headers["Cache-Control"]


def test_failure_is_not_cached_and_hides_the_reason(monkeypatch, url):
    def fail(today, **_):
        raise RuntimeError("secret detail")

    monkeypatch.setattr(endpoint, "fetch_summary", fail)
    with pytest.raises(HTTPError) as error:
        urlopen(url + SECRET)
    assert error.value.code == 502
    assert error.value.headers["Cache-Control"] == "no-store"
    assert b"secret" not in error.value.read()


@pytest.mark.parametrize("name", ["widget", "health-7f3a", SECRET[:-1], SECRET + "s", "%F0%9F%8F%83"])
def test_other_addresses_serve_steady_made_up_data(monkeypatch, url, name):
    monkeypatch.setattr(endpoint, "fetch_summary", lambda *_, **__: pytest.fail("called Garmin"))
    first, again = (json.load(urlopen(url + name)) for _ in range(2))
    assert first.pop("updated_at") <= again.pop("updated_at")
    assert first["runs"] == again["runs"] and first["health"]["sleep"] == again["health"]["sleep"]
    assert first["runs"] != json.load(urlopen(url + "another"))["runs"]


@pytest.mark.parametrize("secret", ["", "short"])
def test_without_a_secret_nothing_is_served(monkeypatch, url, secret):
    monkeypatch.setenv("WIDGET_SECRET_NAME", secret)
    with pytest.raises(HTTPError) as error:
        urlopen(url + "widget")
    assert error.value.code == 503


def test_decoys_look_like_real_data_at_any_hour():
    for seed in range(300):
        today = build_decoy(str(seed), datetime(2027, 1, 2, seed % 24, 30))
        assert set(today) == {"updated_at", "steps", "runs", "health"}
        assert len(today["steps"]) == len(today["health"]["resting_hr"]) == 7
        assert all(3 <= run["km"] <= 21 and 280 < run["seconds"] / run["km"] < 480 for run in today["runs"])
        assert 5 <= today["health"]["body_battery"]["value"] <= 98
        # Yesterday's answer must agree with today's about the past.
        before = build_decoy(str(seed), datetime(2027, 1, 1, 23, 59))
        assert [run for run in today["runs"] if run["date"] < "2027-01-02"] == before["runs"]
