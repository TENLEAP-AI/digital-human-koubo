"""Offline tests. API payloads below are hand-built from each API's documented response shape,
not recorded from live calls, so they check the parsers' logic rather than the live services."""
import contextlib
import datetime as dt
import io
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import radar  # noqa: E402
from radarlib import oss, report, scoring, signals, sources  # noqa: E402
from radarlib.http import SourceError  # noqa: E402
from radarlib.store import Store, quote_in_text  # noqa: E402

PHRASES = {
    "wish_tool": "I wish there was a tool that merged my calendars",
    "alternative": "Is there an alternative to Calendly for teams?",
    "too_expensive": "Why is this so expensive? $40 a seat is wild",
    "would_pay": "Honestly I would pay for something that just does this",
    "automate": "How do I automate sending these invoices?",
    "tired_manual": "I'm tired of manually copying rows into the CRM",
    "simple_tool": "Looking for a simple tool to track mileage",
    "free_alternative": "Does anyone know a free alternative to Loom?",
}


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def dump(obj, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f)


def recent(days=3):
    return int((dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)).timestamp())


def hn_payload(n=6, phrase="I would pay for a tool that reconciles Stripe payouts"):
    return {"hits": [{"objectID": str(1000 + i), "author": f"user{i}", "created_at_i": recent(i + 1),
                      "comment_text": f"<p>{phrase}.</p><p>I&#x27;m tired of manually exporting CSVs every week ({i}).</p>",
                      "story_id": 99, "story_title": "Ask HN: Accounting pain?", "points": None,
                      "_tags": ["comment", f"author_user{i}", "story_99"]} for i in range(n)]}


class Signals(unittest.TestCase):
    def test_each_target_phrase_hits_its_own_family(self):
        for sid, text in PHRASES.items():
            ids = [m["id"] for m in signals.classify(text)]
            self.assertIn(sid, ids, f"{text!r} -> {ids}")

    def test_free_alternative_is_not_counted_twice(self):
        ids = [m["id"] for m in signals.classify("Is there an open source alternative to Zendesk?")]
        self.assertEqual(ids, ["free_alternative"])
        both = signals.classify("Looking for an alternative to Jira. " + "x" * 80 + " Any free alternative to Slack too?")
        self.assertEqual(sorted(m["id"] for m in both), ["alternative", "free_alternative"])

    def test_neutral_text_has_no_signal(self):
        self.assertEqual(signals.classify("We shipped version 2.3 yesterday and the docs are updated."), [])

    def test_weight_is_capped_and_queries_cover_eight_families(self):
        m = signals.classify(" ".join(PHRASES.values()))
        self.assertEqual(signals.total_weight(m), signals.MAX_WEIGHT)
        self.assertEqual(len(signals.PRIMARY_IDS), 8)
        self.assertEqual({sid for sid, _ in signals.queries_for()}, set(PHRASES))
        with self.assertRaises(ValueError):
            signals.queries_for(["nope"])


class TopicProximity(unittest.TestCase):
    def near(self, text, topic):
        return signals.topic_near(text, topic, signals.classify(text))

    def test_topic_must_sit_near_the_phrase(self):
        on = "Time tracking and invoicing software is ridiculously overpriced for what it does."
        off = "My energy invoice went up. " + "Unrelated filler sentence. " * 30 + "Nuclear is too expensive."
        self.assertTrue(self.near(on, "invoice"))
        self.assertFalse(self.near(off, "invoice"))
        self.assertFalse(self.near("Looking for a simple tool to track mileage", "invoice"))
        self.assertTrue(self.near("anything at all", ""))
        self.assertTrue(signals.topic_near("Tools to read invoices in xRechnung format", "invoice", []))


class Parsers(unittest.TestCase):
    def test_hn(self):
        rows = sources.parse_hn(hn_payload(2), "q")
        self.assertEqual(len(rows), 2)
        r = rows[0]
        self.assertEqual((r["source"], r["kind"], r["url"]), ("hn", "comment", "https://news.ycombinator.com/item?id=1000"))
        self.assertIn("I'm tired of manually", r["text"])
        self.assertNotIn("<p>", r["text"])
        self.assertEqual(r["title"], "Ask HN: Accounting pain?")

    def test_stackexchange(self):
        payload = {"items": [{"question_id": 5, "title": "Lightweight &amp; free alternative to Jira?",
                              "body": "<p>Looking for a simple tool.</p>", "link": "https://softwarerecs.stackexchange.com/q/5",
                              "score": 4, "creation_date": recent(), "owner": {"user_id": 77, "display_name": "x"},
                              "tags": ["issue-tracking"], "view_count": 120, "answer_count": 1, "is_answered": False}]}
        r = sources.parse_se(payload, "softwarerecs")[0]
        self.assertEqual(r["native_id"], "softwarerecs:5")
        self.assertEqual(r["title"], "Lightweight & free alternative to Jira?")
        self.assertEqual(r["author"], "77")

    def test_reddit_comments_and_posts(self):
        c = sources.parse_reddit({"data": [
            {"id": "abc", "author": "u1", "body": "too expensive", "created_utc": recent(), "score": 3,
             "subreddit": "SaaS", "link_id": "t3_xyz"},
            {"id": "gone", "author": "[deleted]", "body": "[removed]", "created_utc": recent(), "subreddit": "SaaS"}]},
            "comments")
        self.assertEqual(len(c), 1)
        self.assertEqual(c[0]["url"], "https://www.reddit.com/r/SaaS/comments/xyz/_/abc/")
        p = sources.parse_reddit([{"id": "p1", "author": "u2", "title": "Alternative to X?", "selftext": "",
                                   "created_utc": str(recent()), "subreddit": "SaaS", "num_comments": 9}], "posts")
        self.assertEqual((p[0]["kind"], p[0]["url"]), ("post", "https://www.reddit.com/r/SaaS/comments/p1/"))
        with self.assertRaises(SourceError):
            sources.parse_reddit({"error": "timeout", "data": None}, "posts")

    def test_app_reviews_filter_and_single_entry(self):
        def entry(rid, rating):
            return {"author": {"name": {"label": f"r{rid}"}}, "updated": {"label": "2026-12-01T10:00:00-07:00"},
                    "im:rating": {"label": str(rating)}, "im:version": {"label": "3.1"}, "id": {"label": str(rid)},
                    "title": {"label": "Sync broke"}, "content": {"label": "I'd pay for a version that just works"}}
        rows = sources.parse_app_reviews({"feed": {"entry": [entry(1, 1), entry(2, 5)]}}, 123, max_rating=2)
        self.assertEqual([r["native_id"] for r in rows], ["us:123:1"])
        self.assertEqual(rows[0]["meta"]["rating"], 1)
        self.assertEqual(len(sources.parse_app_reviews({"feed": {"entry": entry(3, 2)}}, 123, max_rating=2)), 1)
        self.assertEqual(sources.parse_app_reviews({"feed": {}}, 123), [])

    def test_github_repos_and_issues(self):
        repos = sources.parse_repos({"items": [{"full_name": "a/b", "html_url": "https://github.com/a/b",
                                               "stargazers_count": 10, "license": None, "pushed_at": "2026-12-01T00:00:00Z"}]})
        self.assertIsNone(repos[0]["license"])
        issues = sources.parse_issues({"items": [
            {"number": 1, "html_url": "https://github.com/a/b/issues/1", "title": "t", "body": "b",
             "user": {"login": "z"}, "created_at": "2026-11-01T00:00:00Z", "reactions": {"+1": 12, "total_count": 14},
             "repository_url": "https://api.github.com/repos/a/b", "comments": 3, "state": "open"},
            {"number": 2, "pull_request": {}, "repository_url": "https://api.github.com/repos/a/b"}]})
        self.assertEqual(len(issues), 1)
        self.assertEqual((issues[0]["native_id"], issues[0]["score"]), ("a/b#1", 12))


class StoreAndGates(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = Store(self.tmp.name)
        self.profiles = scoring.load_profiles()

    def tearDown(self):
        self.store.close()
        self.tmp.cleanup()

    def test_dedupe_and_signal_weight(self):
        rows = sources.parse_hn(hn_payload(3))
        self.assertEqual(self.store.add_evidence(rows, "stripe"), (3, 0))
        self.assertEqual(self.store.add_evidence(rows, "stripe"), (0, 3))
        self.assertEqual(self.store.add_evidence(sources.parse_hn(
            {"hits": [{"objectID": "5", "author": "z", "created_at_i": recent(),
                       "comment_text": "I would pay for better weather forecasts"}]}), "stripe"), (1, 0))
        self.assertEqual(len(self.store.evidence(min_weight=0, off_topic=True)), 4)
        ev = self.store.evidence(min_weight=3)
        self.assertEqual(len(ev), 3)
        self.assertEqual({s["id"] for s in ev[0]["signals"]}, {"would_pay", "tired_manual"})
        self.assertEqual(ev[0]["signal_weight"], 9)
        self.assertTrue(os.listdir(os.path.join(self.tmp.name, "raw")))

    def test_source_implied_signals(self):
        se = sources.parse_se({"items": [{"question_id": 9, "title": "Affordable helpdesk with API", "body": "",
                                          "creation_date": recent(), "owner": {"user_id": 1}}]}, "softwarerecs")
        review = sources.parse_app_reviews({"feed": {"entry": {
            "author": {"name": {"label": "r"}}, "im:rating": {"label": "1"}, "id": {"label": "7"},
            "title": {"label": "Crashes"}, "content": {"label": "Lost my data"}}}}, 5)
        self.store.add_evidence(se + review)
        got = {e["source"]: [s["id"] for s in e["signals"]] for e in self.store.evidence(min_weight=0)}
        self.assertEqual(got, {"stackexchange": ["software_request"], "appstore": ["low_rating"]})

    def test_quote_must_be_verbatim(self):
        row = {"title": "Ask HN", "text": "I would   pay for a tool\nthat reconciles payouts"}
        self.assertTrue(quote_in_text("i would pay for a tool that reconciles", row))
        self.assertFalse(quote_in_text("I would pay $50 a month", row))
        self.assertFalse(quote_in_text("  ", row))

    def _opp(self, **over):
        ids = [e["id"] for e in self.store.evidence(min_weight=0, limit=50)]
        base = {"id": "stripe-payout-reconciliation", "title": "Stripe 对账", "direction": "ai_saas",
                "problem": "p", "audience": "a", "counter_evidence": "Stripe 可能自己做",
                "evidence": [{"id": i, "quote": "I would pay for a tool"} for i in ids],
                "dims": {d: {"score": 80, "basis": "judged", "reason": "r"} for d in self.profiles["dimensions"]}}
        base.update(over)
        return base

    def _score(self, opp):
        self.store.upsert_opportunity(opp, [(e["id"], e["quote"]) for e in opp["evidence"]])
        return scoring.score_opportunity(self.store.opportunities(opp["id"])[0],
                                         self.store.opportunity_evidence(opp["id"]), self.profiles)

    def test_evidence_gate(self):
        self.store.add_evidence(sources.parse_hn(hn_payload(4)))
        res = self._score(self._opp())
        self.assertEqual(res["status"], "INSUFFICIENT_EVIDENCE")
        self.assertIsNone(res["final"])

    def test_scoring_paths(self):
        self.store.add_evidence(sources.parse_hn(hn_payload(6)))
        res = self._score(self._opp())
        self.assertEqual((res["status"], res["final"], res["tier"], res["confidence"]), ("SCORED", 80.0, "pursue", "low"))
        self.assertEqual(res["stats"]["authors"], 6)
        self.assertEqual(res["stats"]["willingness_to_pay_mentions"], 6)

        opp = self._opp()
        opp["dims"]["timing"] = None
        opp["dims"]["feasibility"] = {"score": 10, "basis": "measured", "reason": "r"}
        res = self._score(opp)
        w = self.profiles["directions"]["ai_saas"]["weights"]
        mean = (80 * (1 - w["timing"] - w["feasibility"]) + 10 * w["feasibility"]) / (1 - w["timing"])
        self.assertAlmostEqual(res["final"], round(mean * (10 / 25) * (5 / 6), 1))
        self.assertEqual(res["confidence"], "medium")

        self.assertEqual(self._score(self._opp(counter_evidence=""))["status"], "NEEDS_SKEPTIC_PASS")
        opp = self._opp()
        opp["dims"]["monetization"] = None
        self.assertEqual(self._score(opp)["status"], "INCOMPLETE")
        res = self._score(self._opp(kill_checks=[{"name": "平台一键内置", "verdict": "fail"}]))
        self.assertEqual((res["tier"], res["failed_kill_checks"]), ("watch", ["平台一键内置"]))

    def test_validation_messages(self):
        errs = scoring.validate_opportunity({"id": "Bad ID", "direction": "x", "evidence": [],
                                             "dims": {"demand": {"score": 140, "basis": "guess"}, "nope": {}}},
                                            self.profiles)
        text = " | ".join(errs)
        errs += scoring.validate_opportunity({"closest_oss": "not a repo"}, self.profiles)
        text = " | ".join(errs)
        for needle in ("lowercase slug", "title is required", "direction must be", "non-empty list",
                       "0-100", "'measured' or 'judged'", "unknown dimension", "closest_oss must be"):
            self.assertIn(needle, text)

    def test_leaderboard_and_delta(self):
        self.store.add_evidence(sources.parse_hn(hn_payload(6)))
        opp = self._opp()
        self.store.save_score("2026-12-01T00:00:00Z", opp["id"], self._score(opp))
        opp["dims"]["demand"]["score"] = 60
        self.store.save_score("2026-12-08T00:00:00Z", opp["id"], self._score(opp))
        self.store.upsert_opportunity(self._opp(id="thin-idea", title="证据不足的点子", evidence=[]), [])
        self.store.save_score("2026-12-08T00:00:00Z", "thin-idea", scoring.score_opportunity(
            self.store.opportunities("thin-idea")[0], [], self.profiles))
        self.store.save_oss(opp["id"], [oss.assess({"full_name": "a/b", "url": "https://github.com/a/b",
                                                   "stars": 1500, "license": "AGPL-3.0", "pushed_at": "2020-01-01"})])
        path, n = report.write(self.store, self.profiles, self.tmp.name)
        board = read(path)
        self.assertEqual(n, 2)
        self.assertIn("| 1 | [Stripe 对账](opportunities/stripe-payout-reconciliation.md) | AI SaaS（月订阅） | 75.0 | -5.0 "
                      "| 推进 | 低 | 6 / hn | 已查 1 个候选，未选定 | 已发现 |", board)
        self.assertIn("观察名单", board)
        self.assertIn("证据不足", board)
        card = read(os.path.join(self.tmp.name, "opportunities", opp["id"] + ".md"))
        self.assertIn("AGPL-3.0", card)
        self.assertIn("[原文](https://news.ycombinator.com/item?id=", card)


class OpenSource(unittest.TestCase):
    def test_license_classes(self):
        cases = {"MIT": "permissive", "Apache-2.0": "permissive", "MPL-2.0": "weak_copyleft", "GPL-3.0": "copyleft",
                 "GPL-3.0-or-later": "copyleft", "AGPL-3.0": "network_copyleft", "CC-BY-NC-SA-4.0": "restricted",
                 None: "none", "NOASSERTION": "unknown"}
        for spdx, cls in cases.items():
            self.assertEqual(oss.classify_license(spdx), cls, spdx)

    def test_activity_and_assess(self):
        today = dt.datetime(2026, 12, 24, tzinfo=dt.timezone.utc)
        self.assertEqual(oss.activity("2026-12-01T00:00:00Z", today=today), "active")
        self.assertEqual(oss.activity("2026-05-01T00:00:00Z", today=today), "slowing")
        self.assertEqual(oss.activity("2025-01-01T00:00:00Z", today=today), "stale")
        self.assertEqual(oss.activity("2026-12-01T00:00:00Z", archived=True, today=today), "archived")
        a = oss.assess({"full_name": "a/b", "stars": 5000, "license": "MIT", "pushed_at": "2026-12-01"}, today)
        self.assertTrue(a["commercial_use"])
        self.assertEqual(len(a["notes"]), 2)
        self.assertFalse(oss.assess({"full_name": "c/d", "stars": 3, "license": None, "pushed_at": ""})["commercial_use"])


class CommandLine(unittest.TestCase):
    """Whole flow through the CLI with the network replaced by fixtures."""

    def run_cli(self, *argv):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = radar.main(["--home", self.home, *argv])
        return code, json.loads(buf.getvalue())

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = os.path.join(self.tmp.name, "data")
        self._orig = (sources.hn_search, sources.github_search_repos, radar.PAUSE)
        radar.PAUSE = 0
        calls = {"n": 0}

        def fake_hn(q, kind, since, limit):
            calls["n"] += 1
            if calls["n"] == 2:
                raise SourceError("hn", "u", 403, "blocked")
            return sources.parse_hn(hn_payload(6), q) if calls["n"] == 1 else []
        sources.hn_search = fake_hn
        sources.github_search_repos = lambda q, limit=8, sort="stars": sources.parse_repos({"items": [
            {"full_name": "x/recon", "html_url": "https://github.com/x/recon", "stargazers_count": 420,
             "license": {"spdx_id": "MIT"}, "pushed_at": "2026-12-20T00:00:00Z", "description": "d"}]})

    def tearDown(self):
        sources.hn_search, sources.github_search_repos, radar.PAUSE = self._orig
        self.tmp.cleanup()

    def test_flow(self):
        code, res = self.run_cli("collect", "hn", "--topic", "stripe", "--signals", "would_pay")
        self.assertEqual(code, 0)
        self.assertEqual((res["jobs"], res["new"], len(res["errors"])), (3, 6, 1))
        self.assertEqual(res["errors"][0]["status"], 403)

        code, res = self.run_cli("evidence", "--unassigned")
        ids = [e["id"] for e in res["evidence"]]
        self.assertEqual(len(ids), 6)

        opp = {"id": "stripe-recon", "title": "Stripe 对账", "direction": "ai_saas", "problem": "p", "audience": "a",
               "counter_evidence": "c", "oss_queries": ["stripe reconciliation"], "closest_oss": "x/recon",
               "evidence": [{"id": i, "quote": "tired of manually exporting CSVs"} for i in ids],
               "dims": {d: {"score": 70, "basis": "measured", "reason": "r"}
                        for d in scoring.load_profiles()["dimensions"]}}
        f = os.path.join(self.tmp.name, "opps.json")
        bad = dict(opp, evidence=[{"id": ids[0], "quote": "this sentence was never written"}])
        dump([bad], f)
        code, res = self.run_cli("opps", "upsert", f)
        self.assertEqual(code, 1)
        self.assertIn("not verbatim", res["results"][0]["errors"][0])

        dump({"opportunities": [opp]}, f)
        code, res = self.run_cli("opps", "upsert", f)
        self.assertEqual((code, res["results"][0]["action"], res["results"][0]["evidence_total"]), (0, "created", 6))
        self.assertEqual(self.run_cli("evidence", "--unassigned")[1]["count"], 0)

        code, res = self.run_cli("oss-check", "--opp", "stripe-recon")
        self.assertEqual((res["candidates"][0]["license_class"], res["saved_to"]), ("permissive", "stripe-recon"))
        code, res = self.run_cli("score")
        self.assertEqual((res["results"][0]["final"], res["results"][0]["tier"]), (70.0, "test"))
        code, res = self.run_cli("leaderboard")
        self.assertIn("[x/recon](https://github.com/x/recon) · MIT · 420★ · 活跃", read(res["leaderboard"]))
        self.assertEqual(self.run_cli("opps", "list")[1]["opportunities"][0]["last_final"], 70.0)
        self.assertEqual(self.run_cli("stats")[1]["opportunities"], 1)

        code, res = self.run_cli("brief", "stripe-recon")
        text = read(res["brief"])
        for needle in ("# 开发简报：Stripe 对账", "tired of manually exporting CSVs", "[x/recon](https://github.com/x/recon)",
                       "能否闭源商用：可以", "（待填"):
            self.assertIn(needle, text)
        self.assertEqual(self.run_cli("stage", "stripe-recon")[1]["stage"], "discovered")
        self.run_cli("stage", "stripe-recon", "building", "--note", "开始做")
        self.run_cli("stage", "stripe-recon", "earning", "--revenue", "120.5", "--note", "12 月")
        code, res = self.run_cli("stage", "stripe-recon", "earning", "--revenue", "30")
        self.assertEqual((res["stage"], res["revenue"], res["score_when_building_started"]),
                         ("earning", {"USD": 150.5}, 70.0))
        self.assertEqual(self.run_cli("stage", "stripe-recon", "earning", "--revenue", "-5")[0], 1)
        self.assertEqual(self.run_cli("outcomes")[1]["outcomes"][0]["revenue"], {"USD": 150.5})
        self.run_cli("leaderboard")
        self.assertIn("| 有收入 · 累计 150.5 USD |", read(os.path.join(self.home, "leaderboard.md")))

    def test_scan_gives_up_on_a_dead_source_and_topics_summarise(self):
        saved = (sources.se_latest, sources.reddit_search, sources.hn_search)
        down = {"n": 0}

        def dead(*a, **k):
            down["n"] += 1
            raise SourceError("reddit", "u", 500, "Technical difficulties")
        se_items = [{"question_id": i, "title": f"Free alternative to Zendesk for a team of {i}", "body": "<p>x</p>",
                     "link": f"https://softwarerecs.stackexchange.com/q/{i}", "owner": {"display_name": f"u{i}"},
                     "creation_date": 1798000000, "score": 1, "tags": ["helpdesk", "gratis"]} for i in (1, 2, 3)]
        sources.se_latest = lambda site, limit: sources.parse_se({"items": se_items}, site, "latest")
        sources.reddit_search = dead
        sources.hn_search = lambda q, kind, since, limit: []
        try:
            code, res = self.run_cli("scan", "--only", "hn,se,reddit")
        finally:
            sources.se_latest, sources.reddit_search, sources.hn_search = saved
        self.assertEqual((code, res["new_by_source"]["se"], down["n"]), (0, 3, radar.GIVE_UP_AFTER))
        self.assertEqual(res["skipped_after_repeated_failures"]["reddit"], 6 * 8 - radar.GIVE_UP_AFTER)
        self.assertEqual(self.run_cli("scan", "--only", "nope")[0], 1)
        code, res = self.run_cli("topics")
        self.assertEqual(res["products_people_want_to_replace"][0], {"name": "Zendesk", "authors": 3})
        self.assertIn({"name": "helpdesk", "authors": 3}, res["question_tags"])
        self.assertIn("zendesk", [x["name"] for x in res["frequent_words"]])

    def test_add_checks_rows_and_card_marks_them(self):
        path = os.path.join(self.tmp.name, "found.json")
        dump({"evidence": [
            {"platform": "reddit", "url": "https://www.reddit.com/r/SaaS/comments/abc/x/", "author": "u1",
             "created_at": "2026-12-01", "text": "I would pay for a tool that reconciles Stripe payouts."},
            {"platform": "g2", "url": "ftp://x", "text": "I would pay for a tool that does this for me."},
            {"platform": "G2 Reviews", "url": "https://g2.com/x", "text": "I would pay for a tool that does this."},
            {"platform": "g2", "url": "https://g2.com/y", "text": "too short"}]}, path)
        code, res = self.run_cli("add", path, "--topic", "stripe")
        self.assertEqual((code, res["new"], [r["index"] for r in res["rejected"]]), (0, 1, [1, 2, 3]))
        self.assertEqual(self.run_cli("add", path)[1]["duplicates"], 1)
        code, ev = self.run_cli("evidence", "--source", "reddit")
        self.assertEqual((ev["count"], ev["evidence"][0]["signals"]), (1, ["would_pay"]))
        dump({"opportunities": [{"id": "m", "title": "t", "direction": "default", "problem": "p", "audience": "a",
                                       "evidence": [{"id": ev["evidence"][0]["id"], "quote": "I would pay for a tool"}]}]}, path)
        self.assertTrue(self.run_cli("opps", "upsert", path)[1]["results"][0]["stored"])
        self.run_cli("score")
        self.run_cli("leaderboard")
        self.assertIn("reddit（代理录入，脚本未抓取原页）", read(os.path.join(self.home, "opportunities", "m.md")))

    def test_web_queries_and_charts(self):
        code, res = self.run_cli("web-queries", "--platforms", "reddit,g2", "--signals", "would_pay", "--topic", "crm")
        self.assertEqual([q["query"] for q in res["queries"]],
                         ['site:reddit.com "I would pay for" crm', 'site:g2.com "I would pay for" crm'])
        self.assertEqual(self.run_cli("web-queries", "--platforms", "myspace")[0], 1)
        feed = {"feed": {"entry": {"id": {"attributes": {"im:id": "42"}}, "im:name": {"label": "Invoicer"},
                                   "im:price": {"label": "$4.99"}, "category": {"attributes": {"label": "Business"}}}}}
        self.assertEqual(sources.parse_app_chart(feed),
                         [{"app_id": "42", "name": "Invoicer", "price": "$4.99", "genre": "Business"}])
        with self.assertRaises(ValueError):
            sources.appstore_chart("grossing", "nope")

    def test_brief_needs_a_score_unless_forced(self):
        store = Store(self.home)
        store.upsert_opportunity({"id": "x", "title": "t", "direction": "default", "problem": "p", "audience": "a"}, [])
        store.close()
        self.assertEqual(self.run_cli("brief", "x")[0], 1)
        code, res = self.run_cli("brief", "x", "--force")
        self.assertEqual(code, 0)
        self.assertIn("还没有通过打分", read(res["brief"]))
        self.assertEqual(self.run_cli("brief", "missing")[0], 1)

    def test_all_jobs_failing_is_an_error_exit(self):
        def boom(*a, **k):
            raise SourceError("hn", "u", 403, "blocked")
        sources.hn_search = boom
        code, res = self.run_cli("collect", "hn", "--signals", "automate")
        self.assertEqual((code, res["new"], len(res["errors"])), (2, 0, 3))


if __name__ == "__main__":
    unittest.main()
