"""Surface what the collected evidence is about, without being told a topic first."""
import re

STOP = set("""a about above after again against all also am an and any are as at be because been before being below
between both but by can cannot could did do does doing done down during each even ever every few for from further get
gets getting got had has have having he her here hers him his how however i if in into is it its just know like lot
make makes many may me might more most much my need needs new no nor not now of off on once one only or other our out
over own really same she should since so some still such than that the their them then there these they thing things
this those though through to too under until up us use used using very want wants was way we well were what when where
which while who why will with would yes yet you your yours im ive id dont doesnt cant didnt isnt thats theres
something anything everything someone anyone people one two three year years month months week weeks day days time
tool tools app apps software product products service services alternative alternatives free cheap cheaper simple
expensive price pricing pay paid paying cost costs looking wish tired manually automate way good great better best
going been im back able even lot lots work works working worked would could also http https www com
overpriced switching switched switch automate automated automation replacement recommend recommendation
recommendations lightweight open source wont cant couldnt wouldnt shouldnt havent hasnt wasnt arent youre theyre
weve youve try trying tried find found help never nothing without please every always actually something
question questions problem problems issue issues option options solution solutions anyone someone""".split())

REPLACED = re.compile(
    r"(?:alternatives? (?:to|for)|replacements? for|"
    r"(?:switch(?:ed|ing)?|migrat(?:ed?|ing)|mov(?:ed?|ing)) (?:away )?from)\s+"
    r"((?:[A-Z][\w.+&'-]*)(?:\s+(?:[A-Z0-9][\w.+&'-]*)){0,2})")
WORD = re.compile(r"[a-z][a-z0-9+#.'’-]{2,}")


def _tokens(text):
    toks = [t.replace("'", "").replace("’", "").strip(".-") for t in WORD.findall(text.lower())]
    return [t for t in toks if len(t) > 2 and t not in STOP]


def _author(e):
    return (e["source"], e.get("author") or e["id"])


def summarise(rows, top=30, min_authors=2):
    """rows: evidence dicts (with signals). Returns named products, complained-about apps, frequent terms."""
    replaced, terms, apps, tags = {}, {}, {}, {}
    for e in rows:
        who = _author(e)
        body = f"{e.get('title') or ''}. {e.get('text') or ''}"
        for m in REPLACED.finditer(body):
            name = m.group(1).strip(" .,'-")
            if name.lower() not in STOP and len(name) > 1:
                replaced.setdefault(name, set()).add(who)
        for tag in (e.get("meta") or {}).get("tags") or []:
            tags.setdefault(tag, set()).add(who)
        if e["source"] == "appstore":
            # Reviews are grouped by app; their wording is too generic to count as topics.
            a = apps.setdefault(e["meta"].get("app") or str(e["meta"].get("app_id")), {
                "app_id": e["meta"].get("app_id"), "low_star_reviews": 0, "price_complaints": 0, "cancelled": 0})
            ids = {s["id"] for s in e.get("signals") or []}
            a["low_star_reviews"] += 1
            a["price_complaints"] += "too_expensive" in ids
            a["cancelled"] += "churn" in ids
            continue
        # Words next to the matched phrase say what the complaint is about; rows with only a
        # source-implied signal (a software request) are represented by their title.
        windows = [s["match"] for s in e.get("signals") or [] if "pos" in s] or [e.get("title") or body[:200]]
        seen = set()
        for w in windows:
            toks = _tokens(w)
            seen.update(toks)
            seen.update(f"{a} {b}" for a, b in zip(toks, toks[1:]))
        for t in seen:
            terms.setdefault(t, set()).add(who)

    def ranked(d):
        items = [(k, len(v)) for k, v in d.items() if len(v) >= min_authors]
        return [{"name": k, "authors": n} for k, n in sorted(items, key=lambda kv: (-kv[1], kv[0]))[:top]]

    bigrams = {k: v for k, v in terms.items() if " " in k}
    singles = {k: v for k, v in terms.items() if " " not in k}
    return {
        "products_people_want_to_replace": ranked(replaced),
        "apps_by_complaints": sorted(({"app": k} | v for k, v in apps.items()),
                                     key=lambda a: (-a["price_complaints"], -a["low_star_reviews"]))[:top],
        "question_tags": ranked(tags),
        "frequent_phrases": [x for x in ranked(bigrams) if x["authors"] >= max(min_authors, 3)],
        "frequent_words": ranked(singles),
    }


WEB_PLATFORMS = {
    "reddit": "reddit.com", "producthunt": "producthunt.com", "indiehackers": "indiehackers.com",
    "g2": "g2.com", "trustpilot": "trustpilot.com", "capterra": "capterra.com",
    "x": "x.com", "chrome-web-store": "chromewebstore.google.com", "etsy": "etsy.com",
    "gumroad": "gumroad.com", "upwork": "upwork.com", "youtube": "youtube.com",
    "quora": "quora.com", "wordpress-plugins": "wordpress.org/support",
    "shopify-apps": "apps.shopify.com",
}


def web_queries(signal_queries, topic=None, platforms=None):
    """Search-engine queries for platforms the scripts cannot reach directly.

    `query` uses the site: operator; `domain` + `phrase_query` are for search tools that take a
    domain filter as a separate argument, where site: is often ignored.
    """
    plats = platforms or list(WEB_PLATFORMS)
    unknown = [p for p in plats if p not in WEB_PLATFORMS]
    if unknown:
        raise ValueError(f"unknown platform(s): {', '.join(unknown)}; known: {', '.join(WEB_PLATFORMS)}")
    out = []
    for p in plats:
        site = WEB_PLATFORMS[p]
        for sid, phrase in signal_queries:
            pq = f'"{phrase}"' + (f" {topic}" if topic else "")
            out.append({"platform": p, "signal": sid, "query": f"site:{site} {pq}",
                        "domain": site.split("/")[0], "phrase_query": pq})
    return out
