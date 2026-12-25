"""Demand-signal phrase families.

Eight primary families mirror the phrases the workflow hunts for; two secondary ones
(workaround, churn) are evidence of pain strong enough that people already acted on it.
Weights are a starting point and have not been validated against outcomes.
"""
import re

SIGNALS = [
    {
        "id": "wish_tool", "zh": "希望有人开发一个工具", "cat": "unmet_need", "weight": 4,
        "queries": ["I wish there was a tool", "I wish there was an app", "why isn't there a tool"],
        "patterns": [
            r"\bi wish (?:there (?:was|were|is|existed)|someone (?:would|could) (?:build|make)|i (?:could|had))\b",
            r"\bwhy (?:isn'?t there|is there no|doesn'?t (?:anyone|someone))\b",
            r"\bif only there (?:was|were)\b",
            r"\bsomeone (?:should|needs to|please) (?:build|make)\b",
            r"\b(?:there'?s|there is) no (?:good|easy|simple|decent|real) (?:way|tool|app|solution|option)\b",
        ],
    },
    {
        "id": "alternative", "zh": "正在寻找替代产品", "cat": "switching", "weight": 4,
        "queries": ["is there an alternative to", "alternative to", "switching from"],
        "patterns": [
            r"\balternatives? (?:to|for)\b",
            r"\breplacements? for\b",
            r"\b(?:switch(?:ed|ing)?|migrat(?:ed?|ing)|mov(?:ed?|ing)) (?:away )?from\b",
        ],
    },
    {
        "id": "too_expensive", "zh": "存在低价替代机会", "cat": "pricing_objection", "weight": 4,
        "queries": ["why is this so expensive", "too expensive", "overpriced"],
        "patterns": [
            r"\bso (?:damn |freaking |ridiculously )?expensive\b",
            r"\btoo (?:expensive|pricey|costly)\b",
            r"\boverpriced\b",
            r"\bprice (?:hike|increase|jump)s?\b",
            r"\bcan'?t (?:afford|justify)\b",
            r"\bnot worth (?:the|it|\$)",
            r"\brip[- ]?off\b",
        ],
    },
    {
        "id": "would_pay", "zh": "明确的付费意愿", "cat": "willingness_to_pay", "weight": 5,
        "queries": ["I would pay for", "I'd pay for", "happy to pay for"],
        "patterns": [
            r"\bi(?:'d| would)(?: happily| gladly| definitely| totally| easily)? pay\b",
            r"\b(?:happy|willing|glad) to pay\b",
            r"\bwould (?:happily |gladly )?pay (?:for|good money|\$)",
            r"\btake my money\b",
            r"\bworth paying for\b",
        ],
    },
    {
        "id": "automate", "zh": "自动化需求", "cat": "automation", "weight": 3,
        "queries": ["how do I automate", "is there a way to automate", "how can I automate"],
        "patterns": [
            r"\bhow (?:do|can|could|would|should) (?:i|we|you|one) automate\b",
            r"\bhow to automate\b",
            r"\b(?:any|a|some) way to automate\b",
            r"\bautomat(?:e|ing) (?:this|that|the|my|our|these|it)\b",
        ],
    },
    {
        "id": "tired_manual", "zh": "重复劳动痛点", "cat": "manual_toil", "weight": 4,
        "queries": ["tired of manually", "sick of manually", "manually every week"],
        "patterns": [
            r"\b(?:tired|sick|fed up) of (?:manually|having to|doing|copy)",
            r"\bmanually (?:\w+ ){0,4}(?:every|each) (?:single )?(?:day|week|month|time|morning)\b",
            r"\bcopy(?:ing)?[- ](?:and[- ])?past(?:e|ing)\b.{0,60}\b(?:every|each|hours?|all day|tedious)\b",
            r"\b(?:tedious|time[- ]consuming|mind[- ]numbing|soul[- ]crushing)\b",
            r"\b(?:do|doing|done) (?:it|this|that|everything) (?:all )?by hand\b",
        ],
    },
    {
        "id": "simple_tool", "zh": "轻量化产品机会", "cat": "seeking", "weight": 3,
        "queries": ["looking for a simple tool", "looking for a lightweight", "just need a simple"],
        "patterns": [
            r"\blooking for (?:a |an |some |something )?(?:simple|lightweight|basic|minimal|easy|no[- ]frills|straightforward)\b",
            r"\b(?:just|only) (?:need|want)s? (?:a|an|something) (?:simple|basic|lightweight|small)\b",
            r"\b(?:too|so|way too) (?:bloated|complicated|complex|heavy|overwhelming)\b",
            r"\boverkill for\b",
            r"\blooking for (?:a|an) (?:tool|app|extension|plugin|service|software|program)\b",
        ],
    },
    {
        "id": "free_alternative", "zh": "现有产品价格或功能不匹配", "cat": "pricing_objection", "weight": 3,
        "queries": ["free alternative to", "open source alternative to", "cheaper alternative to"],
        "patterns": [
            r"\b(?:free|cheaper|cheap|affordable|open[- ]source|self[- ]hosted) alternatives?\b",
            r"\balternatives? that(?:'s| is| are) (?:free|cheaper|open[- ]source)\b",
            r"\bfree (?:version|tier|plan) (?:is|was|got) (?:too limited|useless|gone|removed|crippled)\b",
        ],
    },
    {
        "id": "workaround", "zh": "已经自己动手凑方案", "cat": "workaround", "weight": 3, "queries": [],
        "patterns": [
            r"\bi (?:ended up|wound up) (?:writing|building|making|using)\b",
            r"\b(?:i|we) (?:built|wrote|made|hacked together|cobbled together) (?:my|our) own\b",
            r"\b(?:janky|hacky|ugly) (?:script|spreadsheet|workaround|solution)\b",
        ],
    },
    {
        "id": "churn", "zh": "已经弃用或准备弃用现有产品", "cat": "switching", "weight": 3, "queries": [],
        "patterns": [
            r"\b(?:cancel(?:l?ed|l?ing)|cancel) (?:my|our|the) (?:subscription|plan|account)\b",
            r"\b(?:stopped|quit|gave up on) using\b",
            r"\buninstall(?:ed|ing)\b",
        ],
    },
]

_COMPILED = [(s, [re.compile(p, re.I | re.S) for p in s["patterns"]]) for s in SIGNALS]
BY_ID = {s["id"]: s for s in SIGNALS}
PRIMARY_IDS = [s["id"] for s in SIGNALS if s["queries"]]
MAX_WEIGHT = 10


def classify(text):
    """Return one match per signal family found in text: [{id, cat, weight, match}]."""
    out = []
    if not text:
        return out
    for sig, regs in _COMPILED:
        for rx in regs:
            m = rx.search(text)
            if m:
                lo, hi = max(0, m.start() - 40), min(len(text), m.end() + 60)
                out.append({"id": sig["id"], "cat": sig["cat"], "weight": sig["weight"],
                            "match": " ".join(text[lo:hi].split()), "pos": m.start()})
                break
    # "free alternative to X" also contains "alternative to X"; count that sentence once.
    free = next((m for m in out if m["id"] == "free_alternative"), None)
    if free:
        out = [m for m in out if not (m["id"] == "alternative" and abs(m["pos"] - free["pos"]) <= 40)]
    return out


NEAR_CHARS = 300


def _stem(word):
    w = word.lower()
    for suffix in ("ing", "es", "s", "e"):
        if len(w) - len(suffix) >= 4 and w.endswith(suffix):
            return w[: -len(suffix)]
    return w


def topic_near(text, topic, matches):
    """Is the text about the topic, not just mentioning it somewhere far from the complaint?

    True when a topic word sits within NEAR_CHARS of a phrase match. Rows with no phrase
    match (only source-implied signals) pass if the topic appears at all.
    """
    if not topic:
        return True
    stems = [_stem(w) for w in re.findall(r"[A-Za-z0-9]+", topic) if len(w) > 2]
    if not stems:
        return True
    low = (text or "").lower()
    hits = [m.start() for st in stems for m in re.finditer(re.escape(st), low)]
    if not hits:
        return False
    positions = [m["pos"] for m in matches if "pos" in m]
    if not positions:
        return True
    return any(abs(h - p) <= NEAR_CHARS for h in hits for p in positions)


def total_weight(matches):
    return min(MAX_WEIGHT, sum(m["weight"] for m in matches))


def queries_for(signal_ids=None):
    """(signal_id, phrase) pairs to send to search APIs."""
    ids = signal_ids or PRIMARY_IDS
    unknown = [i for i in ids if i not in BY_ID]
    if unknown:
        raise ValueError(f"unknown signal id(s): {', '.join(unknown)}; known: {', '.join(BY_ID)}")
    return [(i, q) for i in ids for q in BY_ID[i]["queries"]]
