"""GitHub data: the contribution calendar, repo languages and the summary stats shown on every card."""
import datetime
import json
import os
import urllib.error
import urllib.request


def api_root():
    """REST root. GitHub.com is https://api.github.com; GHE.com and GHES set GITHUB_API_URL."""
    return os.environ.get("GITHUB_API_URL", "https://api.github.com").rstrip("/")


def graphql_url():
    """GraphQL endpoint. Prefer GITHUB_GRAPHQL_URL; otherwise derive it from the REST root."""
    explicit = os.environ.get("GITHUB_GRAPHQL_URL")
    if explicit:
        return explicit.rstrip("/")
    root = api_root()
    if root.endswith("/api/v3"):  # GitHub Enterprise Server
        return root[: -len("/v3")] + "/graphql"
    return root + "/graphql"


class DataError(Exception):
    """A problem fetching or reading data, worded for the person running the tool."""


def api(path, token, query=None, variables=None):
    body = json.dumps({"query": query, "variables": variables}).encode() if query else None
    url = graphql_url() if path == "/graphql" else api_root() + path
    req = urllib.request.Request(url, data=body, headers={
        "Authorization": "bearer " + token, "Accept": "application/vnd.github+json", "User-Agent": "commit-world"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 401:
            raise DataError("GitHub rejected the token (401 Unauthorized); check GITHUB_TOKEN") from e
        raise DataError(f"GitHub API returned {e.code} for {path}") from e
    except urllib.error.URLError as e:
        raise DataError(f"cannot reach GitHub: {e.reason}") from e


def fetch_weeks(user, token):
    """[[(weekday, count, 'YYYY-MM-DD'), ...] per week], oldest week first."""
    q = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
           weeks{contributionDays{date weekday contributionCount}}}}}}"""
    res = api("/graphql", token, q, {"u": user})
    node = (res.get("data") or {}).get("user")
    if node is None:
        errors = "; ".join(e.get("message", "") for e in res.get("errors") or [])
        raise DataError(errors or f"no GitHub user named {user!r}")
    try:
        cal = node["contributionsCollection"]["contributionCalendar"]
        weeks = [[(d["weekday"], d["contributionCount"], d["date"]) for d in w["contributionDays"]]
                 for w in cal["weeks"]]
        validate(weeks)
        return weeks
    except (KeyError, ValueError, TypeError) as e:
        raise DataError(f"invalid GitHub contribution calendar: {e}") from e


NOT_LANGUAGES = {"Jupyter Notebook"}  # GitHub reports notebooks as a language; they're a file format


def fetch_languages(user, token):
    """Primary languages of the user's own public repos, most common first."""
    counts, page = {}, 1
    while True:
        repos = api(f"/users/{user}/repos?per_page=100&type=owner&page={page}", token)
        for r in repos:
            if not r["fork"] and r["language"] and r["language"] not in NOT_LANGUAGES:
                counts[r["language"]] = counts.get(r["language"], 0) + 1
        if len(repos) < 100:
            break
        page += 1
    return sorted(counts, key=lambda k: -counts[k])


def summarize(weeks, langs):
    days = [d for w in weeks for d in w]
    best = max(days, key=lambda d: d[1])
    streak = run = 0
    for _, c, _ in days:
        run = run + 1 if c else 0
        streak = max(streak, run)
    when = datetime.date.fromisoformat(best[2])
    return {"total": sum(d[1] for d in days), "streak": streak, "best": best[1],
            "best_date": f"{when:%b} {when.day}", "langs": langs[:4]}


def leveler(values):
    """GitHub-style 0-4 levels: 0 for none, quartiles of the non-zero values."""
    nz = sorted(v for v in values if v > 0)
    cuts = [nz[len(nz) * k // 4] for k in (1, 2, 3)] if nz else []
    return lambda v: 0 if v <= 0 else 1 + sum(v > c for c in cuts)


def fetch(user, token, *, languages=True):
    weeks = fetch_weeks(user, token)
    return weeks, summarize(weeks, fetch_languages(user, token) if languages else [])


def validate(weeks):
    """Require one ordered, contiguous run, allowing partial first and last weeks."""
    if not isinstance(weeks, list) or not 1 <= len(weeks) <= 54:
        raise ValueError("expected 1 to 54 weeks")
    previous = None
    for i, week in enumerate(weeks):
        if not isinstance(week, list) or not week:
            raise ValueError("expected a nonempty week")
        if (i and week[0][0] != 0) or (i < len(weeks)-1 and week[-1][0] != 6):
            raise ValueError("invalid week boundary")
        for weekday, count, stamp in week:
            day = datetime.date.fromisoformat(stamp)
            if (type(weekday) is not int or weekday != day.isoweekday() % 7
                    or stamp != day.isoformat() or type(count) is not int or count < 0):
                raise ValueError("invalid weekday, count or date")
            if previous and day - previous != datetime.timedelta(days=1):
                raise ValueError("days must be consecutive")
            previous = day


def load(path):
    """(weeks, info) from a file written by save()."""
    try:
        with open(path, encoding="utf-8") as f:
            saved = json.load(f)
        weeks, langs = saved["weeks"], saved["info"]["langs"]
        validate(weeks)
        if not isinstance(langs, list) or not all(isinstance(lang, str) for lang in langs):
            raise ValueError("expected a list of language names")
        return weeks, summarize(weeks, langs)
    except (OSError, ValueError, KeyError, IndexError, TypeError) as e:
        raise DataError(f"cannot read data file {path}: {e}") from e


def save(path, weeks, info):
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"weeks": weeks, "info": info}, f)
