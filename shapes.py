"""Temporary: print only the field names and types of Garmin's answers, never a value."""
from datetime import date, timedelta
from garmin_personal_api import GarminPersonalApiClient, PersonalApiAuthenticator, resolve_api_key

def shape(x, depth=0):
    if isinstance(x, dict):
        return {k: shape(v, depth + 1) if depth < 4 else "..." for k, v in x.items()}
    if isinstance(x, list):
        return [len(x), shape(x[-1], depth + 1)] if x else []
    return type(x).__name__

with PersonalApiAuthenticator() as auth:
    token = auth.obtain_token(resolve_api_key())
c = GarminPersonalApiClient(token.access_token)
t = date.today(); w = t - timedelta(days=6)
for name, call in {
    "heart_rate": lambda: c.get_daily_heart_rate(t),
    "summaries": lambda: c.get_daily_summaries(w, t),
    "sleep": lambda: c.get_daily_sleep_summaries(w, t),
    "body_battery": lambda: c.get_daily_body_battery(t, t),
    "vo2": lambda: c.get_daily_vo2_max(t - timedelta(days=27), t),
    "activity": lambda: c.search_activities(start=0, limit=1, start_date=t - timedelta(days=30), end_date=t),
}.items():
    try:
        print("##", name, shape(call()))
    except Exception as exc:
        print("##", name, "FAILED", type(exc).__name__, getattr(exc, "status_code", ""))
