#!/usr/bin/env python3
"""Visitors' lanterns. Someone opens an issue titled "Leave a lantern"; their GitHub name joins scripts/guests.json.

  python3 scripts/guest.py collect   # add everyone with an open lantern issue
  python3 scripts/guest.py thank     # after the new picture is published: reply and close those issues

Only the account name is ever used, and only after it matches GitHub's own rules for names. Nothing that a visitor
writes in the issue is read, stored or shown. Collecting every open issue, not just the newest, means that a run
which failed is made up for by the next one.
"""
import datetime
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

TITLE = "Leave a lantern"
HERE = Path(__file__).resolve().parent
GUESTS = HERE / "guests.json"
NAME = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})")


def api(method, path, body=None):
    req = urllib.request.Request(
        f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}/{path}", method=method,
        data=None if body is None else json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Accept": "application/vnd.github+json",
                 "Content-Type": "application/json", "User-Agent": "profile-lanterns"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def wanted(issue):
    user = issue.get("user") or {}
    return ("pull_request" not in issue and issue["title"].strip().lower() == TITLE.lower()
            and user.get("type") == "User" and NAME.fullmatch(user.get("login", "")))


def add(guests, issues, today):
    """Return guests plus every new name, oldest issue first. A name is only ever listed once."""
    seen = {g[0].lower() for g in guests}
    out = list(guests)
    for issue in sorted(issues, key=lambda i: i["number"]):
        login = issue["user"]["login"]
        if login.lower() not in seen:
            seen.add(login.lower())
            out.append([login, today])
    return out


def main():
    issues = [i for i in api("GET", "issues?state=open&per_page=100") if wanted(i)]
    guests = json.loads(GUESTS.read_text(encoding="utf-8"))
    if sys.argv[1] == "collect":
        guests = add(guests, issues, datetime.date.today().isoformat())
        GUESTS.write_text(json.dumps(guests, indent=1) + "\n", encoding="utf-8")
        print(len(issues), "open,", len(guests), "lanterns")
    elif sys.argv[1] == "thank":
        lit = {g[0].lower() for g in guests}
        for i in issues:
            if i["user"]["login"].lower() in lit:
                api("POST", f"issues/{i['number']}/comments", {"body": f"Your lantern is on the lake. Thank you for stopping by.\n\nhttps://github.com/{os.environ['GITHUB_REPOSITORY'].split('/')[0]}"})
                api("PATCH", f"issues/{i['number']}", {"state": "closed", "state_reason": "completed"})


if __name__ == "__main__":
    main()
