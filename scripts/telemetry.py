#!/usr/bin/env python3
"""The contribution calendar, straight from GitHub's GraphQL API, cached in scripts/telemetry.json.

Nothing is estimated. The total is the same number GitHub shows on the profile; private repositories are
counted by GitHub inside it and are never named here. Standard library only.
"""
import datetime
import json
import urllib.request

import svg

CACHE = svg.ROOT / "scripts" / "telemetry.json"
QUERY = """query($login: String!) { user(login: $login) { contributionsCollection { contributionCalendar {
  totalContributions weeks { contributionDays { date contributionCount contributionLevel } } } } } }"""


def fetch(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql", data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-calendar"})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if body.get("errors") or not (body.get("data") or {}).get("user"):
        raise SystemExit(f"GitHub API error: {body.get('errors') or 'user not found'}")
    cal = body["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    data = {"total": cal["totalContributions"],
            "days": [[d["date"], d["contributionCount"], d["contributionLevel"]] for w in cal["weeks"] for d in w["contributionDays"]]}
    CACHE.write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf-8")


def load():
    data = json.loads(CACHE.read_text(encoding="utf-8"))
    best = run = 0
    for _, n, _ in data["days"]:
        run = run + 1 if n else 0
        best = max(best, run)
    data["summary"] = {"total": data["total"], "active": sum(1 for d in data["days"] if d[1]), "streak": best}
    months = {}
    for iso, n, _ in data["days"]:
        first = datetime.date.fromisoformat(iso).replace(day=1)
        months[first] = months.get(first, 0) + n
    months = sorted(months.items())
    if len(months) > 12 and not months[0][1]:                       # a few empty days of the same month last year
        months = months[1:]
    data["months"] = months
    return data
