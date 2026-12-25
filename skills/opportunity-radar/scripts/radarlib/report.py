"""Markdown leaderboard and per-opportunity cards."""
import os

TIER_ZH = {"pursue": "推进", "test": "先做小测试", "watch": "观察", "drop": "放弃"}
STATUS_ZH = {"INSUFFICIENT_EVIDENCE": "证据不足", "INCOMPLETE": "维度未填完", "NEEDS_SKEPTIC_PASS": "缺反证"}
DIM_ZH = {"demand": "需求强度", "monetization": "付费意愿与盈利", "competition_gap": "竞争缺口",
          "feasibility": "可行性", "reachability": "可触达性", "timing": "时机"}


def _cell(s):
    return str(s if s is not None else "—").replace("|", "\\|").replace("\n", " ")


def _delta(history):
    if len(history) < 2 or history[0].get("final") is None or history[1].get("final") is None:
        return "新" if len(history) < 2 else "—"
    d = round(history[0]["final"] - history[1]["final"], 1)
    return f"+{d}" if d > 0 else str(d) if d < 0 else "0"


CONF_ZH = {"high": "高", "medium": "中", "low": "低"}
STAGES = ["discovered", "validating", "building", "launched", "earning", "dropped"]
STAGE_ZH = {"discovered": "已发现", "validating": "验证中", "building": "开发中", "launched": "已上架",
            "earning": "有收入", "dropped": "已放弃"}


def _stage(pipe):
    money = "、".join(f"{v:g} {k}" for k, v in pipe["revenue"].items())
    return STAGE_ZH[pipe["stage"]] + (f" · 累计 {money}" if money else "")


USE_ZH = {"permissive": "可以", "weak_copyleft": "可以", "copyleft": "有条件", "network_copyleft": "有条件",
          "restricted": "不可以", "none": "不可以", "unknown": "待核"}
ACTIVITY_ZH = {"active": "活跃", "slowing": "放缓", "stale": "停更", "archived": "已归档", "unknown": "未知"}


def _closest_oss(opp, cands):
    """The repo the agent picked after reading the candidates; never guessed from star counts."""
    if not cands:
        return "未查"
    pick = opp.get("closest_oss")
    c = next((c for c in cands if c["full_name"] == pick), None)
    if not c:
        return f"已查 {len(cands)} 个候选，未选定" if not pick else f"{pick}（不在已查候选里）"
    return (f"[{c['full_name']}]({c['url']}) · {c.get('license') or '无许可证'} · {c['stars']}★ · "
            f"{ACTIVITY_ZH[c['activity']]}")


def build(store, profiles):
    """Return (leaderboard_markdown, {opp_id: card_markdown})."""
    ranked, parked, cards = [], [], {}
    for opp in store.opportunities():
        hist = store.score_history(opp["id"])
        if not hist:
            parked.append((opp, {"status": "UNSCORED", "why": "还没打分", "stats": {}}, []))
            continue
        latest = hist[0]
        (ranked if latest["status"] == "SCORED" else parked).append((opp, latest, hist))
    ranked.sort(key=lambda t: -t[1]["final"])
    zh = lambda d: profiles["directions"][d]["zh"]

    lines = ["# 商业机会排行榜", "",
             "分数由代理逐维度判断、脚本按固定公式汇总。权重和阈值未经回测验证，分数用于排序和取舍，不代表成功概率。", ""]
    if ranked:
        lines += ["| # | 机会 | 方向 | 分数 | 变化 | 结论 | 置信度 | 作者数 / 来源 | 最接近的开源项目 | 阶段 |",
                  "|---|---|---|---|---|---|---|---|---|---|"]
        for i, (opp, s, hist) in enumerate(ranked, 1):
            st = s["stats"]
            lines.append("| " + " | ".join(_cell(x) for x in (
                i, f"[{opp['title']}](opportunities/{opp['id']}.md)", zh(opp["direction"]), s["final"],
                _delta(hist), TIER_ZH[s["tier"]], CONF_ZH[s["confidence"]],
                f"{st['authors']} / {', '.join(st['sources'])}", _closest_oss(opp, store.oss(opp["id"])),
                _stage(store.pipeline(opp["id"])))) + " |")
    else:
        lines.append("还没有通过证据门槛并完成打分的机会。")
    if parked:
        lines += ["", "## 观察名单（未进入排名）", "", "| 机会 | 方向 | 原因 | 证据数 / 作者数 |", "|---|---|---|---|"]
        for opp, s, _ in parked:
            st = s.get("stats") or {}
            lines.append("| " + " | ".join(_cell(x) for x in (
                f"[{opp['title']}](opportunities/{opp['id']}.md)", zh(opp["direction"]),
                f"{STATUS_ZH.get(s['status'], s['status'])}：{s.get('why', '')}",
                f"{st.get('evidence', '—')} / {st.get('authors', '—')}")) + " |")
    for opp, s, hist in ranked + parked:
        cards[opp["id"]] = card(opp, s, hist, store.opportunity_evidence(opp["id"]), store.oss(opp["id"]), zh)
    return "\n".join(lines) + "\n", cards


def card(opp, s, hist, evidence, oss_cands, zh):
    L = [f"# {opp['title']}", "",
         f"- **ID**：`{opp['id']}`　**方向**：{zh(opp['direction'])}",
         f"- **问题**：{opp.get('problem', '')}", f"- **人群**：{opp.get('audience', '')}"]
    if s["status"] == "SCORED":
        b = s["breakdown"]
        L.append(f"- **分数**：{s['final']}（{TIER_ZH[s['tier']]}，置信度{CONF_ZH[s['confidence']]}）= 加权均值 "
                 f"{b['weighted_mean']} × 低分惩罚 {b['floor_penalty']} × 完整度 {b['completeness']}")
    else:
        L.append(f"- **状态**：{STATUS_ZH.get(s['status'], s['status'])}：{s.get('why', '')}")
    if len(hist) > 1:
        L.append("- **分数历史**：" + " ← ".join(f"{h.get('final', '—')}（{h['scored_at'][:10]}）" for h in hist))
    mon = opp.get("monetization") or {}
    if mon:
        L.append(f"- **盈利模式**：{mon.get('model', '')}　价格锚点：{mon.get('price_anchor', '—')}")
    dims = opp.get("dims") or {}
    if dims:
        L += ["", "## 各维度", "", "| 维度 | 分数 | 依据 | 理由 |", "|---|---|---|---|"]
        for k, zhname in DIM_ZH.items():
            d = dims.get(k)
            L.append(f"| {zhname} | {_cell(d['score'] if d else '未填')} | "
                     f"{_cell({'measured': '实测', 'judged': '判断'}.get(d['basis']) if d else '—')} | "
                     f"{_cell(d['reason'] if d else '—')} |")
    L += ["", f"## 证据（{len(evidence)} 条）", ""]
    for e in evidence[:12]:
        sig = "、".join(x["id"] for x in e["signals"]) or "无信号词"
        hand = "（代理录入，脚本未抓取原页）" if e.get("kind") == "manual" else ""
        L.append(f"- 「{' '.join((e.get('quote') or '').split())}」 — {e['source']}{hand} · {e.get('author') or '匿名'} · "
                 f"{(e.get('created_at') or '')[:10]} · {sig} · [原文]({e['url']})")
    if len(evidence) > 12:
        L.append(f"- 另有 {len(evidence) - 12} 条，见数据库。")
    L += ["", "## 反证与边界", "", opp.get("counter_evidence") or "未填写。"]
    if opp.get("kill_checks"):
        L += ["", "## 淘汰检查", ""]
        L += [f"- {'✗ 未通过' if k['verdict'] == 'fail' else '✓ 通过'} · {k['name']}：{k.get('note', '')}"
              for k in opp["kill_checks"]]
    if opp.get("existing_solutions"):
        L += ["", "## 现有方案", "", "| 产品 | 定价 | 用户的不满 |", "|---|---|---|"]
        L += [f"| {_cell(x.get('name'))} | {_cell(x.get('pricing'))} | {_cell(x.get('complaint'))} |"
              for x in opp["existing_solutions"]]
    L += ["", "## 现成开源项目", ""]
    if oss_cands and opp.get("closest_oss"):
        L += [f"读过候选后选定最接近的是 `{opp['closest_oss']}`。下表是搜索到的全部候选，按星标排序，不代表相关性。", ""]
    elif oss_cands:
        L += ["下表是搜索到的候选，按星标排序，不代表相关性；还没有选定最接近的一个。", ""]
    if oss_cands:
        L += ["| 仓库 | 星标 | 许可证 | 能否闭源商用 | 活跃度 | 说明 |", "|---|---|---|---|---|---|"]
        L += [f"| [{c['full_name']}]({c['url']}) | {c['stars']} | {c.get('license') or '无'} | "
              f"{USE_ZH[c['license_class']]} | {ACTIVITY_ZH[c['activity']]} | {_cell(' '.join(c['notes']))} |"
              for c in oss_cands[:8]]
    else:
        L.append("还没有做开源核查（`radar.py oss-check`）。")
    return "\n".join(L) + "\n"


def brief(opp, s, evidence, oss_cands, pipe, zh):
    """Build brief: the facts are filled in from the store; the plan sections are left for the agent."""
    L = [f"# 开发简报：{opp['title']}", "",
         f"- **机会 ID**：`{opp['id']}`　**方向**：{zh(opp['direction'])}　**阶段**：{_stage(pipe)}"]
    if s.get("status") == "SCORED":
        L.append(f"- **当前分数**：{s['final']}（{TIER_ZH[s['tier']]}，置信度{CONF_ZH[s['confidence']]}）")
        if s["tier"] in ("watch", "drop"):
            L.append(f"- **注意**：这个机会的结论是「{TIER_ZH[s['tier']]}」，按规则不应直接开发；"
                     "如果用户坚持要做，先完成下面的验证动作。")
    else:
        L.append(f"- **注意**：这个机会还没有通过打分（{STATUS_ZH.get(s.get('status'), '未打分')}），简报只供参考。")
    L += ["", "## 要解决的问题", "", opp.get("problem", ""), "", f"**谁有这个问题**：{opp.get('audience', '')}",
          "", "## 用户原话", ""]
    for e in evidence[:6]:
        L.append(f"- 「{' '.join((e.get('quote') or '').split())}」 — {e['source']} · "
                 f"{(e.get('created_at') or '')[:10]} · [原文]({e['url']})")
    mon = opp.get("monetization") or {}
    L += ["", "## 收费依据", "", f"- 收费方式：{mon.get('model') or '未定'}",
          f"- 价格锚点：{mon.get('price_anchor') or '证据里没有出现价格'}"]
    for x in opp.get("existing_solutions") or []:
        L.append(f"- 现有方案 {x.get('name')}：定价 {x.get('pricing') or '未查'}；用户的不满：{x.get('complaint') or '—'}")
    L += ["", "## 可用的开源基础", ""]
    pick = next((c for c in oss_cands if c["full_name"] == opp.get("closest_oss")), None)
    if pick:
        L += [f"- [{pick['full_name']}]({pick['url']}) · {pick.get('license') or '无许可证'} · {pick['stars']}★ · "
              f"{ACTIVITY_ZH[pick['activity']]}", f"- 能否闭源商用：{USE_ZH[pick['license_class']]}。{pick['notes'][0]}"]
    else:
        L.append("- 还没有选定可用的开源项目。" + ("" if oss_cands else "先运行 `radar.py oss-check`。"))
    L += ["", "## 已知风险", "", opp.get("counter_evidence") or "还没有写反证。"]
    L += [f"- 未通过的淘汰检查：{k['name']}（{k.get('note', '')}）"
          for k in opp.get("kill_checks") or [] if k["verdict"] == "fail"]
    L += ["", "## 由代理补全（每一项都要写，写不出来说明还不该动手）", "",
          "### 最小可收费版本", "", "- 一个核心动作：（待填，用户做完这一步就得到价值）",
          "- 一个收费点：（待填，在哪一步收钱、收多少、依据是上面哪条证据）",
          "- 明确不做：（待填，至少三项）", "- 技术方案：（待填，基于哪个开源项目或从零写；依赖哪些外部接口）", "",
          "### 上架前的验证动作", "", "- 做什么：（待填，两周内、不超过 100 美元）",
          "- 通过标准：（待填，例如多少人留下邮箱或付订金）", "- 不通过怎么办：（待填）", "",
          "### 销售渠道与上架清单", "", "- 渠道：（待填，按 references/build-and-sell.md 里该方向的建议选一到两个）",
          "- 需要用户本人完成的事：（待填，开发者账号、收款账号、域名等）",
          "- 上架文案和页面：（待填，由代理起草，用户确认后才发布）", "",
          "### 放弃标准", "", "- （待填，上架后多久、收入低于多少就停）"]
    return "\n".join(L) + "\n"


def write_brief(store, profiles, opp_id, out_dir):
    opp = store.opportunities(opp_id)[0]
    hist = store.score_history(opp_id, 1)
    zh = lambda d: profiles["directions"][d]["zh"]
    text = brief(opp, hist[0] if hist else {}, store.opportunity_evidence(opp_id), store.oss(opp_id),
                 store.pipeline(opp_id), zh)
    os.makedirs(os.path.join(out_dir, "briefs"), exist_ok=True)
    path = os.path.join(out_dir, "briefs", f"{opp_id}.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return path


def write(store, profiles, out_dir):
    board, cards = build(store, profiles)
    os.makedirs(os.path.join(out_dir, "opportunities"), exist_ok=True)
    path = os.path.join(out_dir, "leaderboard.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(board)
    for oid, text in cards.items():
        with open(os.path.join(out_dir, "opportunities", f"{oid}.md"), "w", encoding="utf-8") as f:
            f.write(text)
    return path, len(cards)
