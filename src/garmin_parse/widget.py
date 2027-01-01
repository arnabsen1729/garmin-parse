"""Build the small summary that the iOS widget reads, from Garmin's official Personal API."""
from __future__ import annotations

import time
from datetime import date, timedelta
from typing import Any

from garmin_parse.schema import is_running

PAGE_SIZE = 100


def build_summary(client: Any, today: date) -> dict[str, Any]:
    """Return daily steps for the last 7 days and runs since the start of last month."""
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
    return {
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
