"""Generate a source-backed impact report for a public GitHub repository.

Usage: python impact.py owner/repo [--days 90] [--json]
Python 3.10+; no third-party dependencies or API key required.
"""
import argparse
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

API = "https://api.github.com"


def repository_slug(value):
    value = value.strip().removeprefix("https://github.com/").rstrip("/")
    value = value.removesuffix(".git")
    if not re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", value):
        raise argparse.ArgumentTypeError("Use owner/repo or a GitHub repository URL.")
    return value


def fetch(path, params=None):
    url = API + path
    if params:
        url += "?" + urlencode(params)
    request = Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "open-source-impact-ai",
        "X-GitHub-Api-Version": "2022-11-28",
    })
    with urlopen(request, timeout=20) as response:
        return json.load(response), response.headers.get("Link", "")


def report(slug, days=90, getter=fetch, now=None):
    now = now or datetime.now(timezone.utc)
    since = (now - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    repo, _ = getter("/repos/" + slug)
    commits = []
    complete = True
    activity_error = None
    # Cap API calls: at most 300 commits, and explicitly mark partial results.
    try:
        for page in range(1, 4):
            batch, links = getter("/repos/" + slug + "/commits", {
                "since": since, "until": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "per_page": 100, "page": page,
            })
            commits.extend(batch)
            if 'rel="next"' not in links:
                break
        else:
            complete = False
    except HTTPError as exc:
        if exc.code == 409:  # Empty repository.
            commits = []
        else:
            complete, activity_error = False, "HTTP " + str(exc.code)
    except (URLError, TimeoutError, ValueError) as exc:
        complete, activity_error = False, type(exc).__name__

    authors = {c["author"]["login"] for c in commits if c.get("author")}
    observed = {
        "stars": repo.get("stargazers_count"),
        "forks": repo.get("forks_count"),
        "watchers": repo.get("subscribers_count"),
        "open_issues_and_pull_requests": repo.get("open_issues_count"),
        "last_push_utc": repo.get("pushed_at"),
        "archived": repo.get("archived"),
        "license": (repo.get("license") or {}).get("spdx_id"),
        "commits_observed": len(commits) if not activity_error or commits else None,
        "linked_commit_authors_observed": len(authors) if not activity_error or commits else None,
        "activity_complete": complete,
    }
    findings = []
    if observed["archived"]:
        findings.append("Repository is archived; check maintenance alternatives.")
    if complete and not commits:
        findings.append(f"No commits observed on the default branch in the past {days} days.")
    elif commits:
        qualifier = "" if complete else "At least "
        findings.append(f"{qualifier}{len(commits)} commits observed on the default branch in the past {days} days.")
    if activity_error:
        findings.append("Activity endpoint unavailable: " + activity_error)
    if not complete and not activity_error:
        findings.append("Commit collection capped at 300 records; counts are lower bounds.")
    return {
        "repository": repo.get("full_name", slug),
        "url": repo.get("html_url", "https://github.com/" + slug),
        "collected_at_utc": now.isoformat(),
        "activity_window_days": days,
        "metrics": observed,
        "findings": findings,
        "limitations": [
            "Stars and forks are signals of interest, not verified users or impact.",
            "Commit counts cover the default branch only; linked authors exclude unlinked identities.",
            "Open issue count includes pull requests. A lack of recent commits does not prove abandonment.",
            "Downloads, downstream dependencies and ecosystem gaps are not measured in this prototype.",
            "Rule-based observations are not an AI model or overall impact score.",
        ],
        "sources": [API + "/repos/" + slug, API + "/repos/" + slug + "/commits"],
    }


def render(data):
    lines = [f"Open Source Impact Report: {data['repository']}", data["url"],
             f"Collected: {data['collected_at_utc']}",
             f"Activity window: {data['activity_window_days']} days", "", "METRICS"]
    for key, value in data["metrics"].items():
        lines.append(f"- {key.replace('_', ' ').capitalize()}: {'Unavailable' if value is None else value}")
    for label, field in [("FINDINGS", "findings"), ("LIMITATIONS", "limitations"), ("SOURCES", "sources")]:
        lines += ["", label] + ["- " + item for item in data[field]]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository", type=repository_slug)
    parser.add_argument("--days", type=int, default=90, choices=range(1, 366), metavar="1-365")
    parser.add_argument("--json", action="store_true", help="Output machine-readable JSON.")
    args = parser.parse_args()
    try:
        data = report(args.repository, args.days)
    except HTTPError as exc:
        print(f"GitHub API returned HTTP {exc.code}. Check the repository is public and the API rate limit.", file=sys.stderr)
        return 1
    except (URLError, TimeoutError, ValueError) as exc:
        print(f"Could not retrieve GitHub data: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(data, indent=2) if args.json else render(data))
    return 0


if __name__ == "__main__":
    sys.exit(main())
