import json
from datetime import date
from unittest.mock import MagicMock

import garmin_personal_api
from typer.testing import CliRunner

from garmin_parse import cli, widget


def activity(day, metres, kind="running"):
    return {"activityId": 7, "startTimeLocal": f"{day} 06:30:00", "distance": metres, "duration": 1800.4, "activityType": {"typeKey": kind}}


def test_summary_covers_week_of_steps_and_runs_since_last_month(monkeypatch):
    monkeypatch.setattr(widget, "PAGE_SIZE", 2)
    client = MagicMock()
    client.get_daily_steps.return_value = [
        {"calendarDate": "2026-12-31", "totalSteps": 9000, "stepGoal": 8000},
        {"calendarDate": "2027-01-01", "totalSteps": None, "stepGoal": 8000},
    ]
    client.search_activities.side_effect = [
        [activity("2027-01-01", 5004), activity("2026-12-30", 30000, "cycling")],
        [activity("2026-12-01", None, "treadmill_running")],
    ]

    result = widget.build_summary(client, date(2027, 1, 1))

    client.get_daily_steps.assert_called_once_with(date(2026, 12, 26), date(2027, 1, 1))
    first, second = client.search_activities.call_args_list
    assert first.kwargs["start_date"] == date(2026, 12, 1)
    assert (first.kwargs["start"], second.kwargs["start"]) == (0, 2)
    assert result["steps"] == [{"date": "2026-12-31", "steps": 9000, "goal": 8000}]
    assert result["runs"] == [{"id": "7", "date": "2027-01-01", "km": 5.0, "seconds": 1800}, {"id": "7", "date": "2026-12-01", "km": 0.0, "seconds": 1800}]


def health_client():
    client = MagicMock()
    client.get_daily_steps.return_value = []
    client.search_activities.return_value = [
        activity("2026-12-20", 8000) | {"averageHR": 140.0},
        activity("2027-01-01", 10000) | {"averageHR": 151.6},
        activity("2027-01-02", 20000, "cycling") | {"averageHR": 120.0},
    ]
    client.get_daily_summaries.return_value = {"data": [
        {"calendarDate": "2027-01-02", "heartRate": {}, "bodyBattery": {}},
        {"calendarDate": "2027-01-01", "heartRate": {"restingValue": 52}, "bodyBattery": {"latestValue": 0}},
    ]}
    client.get_daily_sleep_summaries.return_value = [
        {"calendarDate": "2027-01-02", "sleepTimeSeconds": None},
        {"calendarDate": "2027-01-01", "sleepTimeSeconds": 25200, "sleepScores": {"overall": {"value": 81}}},
    ]
    client.get_daily_vo2_max.return_value = [{"generic": {"calendarDate": "2026-12-20", "vo2MaxValue": 48.0}}, {"generic": None}]
    return client


def test_health_uses_the_newest_value_of_each_kind():
    assert widget.build_summary(health_client(), date(2027, 1, 2), health=True)["health"] == {
        "resting_hr": [{"date": "2027-01-01", "bpm": 52}],
        "body_battery": {"date": "2027-01-01", "value": 0},
        "sleep": {"date": "2027-01-01", "seconds": 25200, "score": 81},
        "vo2_max": 48,
        "last_run_bpm": 152,
    }


def test_health_without_any_data_is_empty():
    client = health_client()
    client.search_activities.return_value = client.get_daily_sleep_summaries.return_value = client.get_daily_vo2_max.return_value = []
    client.get_daily_summaries.return_value = {"data": []}
    assert widget.build_summary(client, date(2027, 1, 2), health=True)["health"] == {
        "resting_hr": [], "body_battery": None, "sleep": None, "vo2_max": None, "last_run_bpm": None,
    }


def test_health_is_left_out_unless_asked_for():
    assert "health" not in widget.build_summary(health_client(), date(2027, 1, 2))


def test_cli_failure_keeps_the_last_summary(monkeypatch, tmp_path):
    out = tmp_path / "summary.json"
    out.write_text("old")
    monkeypatch.setenv("GARMIN_PERSONAL_API_KEY", "")
    result = CliRunner().invoke(cli.app, ["widget-summary", "--out", str(out)])
    assert result.exit_code == 1
    assert out.read_text() == "old"


def test_cli_writes_summary(monkeypatch, tmp_path):
    monkeypatch.setenv("GARMIN_PERSONAL_API_KEY", "key")
    monkeypatch.setattr(garmin_personal_api, "PersonalApiAuthenticator", MagicMock())
    client = MagicMock()
    client.__enter__.return_value = client
    client.get_daily_steps.return_value = []
    client.search_activities.return_value = []
    monkeypatch.setattr(garmin_personal_api, "GarminPersonalApiClient", lambda token: client)
    out = tmp_path / "summary.json"
    result = CliRunner().invoke(cli.app, ["widget-summary", "--out", str(out)])
    assert result.exit_code == 0, result.output
    assert json.loads(out.read_text())["runs"] == []
