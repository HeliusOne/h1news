#!/usr/bin/env python3
"""Macro release watcher — the week's US data calendar, then the numbers as they land.

Prints the upcoming high-impact US releases (CPI, jobs, GDP, PCE, retail
sales, FOMC, ...) with the previous value and, where one exists, the Fed
nowcast. With --watch it stays running: once a release time passes it polls
until the actual is published, then reports the surprise against the nowcast
(or the previous print) together with the macro headlines that followed.

    pip install h1news
    export H1NEWS_API_KEY=sk_...                      # any plan
    export ALERT_WEBHOOK_URL=https://hooks.slack.com/services/...   # optional
    python examples/macro_release_watcher.py                   # next 7 days
    python examples/macro_release_watcher.py --days 30 --medium
    python examples/macro_release_watcher.py --watch           # alert on actuals

Forecasts are model nowcasts (Cleveland Fed for CPI and PCE, Atlanta Fed GDPNow
for GDP), not analyst consensus. Actuals usually appear within minutes to a
couple of hours of the release time.
"""
from __future__ import annotations

import argparse
import json
import os
import time
import urllib.request
from datetime import datetime, timezone

from h1news import H1News

POLL_SECONDS = 120
GIVE_UP_AFTER_SECONDS = 6 * 3600


def _post(webhook: str, text: str) -> None:
    body = json.dumps({"text": text, "content": text}).encode()   # Slack reads text, Discord reads content
    req = urllib.request.Request(webhook, data=body, headers={"Content-Type": "application/json"})
    urllib.request.urlopen(req, timeout=10).read()


def _fmt(value: float | int | None, unit: str) -> str:
    if value is None:
        return "—"
    if unit == "%":
        return f"{value:+.2f}%"
    if unit == "$B":
        return f"{'-' if value < 0 else ''}${abs(value):,.1f}B"
    return f"{value:,.0f}{unit}"  # "K" or a plain count


def print_calendar(events: list[dict]) -> None:
    for e in events:
        v = e.get("values") or {}
        line = f"{e['date']} {e['time_et']} ET  [{e['importance']:<6}] {e['title'][:60]}"
        if v:
            unit = v["unit"]
            line += (f"\n{'':24}{v['metric']} ({v['period']}): previous {_fmt(v['previous'], unit)}"
                     f" · forecast {_fmt(v['forecast'], unit)}"
                     + (f" ({v['forecast_source']})" if v["forecast_source"] else ""))
        print(line)


def surprise_text(event: dict, headlines: list[dict]) -> str:
    v = event["values"]
    unit = v["unit"]
    baseline, label = (v["forecast"], "nowcast") if v["forecast"] is not None else (v["previous"], "previous")
    diff = "" if baseline is None else f" ({v['actual'] - baseline:+.2f} vs {label})"
    lines = [f"📊 {event['title']} — {v['metric']} {v['period']}: {_fmt(v['actual'], unit)}{diff}",
             f"   previous {_fmt(v['previous'], unit)} · forecast {_fmt(v['forecast'], unit)}"]
    lines += [f"   ↳ [{a['sentiment']['label']}] {a['source']}: {a['title']}" for a in headlines]
    return "\n".join(lines)


def watch(news: H1News, importance: list[str], webhook: str | None) -> None:
    reported: set[str] = set()
    print("\nwatching for actuals… (Ctrl-C to stop)", flush=True)
    while True:
        now = datetime.now(timezone.utc)
        for e in news.economic_calendar(days=0, importance=importance)["results"]:
            v = e.get("values")
            released_at = datetime.fromisoformat(e["datetime"])
            age = (now - released_at).total_seconds()
            if not v or e["id"] in reported or age < 0 or age > GIVE_UP_AFTER_SECONDS:
                continue
            if v["actual"] is None:
                continue  # released, but not published to the data feed yet — check again next poll
            reported.add(e["id"])
            headlines = news.news(category="macro", since=released_at, limit=3).get("results", [])
            text = surprise_text(e, headlines)
            print(text, flush=True)
            if webhook:
                try:
                    _post(webhook, text)
                except Exception as exc:  # keep watching even if the webhook fails
                    print(f"  (webhook failed: {exc})")
        time.sleep(POLL_SECONDS)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--days", type=int, default=7, help="days ahead to list (0-90)")
    ap.add_argument("--medium", action="store_true", help="include medium-impact releases")
    ap.add_argument("--watch", action="store_true", help="keep running and alert when actuals land")
    args = ap.parse_args()

    key = os.environ.get("H1NEWS_API_KEY")
    if not key:
        raise SystemExit("set H1NEWS_API_KEY (https://heliusone.com/newsapi)")
    importance = ["high", "medium"] if args.medium else ["high"]

    with H1News(key) as news:
        cal = news.economic_calendar(days=args.days, importance=importance)
        if cal.get("unavailable"):
            print(f"(some sources unavailable right now: {', '.join(cal['unavailable'])})")
        print_calendar(cal["results"])
        if args.watch:
            watch(news, importance, os.environ.get("ALERT_WEBHOOK_URL"))


if __name__ == "__main__":
    main()
