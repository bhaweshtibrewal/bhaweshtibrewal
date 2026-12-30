#!/usr/bin/env python3
"""Append one row per day of AI-crew stats to stats/crew-stats.csv.

Public numbers only: npm downloads, stars, forks, and (when a token with
repo scope is given) GitHub traffic views and clones. No personal data:
traffic is read as totals; no visitor, referrer or account data is kept.

Env:
  GH_TOKEN     token for the GitHub API (the Actions token is enough for
               the repo list, stars and forks)
  STATS_TOKEN  optional; token with repo scope for traffic. Without it the
               traffic columns stay empty.
  GH_USER      account to read (default: the owner of this profile repo)
"""
import csv
import datetime as dt
import json
import os
import sys
import urllib.error
import urllib.request

USER = os.environ.get("GH_USER") or os.environ.get("GITHUB_REPOSITORY_OWNER") or "bhaweshtibrewal"
NPM_PACKAGE = f"{USER}-crew"
EXTRA = {"frontier-mode", "xtarvrse-skills", f"{USER}-crew"}
TOPIC = "xtarvrse"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "stats", "crew-stats.csv")
FIELDS = [
    "date", "npm_last_day", "npm_last_week", "repos", "stars", "forks",
    "traffic_day", "views", "views_unique", "clones", "clones_unique", "top10_by_stars",
]


def get(url, token=None):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "crew-stats"})
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r), r.headers.get("Link", "")


def npm(period):
    try:
        data, _ = get(f"https://api.npmjs.org/downloads/point/{period}/{NPM_PACKAGE}")
        return str(data.get("downloads", ""))
    except urllib.error.HTTPError:
        return ""  # not published yet


def crew_repos(token):
    repos, url = [], f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner"
    while url:
        page, link = get(url, token)
        repos += page
        url = None
        for part in link.split(","):
            if 'rel="next"' in part:
                url = part[part.find("<") + 1:part.find(">")]
    return [
        r for r in repos
        if not r["private"] and not r["fork"] and (TOPIC in r.get("topics", []) or r["name"] in EXTRA)
    ]


def traffic(repos, token, day):
    """Sum of one finished UTC day across the crew; None when no access."""
    totals = {"views": 0, "views_unique": 0, "clones": 0, "clones_unique": 0}
    for r in repos:
        for kind in ("views", "clones"):
            try:
                data, _ = get(f"https://api.github.com/repos/{USER}/{r['name']}/traffic/{kind}", token)
            except urllib.error.HTTPError as e:
                if e.code in (401, 403, 404):
                    return None
                raise
            for d in data.get(kind, []):
                if d["timestamp"][:10] == day:
                    totals[kind] += d["count"]
                    totals[f"{kind}_unique"] += d["uniques"]
    return totals


def main():
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    stats_token = os.environ.get("STATS_TOKEN")
    today = dt.datetime.now(dt.timezone.utc).date()
    yesterday = (today - dt.timedelta(days=1)).isoformat()

    repos = crew_repos(token)
    top = sorted(repos, key=lambda r: (-r["stargazers_count"], r["name"]))[:10]
    row = {
        "date": today.isoformat(),
        "npm_last_day": npm("last-day"),
        "npm_last_week": npm("last-week"),
        "repos": len(repos),
        "stars": sum(r["stargazers_count"] for r in repos),
        "forks": sum(r["forks_count"] for r in repos),
        "top10_by_stars": " ".join(f"{r['name']}:{r['stargazers_count']}" for r in top),
    }
    t = traffic(repos, stats_token, yesterday) if stats_token else None
    if t is not None:
        row.update(t, traffic_day=yesterday)
    else:
        print("crew-stats: no STATS_TOKEN (or no repo scope): traffic columns left empty", file=sys.stderr)

    rows = []
    if os.path.exists(OUT):
        with open(OUT, newline="") as f:
            rows = [r for r in csv.DictReader(f) if r["date"] != row["date"]]
    rows.append(row)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"crew-stats: {row['date']} repos={row['repos']} stars={row['stars']} forks={row['forks']}")


if __name__ == "__main__":
    main()
