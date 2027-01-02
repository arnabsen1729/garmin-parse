"""Build the small summary that the iOS widget reads, from Garmin's official Personal API."""
from __future__ import annotations

import time
from datetime import date, timedelta
from typing import Any

from garmin_parse.schema import is_running

PAGE_SIZE = 100


def build_summary(client: Any, today: date, *, health: bool = False) -> dict[str, Any]:
    """Return daily steps for the last 7 days and runs since the start of last month.

    Heart rate, sleep, Body Battery and VO2 max are added only when asked for.
    """
    steps = client.get_daily_steps(today - timedelta(days=6), today)
    since = (today.replace(day=1) - timedelta(days=1)).replace(day=1)
    activities: list[dict[str, Any]] = []
    while True:
        page = client.search_activities(
            start=len(activities), limit=PAGE_SIZE, start_date=since, end_date=today
        )
        if not isinstance(page, list):
            raise ValueError("Garmin returned an unexpected activity list")
        activities += page
        if len(page) < PAGE_SIZE:
            break
    summary = {
        "updated_at": int(time.time() * 1000),
        # A day that has not synced yet has no count; leave it out rather than show zero.
        "steps": [
            {"date": day["calendarDate"], "steps": day["totalSteps"], "goal": day.get("stepGoal")}
            for day in steps
            if day["totalSteps"] is not None
        ],
        "runs": [
            {
                "id": str(run["activityId"]),
                "date": run["startTimeLocal"][:10],
                "km": round((run.get("distance") or 0) / 1000, 2),
                "seconds": round(run.get("movingDuration") or run.get("duration") or 0),
            }
            for run in activities
            if is_running(run["activityType"]["typeKey"])
        ],
    }
    if health:
        summary["health"] = build_health(client, today)
        last = max(
            (run for run in activities if is_running(run["activityType"]["typeKey"])),
            key=lambda run: run["startTimeLocal"],
            default={},
        )
        summary["health"]["last_run_bpm"] = round(last["averageHR"]) if last.get("averageHR") else None
    return summary


def build_health(client: Any, today: date) -> dict[str, Any]:
    """Return the newest sleep, Body Battery and VO2 max, and a week of resting heart rate."""
    week = today - timedelta(days=6)
    days = sorted(client.get_daily_summaries(week, today)["data"], key=lambda day: day["calendarDate"])
    nights = sorted(client.get_daily_sleep_summaries(week, today) or [], key=lambda night: night["calendarDate"])
    # Garmin records VO2 max only on days with a suitable run.
    levels = [
        level["generic"]
        for level in client.get_daily_vo2_max(today - timedelta(days=89), today) or []
        if (level.get("generic") or {}).get("vo2MaxValue")
    ]
    battery = [
        {"date": day["calendarDate"], "value": value}
        for day in days
        if (value := (day.get("bodyBattery") or {}).get("latestValue")) is not None
    ]
    sleep = [
        {
            "date": night["calendarDate"],
            "seconds": night["sleepTimeSeconds"],
            "score": ((night.get("sleepScores") or {}).get("overall") or {}).get("value"),
        }
        for night in nights
        if night.get("sleepTimeSeconds")
    ]
    level = max(levels, key=lambda level: level["calendarDate"], default=None)
    return {
        "resting_hr": [
            {"date": day["calendarDate"], "bpm": bpm}
            for day in days
            if (bpm := (day.get("heartRate") or {}).get("restingValue"))
        ],
        "body_battery": battery[-1] if battery else None,
        "sleep": sleep[-1] if sleep else None,
        "vo2_max": round(level["vo2MaxValue"]) if level else None,
    }


def fetch_summary(today: date, *, health: bool = False, **auth_options: Any) -> dict[str, Any]:
    """Build the summary from Garmin, with the key in GARMIN_PERSONAL_API_KEY."""
    from garmin_personal_api import GarminPersonalApiClient, PersonalApiAuthenticator, resolve_api_key

    with PersonalApiAuthenticator(**auth_options) as auth:
        token = auth.obtain_token(resolve_api_key())
    with GarminPersonalApiClient(token.access_token) as client:
        return build_summary(client, today, health=health)
