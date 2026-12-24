"""Deterministic scoring. The agent judges each dimension; this module does the gates and the arithmetic."""
import datetime as dt
import json
import math
import os
import re

from .store import SLUG

PROFILES_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "references", "profiles.json")
BASES = ("measured", "judged")


def load_profiles(path=None):
    with open(path or PROFILES_PATH, encoding="utf-8") as f:
        p = json.load(f)
    for name, d in p["directions"].items():
        total = sum(d["weights"].values())
        if abs(total - 1) > 1e-6 or set(d["weights"]) != set(p["dimensions"]):
            raise ValueError(f"profile {name}: weights must cover all dimensions and sum to 1 (got {total})")
    return p


def validate_opportunity(opp, profiles):
    """Return a list of problems; empty means the object can be stored."""
    errs = []
    if not SLUG.match(str(opp.get("id") or "")):
        errs.append("id must be a lowercase slug like 'invoice-ocr-for-freelancers'")
    for field in ("title", "problem", "audience"):
        if not str(opp.get(field) or "").strip():
            errs.append(f"{field} is required")
    if opp.get("direction") not in profiles["directions"]:
        errs.append(f"direction must be one of: {', '.join(profiles['directions'])}")
    ev = opp.get("evidence")
    if not isinstance(ev, list) or not ev:
        errs.append("evidence must be a non-empty list of {id, quote}")
    else:
        for i, e in enumerate(ev):
            if not isinstance(e, dict) or not e.get("id") or not str(e.get("quote") or "").strip():
                errs.append(f"evidence[{i}] needs both id and quote")
    for name, d in (opp.get("dims") or {}).items():
        if name not in profiles["dimensions"]:
            errs.append(f"unknown dimension '{name}'")
            continue
        if d is None:
            continue
        s = d.get("score") if isinstance(d, dict) else None
        if not isinstance(s, (int, float)) or isinstance(s, bool) or not 0 <= s <= 100:
            errs.append(f"dims.{name}.score must be a number 0-100")
        if not isinstance(d, dict) or d.get("basis") not in BASES:
            errs.append(f"dims.{name}.basis must be 'measured' or 'judged'")
        if not isinstance(d, dict) or not str(d.get("reason") or "").strip():
            errs.append(f"dims.{name}.reason is required")
    pick = opp.get("closest_oss")
    if pick and not re.match(r"^[\w.-]+/[\w.-]+$", str(pick)):
        errs.append("closest_oss must be 'owner/repo', or 'none' written as null")
    for i, k in enumerate(opp.get("kill_checks") or []):
        if not isinstance(k, dict) or not k.get("name") or k.get("verdict") not in ("pass", "fail"):
            errs.append(f"kill_checks[{i}] needs name and verdict 'pass' or 'fail'")
    return errs


def evidence_stats(rows, today=None):
    """Counts the agent should lean on when judging demand and timing."""
    today = today or dt.datetime.now(dt.timezone.utc)
    cutoff = (today - dt.timedelta(days=30)).strftime("%Y-%m-%d")
    authors = {(r["source"], r["author"]) for r in rows if r.get("author")}
    sources = sorted({r["source"] for r in rows})
    dated = [r for r in rows if r.get("created_at")]
    recent = sum(1 for r in dated if r["created_at"][:10] >= cutoff)
    mix = {}
    for r in rows:
        for s in r.get("signals") or []:
            mix[s["id"]] = mix.get(s["id"], 0) + 1
    return {
        "evidence": len(rows), "authors": len(authors), "sources": sources,
        "recent_30d_share": round(recent / len(dated), 2) if dated else None,
        "willingness_to_pay_mentions": mix.get("would_pay", 0), "signal_mix": mix,
        "suggested": {"frequency_score": round(min(100, math.log(len(authors) + 1) * 20))},
    }


def gate(stats, profiles):
    g = profiles["gate"]
    ok = stats["authors"] >= g["min_authors"] or (
        len(stats["sources"]) >= g["alt_min_sources"] and stats["evidence"] >= g["alt_min_evidence"])
    need = (f"至少 {g['min_authors']} 位不同作者，或至少 {g['alt_min_sources']} 个来源且合计 "
            f"{g['alt_min_evidence']} 条证据")
    return ok, need


def score_opportunity(opp, rows, profiles):
    stats = evidence_stats(rows)
    result = {"opp_id": opp["id"], "direction": opp["direction"], "stats": stats,
              "final": None, "tier": None, "confidence": None}
    ok, need = gate(stats, profiles)
    if not ok:
        return result | {"status": "INSUFFICIENT_EVIDENCE",
                         "why": f"现有 {stats['authors']} 位作者、{len(stats['sources'])} 个来源、"
                                f"{stats['evidence']} 条证据，未达门槛（{need}）"}
    dims = {k: v for k, v in (opp.get("dims") or {}).items() if v}
    missing = [m for m in profiles["mandatory"] if m not in dims]
    if missing:
        return result | {"status": "INCOMPLETE", "why": f"必填维度还没打分：{', '.join(missing)}"}
    if not str(opp.get("counter_evidence") or "").strip():
        return result | {"status": "NEEDS_SKEPTIC_PASS", "why": "还没写反证（counter_evidence）"}

    weights = profiles["directions"][opp["direction"]]["weights"]
    wsum = sum(weights[d] for d in dims)
    base = sum(weights[d] * dims[d]["score"] for d in dims) / wsum
    floor = profiles["floor"]
    penalty = 1.0
    for d in dims.values():
        if d["score"] < floor:
            penalty *= d["score"] / floor
    completeness = len(dims) / len(profiles["dimensions"])
    final = round(base * penalty * completeness, 1)

    tier = next(name for cut, name in profiles["tiers"] if final >= cut)
    failed = [k["name"] for k in opp.get("kill_checks") or [] if k["verdict"] == "fail"]
    if failed and tier in ("pursue", "test"):
        tier = "watch"
    measured = sum(1 for d in dims.values() if d["basis"] == "measured")
    if completeness == 1 and measured >= 3:
        confidence = "high"
    elif len(dims) >= 5 and measured >= 1:
        confidence = "medium"
    else:
        confidence = "low"
    return result | {
        "status": "SCORED", "final": final, "tier": tier, "confidence": confidence,
        "breakdown": {"weighted_mean": round(base, 1), "floor_penalty": round(penalty, 3),
                      "completeness": round(completeness, 2), "weights": weights,
                      "dims": {k: v["score"] for k, v in dims.items()}, "measured_dims": measured},
        "failed_kill_checks": failed,
    }
