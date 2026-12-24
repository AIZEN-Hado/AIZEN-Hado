#!/usr/bin/env python3
"""The contribution calendar and the public repositories, straight from GitHub's GraphQL API, cached in scripts/telemetry.json.

Nothing is estimated. The total is the same number GitHub shows on the profile; private repositories are
counted by GitHub inside it and are never named here. Standard library only.
"""
import datetime
import json
import urllib.request

import svg

CACHE = svg.ROOT / "scripts" / "telemetry.json"
QUERY = """query($login: String!) { user(login: $login) { contributionsCollection { contributionCalendar {
  totalContributions weeks { contributionDays { date contributionCount contributionLevel } } } }
  repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false, orderBy: {field: PUSHED_AT, direction: DESC}) {
    nodes { name primaryLanguage { name } } } } }"""
RENAME = {"Jupyter Notebook": "Notebooks"}


def fetch(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql", data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-calendar"})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if body.get("errors") or not (body.get("data") or {}).get("user"):
        raise SystemExit(f"GitHub API error: {body.get('errors') or 'user not found'}")
    user = body["data"]["user"]
    cal = user["contributionsCollection"]["contributionCalendar"]
    langs = [(n["primaryLanguage"] or {}).get("name", "Other") for n in user["repositories"]["nodes"] if n["name"].lower() != login.lower()]
    data = {"total": cal["totalContributions"], "repos": [RENAME.get(x, x) for x in langs],
            "days": [[d["date"], d["contributionCount"], d["contributionLevel"]] for w in cal["weeks"] for d in w["contributionDays"]]}
    CACHE.write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf-8")


def load():
    data = json.loads(CACHE.read_text(encoding="utf-8"))
    best, run, last = 0, 0, ""
    for iso, n, _ in data["days"]:
        run = run + 1 if n else 0
        if n and run >= best:                                       # a tie goes to the more recent streak
            best, last = run, iso
    end = datetime.date.fromisoformat(last or data["days"][-1][0])
    first = end - datetime.timedelta(days=max(best, 1) - 1)
    data["summary"] = {"total": data["total"], "active": sum(1 for d in data["days"] if d[1]), "streak": best,
                       "run": (first.isoformat(), end.isoformat())}
    return data
