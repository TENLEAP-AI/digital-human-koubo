"""Collectors for free, keyless sources. Each returns normalised evidence dicts.

Fetching and parsing are separate functions so the parsers can be tested offline.
Evidence dict keys: source, kind, native_id, url, author, created_at (ISO UTC), title,
text, score, meta (dict), query.
"""
import datetime as dt
import html
import json
import os
import re
import shutil
import subprocess
import time

from .http import SourceError, get_json

_TAG = re.compile(r"<[^>]+>")
_BLOCK = re.compile(r"</?(?:p|br|li|pre|div|blockquote|h\d)[^>]*>", re.I)


def strip_html(s):
    if not s:
        return ""
    s = _BLOCK.sub("\n", s)
    s = _TAG.sub("", s)
    s = html.unescape(s)
    return re.sub(r"\n{3,}", "\n\n", s).strip()


def iso(ts):
    """Unix seconds (int/float/str) -> ISO-8601 UTC."""
    return dt.datetime.fromtimestamp(float(ts), dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def since_ts(days):
    return int(time.time() - days * 86400)


def phrase_query(phrase, topic=None):
    """Exact phrase plus optional topic words."""
    q = f'"{phrase}"'
    return f"{q} {topic}".strip() if topic else q


# ---------------------------------------------------------------- Hacker News (Algolia)

HN_KINDS = ("comment", "story", "ask_hn", "show_hn")


def parse_hn(payload, query=""):
    out = []
    for h in payload.get("hits", []):
        oid = str(h.get("objectID") or "")
        if not oid:
            continue
        is_comment = "comment" in (h.get("_tags") or []) or h.get("comment_text") is not None
        text = strip_html(h.get("comment_text") or h.get("story_text") or "")
        title = h.get("title") or h.get("story_title") or ""
        if not (text or title):
            continue
        out.append({
            "source": "hn", "kind": "comment" if is_comment else "story", "native_id": oid,
            "url": f"https://news.ycombinator.com/item?id={oid}",
            "author": h.get("author") or "", "created_at": iso(h["created_at_i"]) if h.get("created_at_i") else "",
            "title": title, "text": text, "score": h.get("points") or 0,
            "meta": {"story_id": h.get("story_id"), "num_comments": h.get("num_comments"),
                     "link": h.get("url") or h.get("story_url")},
            "query": query,
        })
    return out


def hn_search(query, kind="comment", since_days=90, limit=50):
    if kind not in HN_KINDS:
        raise ValueError(f"kind must be one of {HN_KINDS}")
    payload = get_json("https://hn.algolia.com/api/v1/search_by_date", {
        "query": query, "tags": kind, "hitsPerPage": max(1, min(limit, 100)),
        "advancedSyntax": "true", "numericFilters": f"created_at_i>{since_ts(since_days)}",
    }, source="hn")
    return parse_hn(payload, query)


def hn_top(kind="show_hn", days=30, min_points=100, limit=20):
    """Most-upvoted recent stories of one kind. Show HN = launches; this is a trend list, not evidence."""
    payload = get_json("https://hn.algolia.com/api/v1/search", {
        "tags": kind, "hitsPerPage": max(1, min(limit, 100)),
        "numericFilters": f"created_at_i>{since_ts(days)},points>{min_points}"}, source="hn")
    hits = [{"title": h.get("title") or "", "points": h.get("points") or 0, "comments": h.get("num_comments") or 0,
             "created_at": (h.get("created_at") or "")[:10], "url": h.get("url") or "",
             "discussion": f"https://news.ycombinator.com/item?id={h.get('objectID')}"}
            for h in payload.get("hits", []) if h.get("objectID")]
    return sorted(hits, key=lambda h: -h["points"])


# ---------------------------------------------------------------- Stack Exchange API 2.3

SE_DEFAULT_SITES = ("softwarerecs", "stackoverflow", "superuser", "webapps")


def parse_se(payload, site, query=""):
    out = []
    for it in payload.get("items", []):
        qid = it.get("question_id")
        if not qid:
            continue
        owner = it.get("owner") or {}
        out.append({
            "source": "stackexchange", "kind": "question", "native_id": f"{site}:{qid}",
            "url": it.get("link") or f"https://{site}.stackexchange.com/q/{qid}",
            "author": str(owner.get("user_id") or owner.get("display_name") or ""),
            "created_at": iso(it["creation_date"]) if it.get("creation_date") else "",
            "title": html.unescape(it.get("title") or ""), "text": strip_html(it.get("body") or ""),
            "score": it.get("score") or 0,
            "meta": {"site": site, "tags": it.get("tags"), "views": it.get("view_count"),
                     "answers": it.get("answer_count"), "answered": it.get("is_answered")},
            "query": query,
        })
    return out


def se_search(query, site="softwarerecs", since_days=365, limit=30):
    params = {"order": "desc", "sort": "creation", "q": query, "site": site, "filter": "withbody",
              "pagesize": max(1, min(limit, 100)), "fromdate": since_ts(since_days)}
    key = os.environ.get("STACKEXCHANGE_KEY")
    if key:
        params["key"] = key
    payload = get_json("https://api.stackexchange.com/2.3/search/advanced", params, source="stackexchange")
    if payload.get("error_id"):
        raise SourceError("stackexchange", site, payload.get("error_id"), str(payload.get("error_message")))
    if payload.get("backoff"):
        time.sleep(min(int(payload["backoff"]), 30))
    return parse_se(payload, site, query)


def se_latest(site="softwarerecs", limit=50):
    """Newest questions on a site, no keyword. On softwarerecs every question is a request for software."""
    params = {"order": "desc", "sort": "creation", "site": site, "filter": "withbody",
              "pagesize": max(1, min(limit, 100))}
    key = os.environ.get("STACKEXCHANGE_KEY")
    if key:
        params["key"] = key
    payload = get_json("https://api.stackexchange.com/2.3/questions", params, source="stackexchange")
    if payload.get("error_id"):
        raise SourceError("stackexchange", site, payload.get("error_id"), str(payload.get("error_message")))
    return parse_se(payload, site, "latest")


# ---------------------------------------------------------------- Reddit via Arctic Shift archive

def _rows(payload):
    if isinstance(payload, dict):
        if payload.get("error"):
            raise SourceError("reddit", "arctic-shift", None, str(payload["error"]))
        return payload.get("data") or []
    return payload or []


def parse_reddit(payload, kind, query=""):
    out = []
    for r in _rows(payload):
        rid = r.get("id")
        if not rid:
            continue
        sub = r.get("subreddit") or ""
        if kind == "comments":
            text, title = r.get("body") or "", ""
            link = (r.get("link_id") or "").replace("t3_", "")
            url = f"https://www.reddit.com/r/{sub}/comments/{link}/_/{rid}/" if link else ""
        else:
            text, title = r.get("selftext") or "", r.get("title") or ""
            url = f"https://www.reddit.com/r/{sub}/comments/{rid}/"
        if r.get("permalink"):
            url = "https://www.reddit.com" + r["permalink"]
        if text in ("[deleted]", "[removed]"):
            text = ""
        if not (text or title):
            continue
        out.append({
            "source": "reddit", "kind": "comment" if kind == "comments" else "post", "native_id": str(rid),
            "url": url, "author": r.get("author") or "",
            "created_at": iso(r["created_utc"]) if r.get("created_utc") else "",
            "title": title, "text": html.unescape(text), "score": r.get("score") or 0,
            "meta": {"subreddit": sub, "num_comments": r.get("num_comments"), "via": "arctic-shift"},
            "query": query,
        })
    return out


def reddit_search(subreddit, query, kind="comments", since_days=180, limit=50):
    """Keyword search inside one subreddit. Arctic Shift has no site-wide full-text search."""
    if kind not in ("comments", "posts"):
        raise ValueError("kind must be comments or posts")
    after = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=since_days)).strftime("%Y-%m-%d")
    params = {"subreddit": subreddit, "after": after, "limit": max(1, min(limit, 100)), "sort": "desc"}
    params["body" if kind == "comments" else "query"] = query
    payload = get_json(f"https://arctic-shift.photon-reddit.com/api/{kind}/search", params, source="reddit")
    return parse_reddit(payload, kind, query)


# ---------------------------------------------------------------- App Store (iTunes Search + reviews feed)

def _label(node, *path):
    for p in path:
        if not isinstance(node, dict):
            return ""
        node = node.get(p)
    if isinstance(node, dict):
        return node.get("label") or ""
    return node or ""


def parse_app_search(payload):
    return [{"app_id": r.get("trackId"), "name": r.get("trackName"), "seller": r.get("sellerName"),
             "genre": r.get("primaryGenreName"), "price": r.get("formattedPrice"),
             "rating": r.get("averageUserRating"), "ratings": r.get("userRatingCount"),
             "url": r.get("trackViewUrl")} for r in payload.get("results", []) if r.get("trackId")]


def appstore_search(term, country="us", limit=10):
    payload = get_json("https://itunes.apple.com/search", {
        "term": term, "entity": "software", "country": country, "limit": max(1, min(limit, 50))}, source="appstore")
    return parse_app_search(payload)


APP_CHARTS = {"grossing": "topgrossingapplications", "paid": "toppaidapplications", "free": "topfreeapplications"}
APP_GENRES = {"business": 6000, "productivity": 6007, "finance": 6015, "utilities": 6002, "photo-video": 6008,
              "health-fitness": 6013, "education": 6017, "lifestyle": 6012, "shopping": 6024, "travel": 6003}


def parse_app_chart(payload):
    entries = (payload.get("feed") or {}).get("entry") or []
    if isinstance(entries, dict):
        entries = [entries]
    out = []
    for e in entries:
        app_id = ((e.get("id") or {}).get("attributes") or {}).get("im:id")
        if app_id:
            out.append({"app_id": app_id, "name": _label(e, "im:name"), "price": _label(e, "im:price"),
                        "genre": ((e.get("category") or {}).get("attributes") or {}).get("label") or ""})
    return out


def appstore_chart(chart="grossing", genre="business", country="us", limit=10):
    """Top apps in a category. Top-grossing apps are products people demonstrably pay for."""
    if chart not in APP_CHARTS or genre not in APP_GENRES:
        raise ValueError(f"chart must be one of {list(APP_CHARTS)}, genre one of {list(APP_GENRES)}")
    payload = get_json(f"https://itunes.apple.com/{country}/rss/{APP_CHARTS[chart]}/limit={max(1, min(limit, 100))}"
                       f"/genre={APP_GENRES[genre]}/json", source="appstore", retry_on=(403, 429, 500, 502, 503, 504))
    return parse_app_chart(payload)


def parse_app_reviews(payload, app_id, country="us", app_name="", max_rating=5, query=""):
    entries = (payload.get("feed") or {}).get("entry") or []
    if isinstance(entries, dict):
        entries = [entries]
    out = []
    for e in entries:
        rating = _label(e, "im:rating")
        if not rating:  # older feeds put the app itself first
            continue
        rating = int(rating)
        if rating > max_rating:
            continue
        rid = _label(e, "id")
        updated = _label(e, "updated")
        out.append({
            "source": "appstore", "kind": "review", "native_id": f"{country}:{app_id}:{rid}",
            # Apple has no per-review permalink; the fragment only keeps the URL unique.
            "url": f"https://apps.apple.com/{country}/app/id{app_id}?see-all=reviews#review-{rid}",
            "author": _label(e, "author", "name"), "created_at": updated,
            "title": _label(e, "title"), "text": _label(e, "content"), "score": rating,
            "meta": {"app_id": app_id, "app": app_name, "country": country, "rating": rating,
                     "version": _label(e, "im:version")},
            "query": query,
        })
    return out


def appstore_reviews(app_id, country="us", pages=2, max_rating=2, app_name="", query=""):
    out = []
    for p in range(1, max(1, min(pages, 10)) + 1):
        # The feed answers 403 now and then when called in quick succession; a short wait clears it.
        payload = get_json(
            f"https://itunes.apple.com/{country}/rss/customerreviews/page={p}/id={app_id}/sortby=mostrecent/json",
            source="appstore", retry_on=(403, 429, 500, 502, 503, 504))
        batch = parse_app_reviews(payload, app_id, country, app_name, max_rating, query)
        if not (payload.get("feed") or {}).get("entry"):
            break
        out.extend(batch)
        time.sleep(1)
    return out


# ---------------------------------------------------------------- GitHub (search API)

def gh_get(path, params=None):
    """GitHub REST GET. Uses GITHUB_TOKEN/GH_TOKEN if set, falls back to the gh CLI."""
    headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        return get_json(f"https://api.github.com/{path}", params, source="github", headers=headers, retries=1)
    except SourceError as first:
        if not shutil.which("gh"):
            raise
        cmd = ["gh", "api", "-X", "GET", path]
        for k, v in (params or {}).items():
            if v is not None:
                cmd += ["-f", f"{k}={v}"]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if res.returncode != 0:
            raise SourceError("github", path, first.status, (res.stderr or first.detail)[:300])
        return json.loads(res.stdout)


def parse_repos(payload):
    out = []
    for r in payload.get("items", []):
        lic = r.get("license") or {}
        out.append({
            "full_name": r.get("full_name"), "url": r.get("html_url"),
            "description": r.get("description") or "", "stars": r.get("stargazers_count") or 0,
            "forks": r.get("forks_count") or 0, "open_issues": r.get("open_issues_count") or 0,
            "license": lic.get("spdx_id"), "pushed_at": r.get("pushed_at") or "",
            "created_at": r.get("created_at") or "", "archived": bool(r.get("archived")),
            "language": r.get("language"), "topics": r.get("topics") or [], "homepage": r.get("homepage") or "",
        })
    return out


def github_search_repos(query, limit=10, sort="stars"):
    payload = gh_get("search/repositories", {"q": query, "sort": sort, "order": "desc",
                                             "per_page": max(1, min(limit, 50))})
    return parse_repos(payload)


def github_new_repos(days=30, min_stars=300, limit=20):
    """Repositories created recently that already have many stars: a rough technology-trend list."""
    after = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)).strftime("%Y-%m-%d")
    return github_search_repos(f"created:>{after} stars:>{min_stars}", limit=limit)


def parse_issues(payload, query=""):
    out = []
    for it in payload.get("items", []):
        if "pull_request" in it:
            continue
        repo = (it.get("repository_url") or "").split("/repos/")[-1]
        reactions = it.get("reactions") or {}
        out.append({
            "source": "github_issue", "kind": "issue", "native_id": f"{repo}#{it.get('number')}",
            "url": it.get("html_url") or "", "author": (it.get("user") or {}).get("login") or "",
            "created_at": it.get("created_at") or "", "title": it.get("title") or "",
            "text": (it.get("body") or "")[:6000], "score": reactions.get("+1") or 0,
            "meta": {"repo": repo, "comments": it.get("comments"), "state": it.get("state"),
                     "reactions": reactions.get("total_count")},
            "query": query,
        })
    return out


def github_search_issues(query, repo=None, since_days=365, limit=30):
    after = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=since_days)).strftime("%Y-%m-%d")
    q = f"{query} is:issue created:>{after}" + (f" repo:{repo}" if repo else "")
    payload = gh_get("search/issues", {"q": q, "sort": "reactions", "order": "desc",
                                       "per_page": max(1, min(limit, 100))})
    return parse_issues(payload, query)


# ---------------------------------------------------------------- package download counts

def npm_downloads(pkg):
    return get_json(f"https://api.npmjs.org/downloads/point/last-month/{pkg}", source="npm").get("downloads")


def pypi_downloads(pkg):
    data = get_json(f"https://pypistats.org/api/packages/{pkg.lower()}/recent", source="pypi").get("data") or {}
    return data.get("last_month")


# ---------------------------------------------------------------- reachability check

PROBES = {
    "hn": lambda: hn_search("test", limit=1, since_days=30),
    "stackexchange": lambda: get_json("https://api.stackexchange.com/2.3/info", {"site": "softwarerecs"},
                                      source="stackexchange", retries=0),
    "reddit": lambda: reddit_search("SaaS", "alternative", limit=1, since_days=30),
    "appstore": lambda: appstore_search("notes", limit=1),
    "github": lambda: github_search_repos("stars:>50000", limit=1),
    "npm": lambda: npm_downloads("react"),
    "pypi": lambda: pypi_downloads("requests"),
}
