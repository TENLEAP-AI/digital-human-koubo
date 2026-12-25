"""Evidence store: append-only JSONL as the raw record, SQLite as the queryable index."""
import datetime as dt
import hashlib
import json
import os
import re
import sqlite3

from . import signals

SCHEMA = """
CREATE TABLE IF NOT EXISTS evidence (
  id TEXT PRIMARY KEY, source TEXT NOT NULL, kind TEXT, native_id TEXT, url TEXT, author TEXT,
  created_at TEXT, title TEXT, text TEXT, score REAL, meta TEXT, query TEXT, topic TEXT,
  content_hash TEXT, signals TEXT, signal_weight INTEGER DEFAULT 0, collected_at TEXT,
  topic_near INTEGER DEFAULT 1
);
CREATE INDEX IF NOT EXISTS evidence_hash ON evidence(content_hash);
CREATE INDEX IF NOT EXISTS evidence_weight ON evidence(signal_weight);
CREATE TABLE IF NOT EXISTS opportunities (
  id TEXT PRIMARY KEY, title TEXT, direction TEXT, data TEXT, created_at TEXT, updated_at TEXT
);
CREATE TABLE IF NOT EXISTS opportunity_evidence (
  opp_id TEXT, evidence_id TEXT, quote TEXT, PRIMARY KEY (opp_id, evidence_id)
);
CREATE TABLE IF NOT EXISTS score_runs (
  run_id TEXT, opp_id TEXT, scored_at TEXT, status TEXT, final REAL, tier TEXT, confidence TEXT,
  detail TEXT, PRIMARY KEY (run_id, opp_id)
);
CREATE TABLE IF NOT EXISTS stage_log (
  opp_id TEXT, at TEXT, stage TEXT, note TEXT, revenue REAL, currency TEXT, score_at REAL
);
CREATE TABLE IF NOT EXISTS oss_candidates (
  opp_id TEXT, full_name TEXT, data TEXT, checked_at TEXT, PRIMARY KEY (opp_id, full_name)
);
"""


def now():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def normalise(text):
    return " ".join((text or "").lower().split())


def evidence_id(source, native_id):
    return hashlib.sha1(f"{source}:{native_id}".encode()).hexdigest()[:16]


def content_hash(title, text):
    return hashlib.sha1(normalise(f"{title} {text}").encode()).hexdigest()[:16]


def base_signals(row):
    """Signals implied by where a row came from, independent of its wording."""
    meta = row.get("meta") or {}
    if row["source"] == "appstore" and meta.get("rating", 5) <= 2:
        return [{"id": "low_rating", "cat": "complaint", "weight": 2, "match": f"{meta['rating']}-star review"}]
    if row["source"] == "stackexchange" and meta.get("site") == "softwarerecs":
        return [{"id": "software_request", "cat": "seeking", "weight": 3,
                 "match": "question on Software Recommendations"}]
    return []


class Store:
    def __init__(self, home):
        self.home = os.path.abspath(home)
        os.makedirs(os.path.join(self.home, "raw"), exist_ok=True)
        self.db = sqlite3.connect(os.path.join(self.home, "radar.db"))
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)

    def close(self):
        if self.db is not None:
            self.db.commit()
            self.db.close()
            self.db = None

    # ------------------------------------------------------------ evidence

    def add_evidence(self, rows, topic=""):
        """Insert new evidence. Returns (new, duplicate) counts.

        A row is a duplicate if its id is known, or if the same author already posted
        identical text on the same source (cross-posts and re-fetches).
        """
        new = dup = 0
        stamp = now()
        raw_path = os.path.join(self.home, "raw", f"{stamp[:10]}.jsonl")
        with open(raw_path, "a", encoding="utf-8") as raw:
            for r in rows:
                eid = evidence_id(r["source"], r["native_id"])
                chash = content_hash(r.get("title"), r.get("text"))
                clash = self.db.execute(
                    "SELECT 1 FROM evidence WHERE id=? OR (content_hash=? AND source=? AND author=?)",
                    (eid, chash, r["source"], r.get("author") or "")).fetchone()
                if clash:
                    dup += 1
                    continue
                body = f"{r.get('title') or ''}\n{r.get('text') or ''}"
                matches = signals.classify(body)
                # A review of an app found by searching the topic is on topic by construction.
                near = r["source"] == "appstore" or signals.topic_near(body, topic, matches)
                matches += base_signals(r)
                self.db.execute(
                    "INSERT INTO evidence VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (eid, r["source"], r.get("kind"), str(r["native_id"]), r.get("url"), r.get("author") or "",
                     r.get("created_at"), r.get("title"), r.get("text"), r.get("score"),
                     json.dumps(r.get("meta") or {}, ensure_ascii=False), r.get("query"), topic, chash,
                     json.dumps(matches, ensure_ascii=False), signals.total_weight(matches), stamp, int(near)))
                raw.write(json.dumps({**r, "id": eid, "topic": topic, "collected_at": stamp},
                                     ensure_ascii=False) + "\n")
                new += 1
        self.db.commit()
        return new, dup

    def evidence(self, min_weight=0, since=None, topic=None, source=None, unassigned=False, limit=200,
                 off_topic=False):
        sql = "SELECT * FROM evidence WHERE signal_weight >= ?"
        args = [min_weight]
        if not off_topic:
            sql += " AND topic_near = 1"
        if since:
            sql += " AND created_at >= ?"
            args.append(since)
        if topic:
            sql += " AND topic = ?"
            args.append(topic)
        if source:
            sql += " AND source = ?"
            args.append(source)
        if unassigned:
            sql += " AND id NOT IN (SELECT evidence_id FROM opportunity_evidence)"
        sql += " ORDER BY signal_weight DESC, score DESC, created_at DESC LIMIT ?"
        args.append(limit)
        return [self._ev(r) for r in self.db.execute(sql, args)]

    def get_evidence(self, eid):
        r = self.db.execute("SELECT * FROM evidence WHERE id=?", (eid,)).fetchone()
        return self._ev(r) if r else None

    @staticmethod
    def _ev(r):
        d = dict(r)
        d["meta"] = json.loads(d["meta"] or "{}")
        d["signals"] = json.loads(d["signals"] or "[]")
        return d

    # ------------------------------------------------------------ opportunities

    def upsert_opportunity(self, opp, links):
        """links: [(evidence_id, quote)]. Evidence links accumulate across runs."""
        stamp = now()
        row = self.db.execute("SELECT created_at FROM opportunities WHERE id=?", (opp["id"],)).fetchone()
        data = json.dumps({k: v for k, v in opp.items() if k != "evidence"}, ensure_ascii=False)
        if row:
            self.db.execute("UPDATE opportunities SET title=?, direction=?, data=?, updated_at=? WHERE id=?",
                            (opp["title"], opp["direction"], data, stamp, opp["id"]))
        else:
            self.db.execute("INSERT INTO opportunities VALUES (?,?,?,?,?,?)",
                            (opp["id"], opp["title"], opp["direction"], data, stamp, stamp))
        for eid, quote in links:
            self.db.execute("INSERT OR REPLACE INTO opportunity_evidence VALUES (?,?,?)", (opp["id"], eid, quote))
        self.db.commit()
        return "updated" if row else "created"

    def opportunities(self, opp_id=None):
        sql, args = "SELECT * FROM opportunities", []
        if opp_id:
            sql, args = sql + " WHERE id=?", [opp_id]
        out = []
        for r in self.db.execute(sql + " ORDER BY id", args):
            d = json.loads(r["data"])
            d.update(id=r["id"], created_at=r["created_at"], updated_at=r["updated_at"])
            out.append(d)
        return out

    def opportunity_evidence(self, opp_id):
        rows = self.db.execute(
            "SELECT e.*, oe.quote AS quote FROM opportunity_evidence oe JOIN evidence e ON e.id = oe.evidence_id "
            "WHERE oe.opp_id=? ORDER BY e.signal_weight DESC, e.score DESC", (opp_id,))
        out = []
        for r in rows:
            d = self._ev(r)
            out.append(d)
        return out

    # ------------------------------------------------------------ scores

    def save_score(self, run_id, opp_id, result):
        self.db.execute("INSERT OR REPLACE INTO score_runs VALUES (?,?,?,?,?,?,?,?)",
                        (run_id, opp_id, now(), result["status"], result.get("final"), result.get("tier"),
                         result.get("confidence"), json.dumps(result, ensure_ascii=False)))
        self.db.commit()

    def score_history(self, opp_id, limit=2):
        rows = self.db.execute("SELECT * FROM score_runs WHERE opp_id=? ORDER BY run_id DESC LIMIT ?",
                               (opp_id, limit))
        return [json.loads(r["detail"]) | {"run_id": r["run_id"], "scored_at": r["scored_at"]} for r in rows]

    # ------------------------------------------------------------ open-source candidates

    def save_oss(self, opp_id, candidates):
        stamp = now()
        for c in candidates:
            self.db.execute("INSERT OR REPLACE INTO oss_candidates VALUES (?,?,?,?)",
                            (opp_id, c["full_name"], json.dumps(c, ensure_ascii=False), stamp))
        self.db.commit()

    def oss(self, opp_id):
        rows = self.db.execute("SELECT data FROM oss_candidates WHERE opp_id=?", (opp_id,))
        return sorted((json.loads(r["data"]) for r in rows), key=lambda c: -c.get("stars", 0))

    # ------------------------------------------------------------ pipeline stage and revenue

    def log_stage(self, opp_id, stage, note="", revenue=None, currency=None):
        """Record a stage change and/or revenue. The score at that moment is kept for later calibration."""
        hist = self.score_history(opp_id, 1)
        self.db.execute("INSERT INTO stage_log VALUES (?,?,?,?,?,?,?)",
                        (opp_id, now(), stage, note, revenue, currency, hist[0].get("final") if hist else None))
        self.db.commit()

    def pipeline(self, opp_id):
        rows = [dict(r) for r in self.db.execute(
            "SELECT * FROM stage_log WHERE opp_id=? ORDER BY rowid", (opp_id,))]
        revenue = {}
        for r in rows:
            if r["revenue"]:
                revenue[r["currency"]] = round(revenue.get(r["currency"], 0) + r["revenue"], 2)
        building = next((r for r in rows if r["stage"] == "building"), None)
        return {"stage": rows[-1]["stage"] if rows else "discovered", "since": rows[-1]["at"] if rows else None,
                "revenue": revenue, "score_when_building_started": building["score_at"] if building else None,
                "log": rows}

    def stats(self):
        q = lambda s: self.db.execute(s).fetchall()
        return {
            "evidence": q("SELECT COUNT(*) FROM evidence")[0][0],
            "by_source": {r[0]: r[1] for r in q("SELECT source, COUNT(*) FROM evidence GROUP BY source")},
            "with_signal": q("SELECT COUNT(*) FROM evidence WHERE signal_weight > 0")[0][0],
            "off_topic": q("SELECT COUNT(*) FROM evidence WHERE topic_near = 0")[0][0],
            "unassigned_with_signal": q(
                "SELECT COUNT(*) FROM evidence WHERE signal_weight > 0 AND topic_near = 1 AND id NOT IN "
                "(SELECT evidence_id FROM opportunity_evidence)")[0][0],
            "opportunities": q("SELECT COUNT(*) FROM opportunities")[0][0],
            "score_runs": q("SELECT COUNT(DISTINCT run_id) FROM score_runs")[0][0],
        }


SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def quote_in_text(quote, evidence_row):
    """True if the quote appears verbatim (ignoring case and whitespace) in the evidence."""
    q = normalise(quote)
    return bool(q) and q in normalise(f"{evidence_row.get('title') or ''} {evidence_row.get('text') or ''}")
