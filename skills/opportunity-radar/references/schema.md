# opportunities.json 的写法

`radar.py opps upsert <文件>` 接受单个对象、对象数组，或 `{"opportunities": [...]}`。

## 字段

| 字段 | 必填 | 说明 |
|---|---|---|
| `id` | 是 | 小写短横线 slug，描述「谁的什么问题」，如 `freelancer-invoice-chasing`。同一个问题跨轮次复用同一个 id |
| `title` | 是 | 中文一句话，榜单上显示 |
| `direction` | 是 | `ai_saas` / `chrome_extension` / `oss_commercial` / `tool_site` / `agent_skill` / `digital_product` / `automation_service` / `ecommerce` / `default` |
| `problem` | 是 | 用户遇到的具体问题，不写解决方案 |
| `audience` | 是 | 谁在抱怨，在哪里能找到他们 |
| `evidence` | 是 | `[{"id": "<证据 id>", "quote": "<从该证据原文逐字摘的一句>"}]`。脚本会核对引文是否在原文里（忽略大小写和空白） |
| `dims` | 打分时 | 六个维度，每个是 `{"score": 0-100, "basis": "measured" 或 "judged", "reason": "..."}`，没有数据填 `null` |
| `counter_evidence` | 打分时 | 反证与边界。空着不会进排名 |
| `kill_checks` | 建议 | `[{"name": "...", "verdict": "pass" 或 "fail", "note": "..."}]`。有 `fail` 时结论最高只到「观察」 |
| `existing_solutions` | 建议 | `[{"name", "url", "pricing", "complaint"}]`，定价要来自官网或证据，查不到写「未查到」 |
| `monetization` | 建议 | `{"model": "subscription / one_time / ads / service_fee / hosting / margin", "price_anchor": "证据或竞品里出现的价格"}` |
| `oss_queries` | 建议 | 给 `oss-check` 用的 GitHub 搜索词 |
| `closest_oss` | 建议 | 读过候选仓库之后，你认定最接近这个问题的那一个，写 `owner/repo`；没有合适的就不写。榜单只显示这个字段，不会按星标替你选 |
| `notes` | 否 | 其他说明 |

六个维度的键：`demand`、`monetization`、`competition_gap`、`feasibility`、`reachability`、`timing`。

## 示例

```json
{
  "opportunities": [
    {
      "id": "freelancer-invoice-chasing",
      "title": "自由职业者催款自动化",
      "direction": "ai_saas",
      "problem": "发出发票后要手工记录谁没付、隔几天手写一封催款邮件，客户多了就漏。",
      "audience": "接多个客户的自由职业者和两三人的小工作室；集中在 r/freelance、Hacker News 的 Ask HN。",
      "evidence": [
        {"id": "3f2a9c0e11d4b7a6", "quote": "I'm tired of manually chasing invoices every month"},
        {"id": "9b1d44e0a2c37f18", "quote": "I would pay for something that just sends the reminders"}
      ],
      "existing_solutions": [
        {"name": "FreshBooks", "url": "https://www.freshbooks.com", "pricing": "未查到",
         "complaint": "只为催款功能买整套记账软件太重"}
      ],
      "monetization": {"model": "subscription", "price_anchor": "证据里有人提到愿意付每月 10 美元左右"},
      "dims": {
        "demand": {"score": 68, "basis": "measured", "reason": "9 位不同作者、2 个来源，近 30 天占 44%"},
        "monetization": {"score": 62, "basis": "judged", "reason": "3 条明确付费意愿，但没有人说出具体金额以外的承诺"},
        "competition_gap": {"score": 45, "basis": "judged", "reason": "记账套件都带催款，缺口只在「单独、轻量」这一点"},
        "feasibility": {"score": 80, "basis": "judged", "reason": "邮件定时加发票状态同步，两周可出最小版本；有 MIT 开源项目可参考"},
        "reachability": {"score": 55, "basis": "judged", "reason": "人群集中在几个社区，但社区禁止自我推广"},
        "timing": null
      },
      "counter_evidence": "Stripe 和 PayPal 的发票已经自带自动提醒，用这些收款的人没有这个问题；抱怨者可能只是没开那个功能。",
      "kill_checks": [
        {"name": "平台自带", "verdict": "pass", "note": "仅对用银行转账收款的人成立"},
        {"name": "周末可复制", "verdict": "pass", "note": "容易做，壁垒要靠与记账工具的集成"}
      ],
      "oss_queries": ["invoice reminder automation", "invoice follow-up self-hosted"],
      "closest_oss": "example-owner/invoice-reminders"
    }
  ]
}
```

这个示例里的证据 id、引文、数字和仓库名是演示格式用的，不是真实采集结果。
