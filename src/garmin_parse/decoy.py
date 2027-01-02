"""Made-up widget data, in the same shape as the real summary."""
from __future__ import annotations

import time
from datetime import datetime, timedelta
from random import Random
from typing import Any


def build_decoy(seed: str, now: datetime) -> dict[str, Any]:
    """Return believable data that stays the same for one seed and only grows through the day."""
    today = now.date()
    person = Random(seed)
    daily_steps, pace, pulse = person.randint(6000, 12000), person.uniform(310, 440), person.randint(47, 64)
    run_chance, vo2_max = person.uniform(0.15, 0.5), person.randint(38, 56)
    awake = min(1.0, max(0.0, (now.hour + now.minute / 60 - 6) / 16))

    def dice(day: Any, kind: str) -> Random:
        return Random(f"{seed}/{day}/{kind}")

    week = [today - timedelta(days=back) for back in range(6, -1, -1)]
    steps = [
        {
            "date": day.isoformat(),
            "steps": int(daily_steps * dice(day, "steps").uniform(0.3, 1.6) * (awake if day == today else 1)),
            "goal": dice(day, "goal").randrange(7500, 12500, 10),
        }
        for day in week
    ]
    runs = []
    day = today
    first = (today.replace(day=1) - timedelta(days=1)).replace(day=1)
    while day >= first:
        luck = dice(day, "run")
        if luck.random() < run_chance and (day < today or awake > 0.2):
            km = round(luck.triangular(3, 21, 6), 2)
            runs.append({
                "id": str(25_600_000_000 + (day.toordinal() - 739_983) * 9_000_000 + luck.randrange(8_000_000)),
                "date": day.isoformat(),
                "km": km,
                "seconds": round(km * pace * luck.uniform(0.94, 1.08)),
            })
        day -= timedelta(days=1)
    night = dice(today, "sleep")
    hours = night.uniform(5.3, 8.6)
    return {
        "updated_at": int(time.time() * 1000),
        "steps": steps,
        "runs": runs,
        "health": {
            "resting_hr": [{"date": d.isoformat(), "bpm": pulse + dice(d, "pulse").randint(-2, 3)} for d in week],
            "body_battery": {"date": today.isoformat(), "value": round(night.randint(68, 98) - 60 * awake)},
            "sleep": {
                "date": today.isoformat(),
                "seconds": round(hours * 60) * 60,
                "score": min(97, round(hours * 10 + night.randint(2, 14))),
            },
            "vo2_max": vo2_max,
            "last_run_bpm": dice(runs[0]["date"], "bpm").randint(138, 168) if runs else None,
        },
    }
