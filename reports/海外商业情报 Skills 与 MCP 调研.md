# 拼装开源零件，自建机会排行榜

GitHub 上的免费开源零件已经覆盖了你这套系统的“采集 → 痛点提取 → 单点验证”三段，但没有任何一个开源项目做出你真正要的东西：跨八个创业方向、能持续更新的“商业机会排行榜”，这一层必须自建。能直接装进 Codex 的核心组合是 `mvanhorn/last30days-skill`（多源讨论采集）、`coreyhaines31/marketingskills` 与 `phuryn/pm-skills`（客户研究、竞品、定价、TAM）、`MaxKmet/idea-validation-agents`（验证与打分），再加上 Hacker News、arXiv、DeepWiki、Product Hunt 官方、Stack Exchange 等一行命令就能接入的 MCP，以及用 `gh` / `curl` 直接调用的免费官方 API。四类数据源的免费可得性极不均衡：技术趋势几乎全部免费且稳定；用户真实需求里 HN 与应用商店评论稳定，Reddit 是信号最丰富也最脆弱的一环（多个仓库 README 与新闻搜索摘要称其公共 Data API 将在 2027 年 3 月关闭，但 Reddit 官方公告原文未能打开核实），Trustpilot / G2 没有可靠的免费方案；消费趋势里 TikTok Shop 销量、Etsy / Gumroad 销量、Upwork 全站监控在“免费 + 合规”前提下基本做不到，需要每月约 0–60 美元的付费补充。Codex 接入本身不是障碍：它实现了开放的 Agent Skills 标准，Claude 格式的 `SKILL.md` 可以原样加载，会坏的只是斜杠命令、`$ARGUMENTS`、子代理这些 Claude 专属运行时。必须自建的是五件事：统一证据库与信号短语闸门、跨运行稳定的排行榜、按方向加权的打分 profile、“需求 → GitHub 现成开源项目 → 许可证 → 商业化空间”核查链，以及数字产品 / 跨境电商方向的量化口径。重要前提：本次调研只读了 README、源码与 GitHub API 元数据，**没有安装或运行任何工具**，所有“可用”都是维护者自述，价格与免费额度大多来自二手来源。

## 社区已造好漏斗前半段，官方技能目录却是空白

先交代本报告的可信度标注。仓库的 star、许可证、最后推送日期取自 2026-12-24 的 GitHub Search API；工作流程读自各仓库的 README、`SKILL.md` 或源码。除了两处在调研会话中实际跑通的调用（`gh api search/repositories` 与 GitHub Trending 静态镜像）之外，文中的“可用”“免登录”“零配置”一律是维护者的说法。下文用四个标签区分证据强度：〔源码/API〕表示读到了一手源码或 GitHub API 字段；〔README 自述〕表示维护者声明、未实测；〔二手〕表示厂商页面打不开，数字来自搜索摘要或第三方文章；〔冲突〕表示来源互相矛盾、尚无定论。

官方目录里没有你要的东西。`anthropics/skills` 的 README 里找不到市场调研类技能（[anthropics/skills](https://github.com/anthropics/skills)）；`openai/skills` 已声明废弃并指向 `openai/plugins`（[README](https://raw.githubusercontent.com/openai/skills/HEAD/README.md)），而后者的 65 个插件里没有市场调研或点子验证插件（[marketplace.json](https://raw.githubusercontent.com/openai/plugins/HEAD/.agents/plugins/marketplace.json)）〔源码/API；结论基于 README 与清单文件，未做完整目录遍历〕。价值全部在社区仓库里，维护最好的索引是 `VoltAgent/claude-code-skills`（MIT，38,520★），它有专门的 “Market Research” 分区（[repo](https://github.com/VoltAgent/claude-code-skills)）。

社区已经解决的问题可以归成五类。**多源讨论采集**由 `last30days-skill`（MIT，87,096★）解决：一个 Python 引擎检索 Reddit、X、YouTube、HN、GitHub、arXiv 等近 30 天内容并按互动量排序，README 称 Reddit、HN、Polymarket、GitHub “零配置即用”（[README](https://raw.githubusercontent.com/mvanhorn/last30days-skill/HEAD/README.md)）〔README 自述〕。**免密钥痛点挖掘**由 `AdvancingTitans/pain-miner`（走 Arctic Shift 存档读 Reddit，证据不足时直接返回 `INSUFFICIENT_EVIDENCE` 而不是硬编机会，[README](https://raw.githubusercontent.com/AdvancingTitans/pain-miner/HEAD/README.md)）、Codex 原生的 `haseebeqx/reddit-pain-research-skill`（[README](https://raw.githubusercontent.com/haseebeqx/reddit-pain-research-skill/HEAD/README.md)）和完全不碰 Reddit 的 `needminer`（App Store 评论 + HN + Stack Exchange，[README](https://github.com/happysproutstore-lang/needminer)）解决。**验证与淘汰闸门**由 `ANVEAI/idea-hunt-skill` 的六道 kill-gate（每项 0/1/2 分，出现 0 分或总分低于 8/12 即淘汰，[SKILL.md](https://raw.githubusercontent.com/ANVEAI/idea-hunt-skill/HEAD/SKILL.md)）和 `MaxKmet/idea-validation-agents` 的九步验证流程（[README](https://raw.githubusercontent.com/MaxKmet/idea-validation-agents/HEAD/README.md)）解决。**市场规模、竞品与定价框架**由 `marketingskills` 的 `customer-research` / `competitor-profiling` / `pricing`（[SKILL.md](https://raw.githubusercontent.com/coreyhaines31/marketingskills/HEAD/skills/customer-research/SKILL.md)）和 `pm-skills` 的 `market-sizing` / `competitor-analysis`（[README](https://raw.githubusercontent.com/phuryn/pm-skills/HEAD/README.md)）解决。**信号短语库与打分公式**也有现成的 MIT 实现，见本节末尾。

这些项目收敛到同一个五段漏斗：规划查询 → 采集 → 便宜的确定性闸门 → LLM 抽取成带原话和链接的 JSON → 聚类、打分、出报告。两个互不相关的项目给出了几乎相同的分工原则：“脚本做确定性的事（抓取、算术），代理负责判断”（[saas-growth-agents README](https://raw.githubusercontent.com/Pluviobyte/saas-growth-agents/HEAD/README.md)；[opportunity-finder SKILL.md](https://raw.githubusercontent.com/rawalrahul/opportunity-finder-skill/HEAD/SKILL.md)）。这正是 Codex 驱动的工作流最省钱的形态，因为 Codex 自己就是那个 LLM，不需要第二把 API key。需要警惕的是，这个细分领域几乎全是单人项目，最贴题的几个仓库 star 只有两位数，star 数与适配度基本无关；适合 fork 后固定版本，不适合当作会持续更新的依赖。

按你的四条原则筛选后的三档分类如下。

| 档位 | 项目 | 许可证 / 活跃度 | 解决的问题 | 接入 Codex 的方式或卡点 |
|---|---|---|---|---|
| 直接拿来 | [mvanhorn/last30days-skill](https://github.com/mvanhorn/last30days-skill) | MIT，87,096★，2026-12-23 | 多源近 30 天讨论采集与带引用的综述 | `npx skills add mvanhorn/last30days-skill -g -a codex`；需 Python 3.12+ |
| 直接拿来 | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | MIT，68,122★，2026-12-22 | 客户研究、竞品画像、定价 | `codex plugin marketplace add coreyhaines31/marketingskills` |
| 直接拿来 | [phuryn/pm-skills](https://github.com/phuryn/pm-skills) | MIT，28,928★，2026-11-08 | TAM/SAM/SOM、竞品分析、用户画像 | `codex plugin marketplace add phuryn/pm-skills`；斜杠命令在 Codex 中不执行 |
| 直接拿来 | [MaxKmet/idea-validation-agents](https://github.com/MaxKmet/idea-validation-agents) | MIT，543★，2026-06-16 | 九步验证、0–100 打分、决策备忘录 | 自带 `AGENTS.md` 与 `.codex/skills/`；评分表偏 B2C App |
| 直接拿来（建议 fork 固定） | [haseebeqx/reddit-pain-research-skill](https://github.com/haseebeqx/reddit-pain-research-skill) | MIT，16★，2026-08-10 | Codex 原生的 Reddit 痛点研究，含人工审批闸门 | 复制到 `${CODEX_HOME:-$HOME/.codex}/skills/`，用 `$reddit-pain-research` 调用 |
| 直接拿来 | [mnemox-ai/idea-reality-mcp](https://github.com/mnemox-ai/idea-reality-mcp) | MIT，840★，2026-09-18 | 点子预检：GitHub + HN + npm + PyPI 上是否已有人做 | `uvx idea-reality-mcp` |
| 需要改造 | [AdvancingTitans/pain-miner](https://github.com/AdvancingTitans/pain-miner) | MIT，21★，2026-07-11 | 免登录 Reddit / HN 痛点挖掘 CLI + skill | README 只写了 Grok / Cursor 路径且以中文为主；脚本可直接在 shell 跑 |
| 需要改造 | [ANVEAI/idea-hunt-skill](https://github.com/ANVEAI/idea-hunt-skill) | MIT，10★，2026-10-26 | 七阶段流程 + 六道 kill-gate + “钱包证明” | 单文件 `SKILL.md` 可直接复制；依赖 last30days 与 gstack 的 `office-hours` |
| 需要改造 | [emotixco/claude-skills-founder](https://github.com/emotixco/claude-skills-founder) | MIT，1,089★，2026-12-22 | 七维评分卡、竞品矩阵、定价、MVP 范围 | 正文用了 `$ARGUMENTS`、`${CLAUDE_PLUGIN_ROOT}`，需改写 |
| 需要改造 | [joaquimmj/gapscout](https://github.com/joaquimmj/gapscout) | MIT，0★，2026-11-12 | 抱怨 × Google 需求 × SERP 弱点的机会打分 | MCP（`npx -y -p gapscout gapscout-mcp`）与 CLI 可用；完整流水线绑定 Claude Code 子代理；Reddit 通道要付费 DataForSEO |
| 需要改造 | [Houseofmvps/reddit-intel-agent-mcp](https://github.com/Houseofmvps/reddit-intel-agent-mcp) | MIT，3★，2026-04-14 | 带权重的信号正则库与 0–100 打分代码 | 只做 Reddit；建议只抽取 `patterns.ts` 与 `scoring.ts` |
| 需要改造 | [debba/gaphunter-skill](https://github.com/debba/gaphunter-skill) | MIT，19★，2026-04-29 | 从 G2 / Capterra / Reddit / GitHub Issues 挖竞品缺口 | 指令写死了 Claude 的 `WebSearch` / `WebFetch`；近 8 个月未更新 |
| 需要改造 | [Thysrael/Horizon](https://github.com/Thysrael/Horizon) | MIT，16,393★，2026-12-23 | HN / GitHub / RSS 趋势雷达，按 profile 打分 | 排的是“值得读”而非“值得做”，借用其 profile 机制 |
| 只能参考 | [deanpeters/Product-Manager-Skills](https://github.com/deanpeters/Product-Manager-Skills) | CC BY-NC-SA 4.0，8,455★ | 最完整的 TAM/SAM/SOM 与竞品链条 | 非商用许可，不能嵌入商业产品 |
| 只能参考 | [rawalrahul/opportunity-finder-skill](https://github.com/rawalrahul/opportunity-finder-skill)、[HarshDex/nichebot](https://github.com/HarshDex/nichebot)、[slavingia/skills](https://github.com/slavingia/skills) | 无许可证 | 七因子打分脚本；Chrome 商店 1–2★ 评论挖掘；极简创业框架 | 无许可证即默认保留所有权利，只能读思路后自己重写 |
| 只能参考 | [Mohamedsaleh14/Reddit_Scrapper](https://github.com/Mohamedsaleh14/Reddit_Scrapper) | 自定义非商用许可，222★，已过期 | 两段式过滤 / 洞察提示词 | 许可证明文禁止用于商业产品（[LICENSE](https://raw.githubusercontent.com/Mohamedsaleh14/Reddit_Scrapper/HEAD/LICENSE)） |
| 只能参考（付费数据） | [ScrapeCreators/social-media-research-skills](https://github.com/ScrapeCreators/social-media-research-skills) | MIT，10,047★ | `product-demand-research`、`comment-mining` 等 13 个技能 | 技能文本免费，但必须有 `SCRAPECREATORS_API_KEY` |
| 只能参考 | n8n 模板（如 6248 号）、[sansan0/TrendRadar](https://github.com/sansan0/TrendRadar) | Sustainable Use License；GPL-3.0 | Reddit → LLM → 表格的现成流程；中文平台热榜 | n8n 限制商业分发（[LICENSE.md](https://raw.githubusercontent.com/n8n-io/n8n/HEAD/LICENSE.md)）；TrendRadar 以中国平台为主 |

你列出的八个需求信号短语不需要自己从零写规则。`Houseofmvps/reddit-intel-agent-mcp` 的 `patterns.ts`（MIT）把信号分成 `pain`、`workaround`、`buyer_intent`、`switching`、`pricing_objection` 等类别，每条规则带标签和权重（[patterns.ts](https://raw.githubusercontent.com/Houseofmvps/reddit-intel-agent-mcp/HEAD/src/intelligence/patterns.ts)）；`theomarsoliman/business-ideas-dataset`（MIT）公开了按购买意图、抱怨、工作流、迁移、价格分组的查询句式，并建议用 `site:reddit.com/r/<sub> "<pattern>"` 走 Google 检索（[reddit-pain-finder.md](https://raw.githubusercontent.com/theomarsoliman/business-ideas-dataset/HEAD/skills/reddit-pain-finder.md)）；`Whinelist`（MIT）给出了可直接复用的 Reddit 组合查询模板和 G2 低星评论过滤 URL（[SKILL.md](https://raw.githubusercontent.com/kaamz07/Whinelist/HEAD/skills/whinelist/SKILL.md)）。对应关系如下，其中第 5、6 条在笔记摘录到的规则里没有逐字匹配，建议自行补上 `automate` 与 `manually` 两条字面规则。需要记住的是，没有任何仓库公布过这些规则的标注评测集或准确率，它们都未经验证。

| 你的信号短语 | 商业含义 | 现成规则标签（权重） | 规则覆盖的关键词片段 |
|---|---|---|---|
| I wish there was a tool that... | 希望有人开发 | `desire`（3）、`unmet_need`（4） | i wish / if only / would be great if / there's no good / no easy way |
| Is there an alternative to... | 寻找替代品 | `seeking_alt`（4）、`switching`（3） | alternative to / replacement for / instead of / switched from |
| Why is this so expensive? | 低价替代机会 | `price_complaint`（4） | too expensive / overpriced / not worth / rip-off |
| I would pay for... | 明确付费意愿 | `budget_signal`（5） | willing to pay / happy to pay / budget is / budget around |
| How do I automate... | 自动化需求 | `time_waste`（3）、`spreadsheet_workaround` | time-consuming / tedious；spreadsheet … track / manage |
| I'm tired of manually... | 重复劳动痛点 | `time_waste`（3）、`diy_solution`（3） | waste of time / wasting time；i built / cobbled together |
| Looking for a simple tool... | 轻量化产品机会 | `seeking`（3）、`tool_search`（3） | looking for / need a / anyone know of / what … do you use |
| Does anyone know a free alternative... | 价格或功能不匹配 | `seeking_free`（3） | free alternative / free tier / open-source alternative |

## Codex 接入几乎零摩擦，会坏的是 Claude 专属运行时

Codex 实现的是开放的 Agent Skills 标准：任何带 `SKILL.md`（frontmatter 含 `name` 与 `description`）的文件夹，放进仓库内的 `.agents/skills/`、用户级的 `~/.agents/skills/`，或源码中标注为“已废弃但为向后兼容仍加载”的 `~/.codex/skills/`，都会被发现（[host_roots.rs](https://raw.githubusercontent.com/openai/codex/HEAD/codex-rs/ext/skills/src/host_roots.rs)）〔源码/API〕。技能用 `$skill-name` 显式调用，或由描述隐式触发；在 `agents/openai.yaml` 里设置 `allow_implicit_invocation: false` 可以让重型技能只在点名时才进入上下文（[skill-creator SKILL.md](https://raw.githubusercontent.com/openai/codex/HEAD/codex-rs/skills/src/assets/samples/skill-creator/SKILL.md)）。安装有三条路：`npx skills add <owner/repo> -g -a codex`（[vercel-labs/skills](https://raw.githubusercontent.com/vercel-labs/skills/HEAD/README.md)）、`codex plugin marketplace add <owner/repo>` 加 `codex plugin add <plugin>@<marketplace>`、或者直接复制文件夹。Codex 源码里的清单路径包含 `.claude-plugin/marketplace.json`，所以 Claude 的插件市场文件可以被直接读取（[marketplace.rs](https://raw.githubusercontent.com/openai/codex/HEAD/codex-rs/core-plugins/src/marketplace.rs)）。需要说明的是，OpenAI 官方文档页在调研环境中打不开，以上行为来自 `openai/codex` 源码和搜索摘要，桌面版 Codex 与 CLI 的差异没有单独核实。

真正会坏的是 Claude 专属的运行时特性。斜杠命令“能安装但不会作为 Codex 斜杠命令运行”（[pm-skills README](https://raw.githubusercontent.com/phuryn/pm-skills/HEAD/README.md)）；`$ARGUMENTS` 只在 Claude Code 中展开，在 Codex 里会原样显示（[Product-Manager-Skills README](https://raw.githubusercontent.com/deanpeters/Product-Manager-Skills/HEAD/README.md)）；`context: fork` 与 hooks 在 Codex 中不受支持（[skills docs/agents.md](https://raw.githubusercontent.com/vercel-labs/skills/HEAD/docs/agents.md)）；`.claude/agents/` 子代理、`${CLAUDE_PLUGIN_ROOT}` 以及 `WebSearch` / `WebFetch` / `AskUserQuestion` 这些工具名都要改写。由此得到一条实用判断：纯指令型技能（marketingskills、pm-skills、idea-hunt）零改动或微改即可移植；价值在子代理扇出的技能（gapscout 完整流水线、founder-skill 的 100 人模拟买家面板）需要重写编排部分。

MCP 的接入同样直接。服务器声明在 `~/.codex/config.toml` 或受信任项目的 `.codex/config.toml` 的 `[mcp_servers.<name>]` 下，本地进程用 `codex mcp add <name> -- <command>`，远程服务用 `codex mcp add <name> --url <URL>`，可加 `--bearer-token-env-var` 或用 `codex mcp login` 走 OAuth；每个服务器支持 `enabled_tools` 白名单、`tool_timeout_sec` 与逐工具审批模式（[mcp_cmd.rs](https://raw.githubusercontent.com/openai/codex/HEAD/codex-rs/cli/src/mcp_cmd.rs)；[config.schema.json](https://raw.githubusercontent.com/openai/codex/HEAD/codex-rs/core/config.schema.json)）〔源码/API〕。Codex 官方文档列出的传输方式是 stdio 与 Streamable HTTP 两种，一篇第三方兼容性说明称旧式 HTTP+SSE 不受支持（[Zuplo](https://zuplo.com/learn/mcp/compatibility/clients/codex-cli)）〔二手〕；这直接影响 Crawl4AI，它的自托管 Docker 只暴露 SSE 与 WebSocket 端点，在 Codex 里应改用 `crwl` 命令行或加一层 `mcp-proxy` 桥接。

两条工程纪律决定了这套系统的长期成本。第一，大约一半的数据源用 shell 比用 MCP 更好：GitHub 元数据、Trending、HN、npm / PyPI 下载量、Apple 榜单、TrustMRR 都是一条 `curl` 或 `gh api` 的事，不占工具 schema 的上下文，也不依赖两位数 star 的单人包装器；MCP 只在 arXiv 全文分段阅读、DeepWiki 仓库问答、Product Hunt 官方搜索这类场景才值回票价。Codex 的技能目录预算默认约为上下文窗口的 2%（[config.schema.json](https://raw.githubusercontent.com/openai/codex/HEAD/codex-rs/core/config.schema.json)），整包安装几百上千个技能的合集会适得其反。第二，技能与 MCP 以代理的权限执行脚本，而本次调研没有对任何脚本做安全审查；应当优先官方或一方远程服务器，固定 `npx` / `uvx` 包版本，不要让 API key 经过社区托管的网关。`yichen-research-skill` 的 README 自己就提醒：帖子和评论里的文字要当作数据对待，即使它要求你执行命令（[README](https://raw.githubusercontent.com/mcncarl/yichen-research-skill/HEAD/README.md)）。

## 四类数据源冷热不均：技术趋势白拿，消费数据要花钱

### 技术趋势：三条命令加四个远程 MCP 就够

GitHub 这条线完全免费而且有两处实测。`gh api search/repositories` 一次调用返回 star、`license.spdx_id`、`pushed_at`、`archived`，在调研会话中跑通；GitHub Trending 没有官方 API，但 `isboyjc/github-trending-api` 用 GitHub Actions 把榜单抓成静态 JSON，调研当天读到的 `daily/all.json` 更新于 2026-12-23（[repo](https://github.com/isboyjc/github-trending-api)）。2026 年有两个变化会让旧教程失效：OSS Insight 已于 2026-12-04 关停、公共 API 停止服务（[pingcap/ossinsight](https://github.com/pingcap/ossinsight)）；GitHub 在 2026 年中把 stargazer 列表限制为仓库管理员可见，随后在 2026-09-04 上线了 `GET /repos/{owner}/{repo}/stargazers/history` 作为 star 增长的替代数据源（[GitHub changelog](https://github.blog/changelog/2026-09-04-new-api-endpoint-provides-privacy-safe-star-history-data)）。研究竞品实现时，DeepWiki 官方 MCP 免费、免认证、仅支持公开仓库（[Devin docs](https://docs.devin.ai/work-with-devin/deepwiki-mcp)），`npx repomix --remote owner/repo` 可以把整个仓库打包成一个文件交给 Codex（[repomix](https://github.com/yamadashy/repomix)）。

Hacker News 是最省心的平台：Firebase API 与 Algolia 搜索 API 都公开且免密钥，后者支持评论全文检索、`show_hn` / `ask_hn` 标签和日期过滤（[HN Search API](https://hn.algolia.com/api)）。需要 MCP 时选 `cyanheads/hn-mcp-server`（Apache-2.0，支持精确短语引号和 `dateRange`，[repo](https://github.com/cyanheads/hn-mcp-server)）或 CLI 与 MCP 合一的 `iannuttall/hn-get`（[repo](https://github.com/iannuttall/hn-get)）；两者 star 都只有个位数，属于单人维护。流传甚广的“Algolia 每小时 10,000 次”限额只出现在社区包的 README 里，没有找到一手声明〔二手〕。论文方向用 `blazickjp/arxiv-mcp-server`（Apache-2.0，3,356★，作者给出了 `codex mcp add arxiv -- uvx arxiv-mcp-server`，[repo](https://github.com/blazickjp/arxiv-mcp-server)），配合被 Hugging Face 复活的 Papers with Code 免认证 MCP（[huggingface/pwc-cli](https://github.com/huggingface/pwc-cli)，注意该仓库未检测到许可证）。

### 用户真实需求：Reddit 最肥也最险，评论站只能付费

Reddit 的现状是整套系统最大的不确定性，必须按可信度分层陈述。**多个来源一致但未经一手核实的说法**是：Reddit 于 2026-09-30 宣布终止 RSS 与公共 Data API，2026-10-31 起不再受理新的公共 API 申请，2026-11-13 RSS 下线，2027-01-12 起移除未登记应用的访问，2027 年 3 月关闭全部剩余公共 API 访问。这条时间线出现在 `jordanburke/reddit-mcp-server`（[README](https://github.com/jordanburke/reddit-mcp-server)）、`karanb192/reddit-mcp-buddy`（[README](https://github.com/karanb192/reddit-mcp-buddy)）和 `gapscout` 的 README 中，也出现在 TechCrunch 等媒体的搜索摘要里（[TechCrunch](https://techcrunch.com/2026/09/30/reddit-is-killing-rss-feeds-ending-public-api-access-because-of-ai-bots/)）；但 Reddit 官方公告、Data API 条款原文和这些新闻正文在调研环境中都打不开，所以它应当被当作“高度可能、落地前必须自行核实”的前提，而不是既定事实。**关于匿名访问是否还能用，来源直接冲突**：`eliasbiondo/reddit-mcp-server` 称 Reddit 已对许多网络的未认证请求返回 403（[README](https://github.com/eliasbiondo/reddit-mcp-server)），`santiago-paz/reddit-idea-miner` 称匿名 `.json` 自 2025 年底起返回 403（[README](https://raw.githubusercontent.com/santiago-paz/reddit-idea-miner/HEAD/README.md)）；而 last30days 的 README 仍称其免密钥 Reddit 通道在普通家庭 IP 上以每秒 1 次的节奏可用，`rawalrahul`、`lefttree` 等项目也仍在用公开 `.json`。没有任何一方被实测〔冲突〕。可以确定的旁证是，曾经的标杆产品 GummySearch 因为拿不到 Reddit Data API 的商业许可而停止新业务（[GummySearch](https://gummysearch.com/closing-time/)）。

在这个前提下，新用户唯一免费、免密钥且有 MCP 的路径是 `jordanburke/reddit-mcp-server` 的 keyless 模式，它从 Arctic Shift 存档读取。代价写在它自己的 README 里：帖子搜索必须指定 `subreddit`，排序与时间过滤被忽略，近期帖子的分数和评论数滞后（“经常是 0 或 1”），而且 Arctic Shift “由一名志愿者运营”、不保证可用性〔README 自述〕。Arctic Shift 的 API 文档确认它没有全站全文检索，关键词参数只能配合 `subreddit` 或 `author` 使用（[API README](https://github.com/ArthurHeitmann/arctic_shift/blob/master/api/README.md)）。因此，要全站搜 “I wish there was a tool that” 这样的短语，最稳的做法是先用代理自带的网页搜索加 `site:reddit.com` 找到帖子，再通过 Arctic Shift 的 `/api/comments/tree` 把整棵评论树拉下来；PullPush 是唯一提供全站全文搜索的免费 API（[pullpush-mcp](https://github.com/jacklenzotti/pullpush-mcp)），但它的稳定性说法来自付费竞争对手撰写的页面，应打折看待〔二手〕。由于 Arctic Shift 自身也是通过 Reddit API 采集的，免费存档在 2027 年 3 月之后很可能不再有新数据，所以采到的东西必须立刻落到本地。

评论类站点分成两个世界。应用商店评论是真正免费开放的：Apple 的免密钥评论 RSS 每页 50 条、最多 10 页，约等于每个应用每个国家最近 500 条评论（[Apify 文档](https://apify.com/bovi/appstore-reviews.md)）〔二手；Apple 未正式文档化〕，`appreply-co/mcp-appstore`（MIT，80★）把两大商店包装成 17 个工具，但需要 clone 后用 node 启动，其中 `get_keyword_scores` 明确是合成数据，不能用于决策（[repo](https://github.com/appreply-co/mcp-appstore)）。Trustpilot、G2、Capterra 则相反：`irfanalidv/trustpilot_scraper` 的 README 自己承认普通 HTTP 客户端“通常得到 403”（[README](https://github.com/irfanalidv/trustpilot_scraper)），没有找到能返回 G2 评论正文的在维护开源抓取器，官方 API 据二手来源只对付费企业客户开放。现实的做法是把这三个站当作付费补充（Apify 上的评论抓取 actor 标价约每千条 3.99–10 美元，[示例](https://apify.com/zen-studio/software-review-scraper/api/cli)）〔二手〕，日常用网页搜索摘要拿线索，并用应用商店低星评论、Stack Exchange（[cyanheads/stackexchange-mcp-server](https://github.com/cyanheads/stackexchange-mcp-server)）和官方 Discourse MCP（[discourse/discourse-mcp](https://github.com/discourse/discourse-mcp)）作为免费的替代证据源。

### 商业产品：Product Hunt 有官方 MCP，Chrome 商店是空白

Product Hunt 现在有三条免费通道：2026 年 11 月上线的官方远程 MCP（`https://mcp.producthunt.com/mcp`，OAuth，据第三方 README 描述支持产品搜索、评论摘要、任意日 / 周 / 月榜单，[adi-family/mp-producthunt](https://github.com/adi-family/mp-producthunt)）、用免费开发者 token 调用的 GraphQL API v2，以及免密钥的 Atom feed。关键限制是 API v2 不支持按关键词搜索帖子，`idea-reality-mcp` 正是因此在 2026-07-17 移除了 Product Hunt 数据源（[README](https://github.com/mnemox-ai/idea-reality-mcp)）；所以“某需求已有哪些产品”要走官方 MCP 的搜索，每日新品入库走 GraphQL 批量拉取。官方 MCP 的工具名、限额、匿名与登录的数据边界都只见于第三方描述，Codex 的 OAuth 流程能否跑通没有测试，API 的商业使用条款也没有核实〔二手 / 未实测〕。

Indie Hackers 没有官方 API，也没有可信的开源抓取器。更好的免费收入信号是 TrustMRR 的官方 API（免费 key、每分钟 20 次、收入经支付渠道同步验证，[API 文档](https://trustmrr.com/docs/api)）〔二手：经搜索摘要〕。一份公开的全量普查提醒了两个口径陷阱：10,150 个上榜产品里 26.1% 从未有过收入，并且 `mrr` 字段只统计订阅，一次性销售的产品 MRR 显示为 0（[mifanr/trustmrr-research](https://github.com/mifanr/trustmrr-research)）。Chrome Web Store 是这条线上的真空：没有官方的公开读取 API，用户数是商店取整后的数字，GitHub 上不存在任何有分量的 Chrome 商店研究型 MCP；唯一在维护的自托管抓取器 `omkarcloud/chrome-web-store-scraper` 只有 2★ 且未经验证（[repo](https://github.com/omkarcloud/chrome-web-store-scraper)）。小规模观察名单直接抓详情页即可，品类级扫描要么自建、要么花几美元用 Apify。

### 消费趋势：住宅 IP 能跑 Trends，TikTok Shop 和 Etsy 销量免费拿不到

Google Trends 官方 API 仍是需申请的 alpha（[Google](https://developers.google.com/search/apis/trends)），`pytrends` 已归档。四个在维护的非官方项目不约而同地承认 Explore / interest 端点会被 429 限流，只有 “Trending now” 的 RSS 路径稳定；`mcp-trendpulse` 的 README 原话是“非官方数据源只能尽力而为，经常被限流或暂时不可用”（[README](https://github.com/AKzar1el/mcp-trendpulse)）。结论是关键词兴趣曲线只适合在自己的机器或住宅 IP 上低频、带缓存地跑。关键词需求验证可以用 `free-seo-mcp`（自动补全 + Trends 比值 + Bing 展示量，[repo](https://github.com/JohnWayneeee/free-seo-mcp)）起步；真实的 Google 搜索量与 CPC 只有 Keyword Planner 提供，而 Google Ads API 的 Explorer 级 token 被禁止用于关键词规划，需要 Basic 访问权限（[access levels](https://developers.google.com/google-ads/api/docs/access-levels)）。CPC 对“广告变现的工具站”方向是直接的盈利信号，值得去申请。

TikTok 没有可用于商业趋势研究的官方 API：Research API 要求申请者独立于商业利益、以非营利方式研究（[TikTok](https://developers.tiktok.com/products/research-api)）。免费开源抓取对已知视频、创作者和评论有效，但趋势发现、关键词搜索和 TikTok Shop 都藏在签名、登录和 “Security Check” 之后。TikTok Shop 的可行性上，两个仓库直接冲突：`omkarcloud/tiktok-shop-scraper` 声称“无限免费”，而 `2scraper/tiktok-shop-scraper` 的 README 记录了 2026-09-22 的实测，数据中心 IP 和美国住宅 IP 全部被拦，只有付费抓取浏览器能通过（[README](https://github.com/2scraper/tiktok-shop-scraper)）〔冲突〕。Amazon 的官方 Creators API 要求账号在过去 30 天内有 10 笔合格销售（[文档](https://affiliate-program.amazon.com/creatorsapi/docs/)），对新手等于不可用；免费可行的是自动补全端点、本地运行的 `omkarcloud/amazon-scraper`（Best Sellers、Movers & Shakers、`bought_past_month`，[repo](https://github.com/omkarcloud/amazon-scraper)）和 McAuley 实验室的 5.7 亿条评论数据集（数据截至 2023 年 9 月，适合挖长期痛点而非本季度热点，[数据卡](https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023/blob/main/README.md?code=true)）。Etsy 被 DataDome 保护，`2scraper/etsy-scraper` 的 README 记录数据中心 IP 被直接拒绝、美国住宅 IP 上的 Playwright 也返回 403（[README](https://github.com/2scraper/etsy-scraper)）〔README 自述〕；Upwork 在 2024 年 8 月关闭了 RSS（[Upwork](https://support.upwork.com/hc/en-us/articles/52052528243731-RSS-deprecation)），2026 年 8 月上线的官方免费 MCP 面向的是你自己账号上的招聘 / 求职操作，而不是全站监控（[Upwork MCP](https://www.upwork.com/ai/mcp)）。

### 逐数据源的推荐组合

下表按你的架构图列出每个数据源的首选免费方案、备选、付费补充和接入方式，并补上了三个值得加入的替代证据源。价格全部来自厂商或第三方页面的搜索摘要，购买前需复核。接入命令大多抄自各仓库 README；Product Hunt 与 Upwork 两行的 `codex mcp add ... --url` 是调研者按 Codex 的命令语法和官方端点地址拼出来的，没有在 README 中出现，也没有实测。

| 数据源 | 首选免费方案 | 备选 | 付费补充 | 接入 Codex | 可信度与风险 |
|---|---|---|---|---|---|
| GitHub | `gh api search/repositories` + [Trending JSON 镜像](https://github.com/isboyjc/github-trending-api) + `stargazers/history` 端点 | [github/github-mcp-server](https://github.com/github/github-mcp-server)（远程，只读） | 不需要 | shell；MCP 用 `codex mcp add github --url https://api.githubcopilot.com/mcp/ --bearer-token-env-var GITHUB_PAT_TOKEN` | 前两项调研中实测；star-history 端点来自 changelog |
| Hacker News | Algolia + Firebase API（`curl`）或 `npx hn-get` | [cyanheads/hn-mcp-server](https://github.com/cyanheads/hn-mcp-server) | 不需要 | `codex mcp add hn -- npx -y @cyanheads/hn-mcp-server` | API 稳定；限额无一手数字；MCP 为单人维护 |
| arXiv / 论文 | [blazickjp/arxiv-mcp-server](https://github.com/blazickjp/arxiv-mcp-server) | [openags/paper-search-mcp](https://github.com/openags/paper-search-mcp)；Papers with Code、Hugging Face 远程 MCP | 不需要 | `codex mcp add arxiv -- uvx arxiv-mcp-server`；`codex mcp add paperswithcode --url https://paperswithcode.co/mcp` | README 自述；pwc-cli 无许可证 |
| Reddit | [jordanburke/reddit-mcp-server](https://github.com/jordanburke/reddit-mcp-server) keyless 模式（Arctic Shift） | 网页搜索 `site:reddit.com` + Arctic Shift 评论树；[pullpush-mcp](https://github.com/jacklenzotti/pullpush-mcp)；last30days | ScrapeCreators；Apify Reddit actor（标价约 $0.14 / 千条） | `codex mcp add reddit -- npx reddit-mcp-server` | 关停时间线未经一手核实；匿名访问可用性来源冲突；存档可能在 2027-03 后断更 |
| Trustpilot | 无可靠免费方案；网页搜索摘要 | 托管的 [reviewcensus-mcp](https://github.com/eduair94/reviewcensus-mcp)（称无 key 每日 100 次提问） | Apify 评论 actor（约 $3.99 / 千条起） | 远程 MCP 或 Apify MCP | 抓取器自述 403；价格为二手 |
| G2 / Capterra | 无开源方案；网页搜索摘要 | [Whinelist](https://github.com/kaamz07/Whinelist) 经 Context.dev（称每月 1,000 免费额度） | [g2-capterra-reviews-mcp](https://github.com/zen-studio-labs/g2-capterra-reviews-mcp)（Apify，按条计费） | skill / CLI | 评论站常返回 403；作者披露与 Context.dev 有合作关系 |
| 应用商店评论（替代证据源） | [appreply-co/mcp-appstore](https://github.com/appreply-co/mcp-appstore)；Apple 评论 RSS | [needminer](https://github.com/happysproutstore-lang/needminer) CLI；google-play-scraper 库 | Apify 评论 actor | clone 后 `codex mcp add mcp-appstore -- node /abs/path/mcp-appstore/server.js` | iOS 依赖的 app-store-scraper 已 17 个月未更新，未验证是否仍可用 |
| Stack Exchange / Discourse（替代证据源） | [stackexchange-mcp-server](https://github.com/cyanheads/stackexchange-mcp-server)；[discourse-mcp](https://github.com/discourse/discourse-mcp) | 原生 API 2.3（匿名约每日 300 次） | 不需要 | `npx -y @cyanheads/stackexchange-mcp-server`；`npx -y @discourse/mcp@latest` | 限额数字为二手 |
| Product Hunt | 官方 MCP（搜索、榜单）+ GraphQL API v2（每日批量） | Atom feed（只有排名）；自托管 [pmcostadev/producthunt](https://github.com/pmcostadev/producthunt) | Apify PH actor | `codex mcp add producthunt --url https://mcp.producthunt.com/mcp` 后 `codex mcp login producthunt` | 官方 MCP 细节来自第三方；OAuth 未实测；商用条款未核实 |
| Indie Hackers / 独立开发者收入 | TrustMRR API（`curl`） | [trustmrr-research](https://github.com/mifanr/trustmrr-research) 离线普查；trend-pulse 的 IH 首页帖子插件 | Apify IH actor | shell | IH 无 API；TrustMRR 限额经搜索摘要 |
| App Store 榜单 | Apple RSS 榜单 JSON + iTunes Search API | mcp-appstore | AppGoblin、Appeeky（价格未查） | shell | 下载量与收入估算没有免费来源 |
| Chrome Web Store | 观察名单直接抓详情页 | 自托管 [omkarcloud/chrome-web-store-scraper](https://github.com/omkarcloud/chrome-web-store-scraper) | Apify CWS actor（约 $0.50–1.80 / 千条） | 抓取工具 + shell | 没有任何研究型 MCP；用户数为取整值 |
| TikTok 趋势 | Creative Center（[tiktok-discovery-api](https://github.com/techgokdeniz/tiktok-creative-center-api)）+ 自托管 [Evil0ctal v5](https://github.com/Evil0ctal/Douyin_TikTok_Download_API) 读评论 | [TikTok-Api](https://github.com/davidteather/TikTok-Api) + 代理 | ScrapeCreators（$47 / 25,000 额度）；Apify 每月 $5 免费额度 | 本地 MCP `http://127.0.0.1:8000/mcp/` | 只适合抽查；tiktok-discovery-api 无许可证、7★、未验证 |
| TikTok Shop | 免费不可行 | omkarcloud/tiktok-shop-scraper（美国 IP，声明未验证） | EchoTik（$9.90 / 月起，厂商说法）；Kalodata（约 $46–59 / 月） | 手工 / 付费 API | 两个仓库对可行性说法冲突 |
| Amazon | [omkarcloud/amazon-scraper](https://github.com/omkarcloud/amazon-scraper) 本地 REST + 自动补全端点 + McAuley 评论数据集 | Bright Data MCP（称每月 5,000 次免费请求） | Keepa API（€49 / 月） | `curl http://localhost:8000/...` | 官方 API 有 10 单门槛；云 IP 被拦概率未知；数据集许可未确认 |
| Google Trends | [gtrends-mcp-full](https://github.com/mamrrez/gtrends-mcp-full) 或 [mcp-trendpulse](https://github.com/AKzar1el/mcp-trendpulse) + RSS 路径 | [trendspyg](https://github.com/flack0x/trendspyg)；申请官方 alpha | SerpApi（每月 250 次免费，之后 $25 / 千次）；DataForSEO | `codex mcp add mcp-trendpulse -- uvx mcp-trendpulse` | 云 IP 会 429；仅 RSS 路径稳定 |
| 关键词需求 | [free-seo-mcp](https://github.com/JohnWayneeee/free-seo-mcp) | [keyword-planner-mcp](https://github.com/GroMarketing/keyword-planner-mcp)（需 Ads API Basic 权限） | DataForSEO（最低充值 $50） | clone + `uv run` | 11★，未验证 |
| X | 无免费官方层；[x-post-reader](https://github.com/escape9th/x-post-reader) 读已知帖子 | [twitter-cli](https://github.com/jackwener/twitter-cli)（cookie，小号） | 官方 API 按量计费，$0.005 / 帖（[docs.x.com](https://docs.x.com/x-api/getting-started/pricing)） | CLI / skill | cookie 方案有封号与条款风险；[Nitter](https://github.com/zedeus/nitter) 的 README 称 X 在 2026-08-24 向其发出停止侵权函 |
| Etsy | 官方 Open API v3 经 [aserper/etsy-mcp](https://github.com/aserper/etsy-mcp)（前提是拿得到 key） | eRank 免费版（每日 5 次查询） | eRank 约 $5.99 / 月；EverBee 约 $19.99–29.99 / 月 | Docker stdio | 新应用是否能调公开端点未确认；抓取不可行；销量只有付费估算 |
| Gumroad | 无在维护方案；手写抓取 Discover 页内嵌 JSON | — | Apify Gumroad actor（用每月 $5 免费额度） | shell | 官方 API 只管自己的产品；数据天然不完整 |
| Upwork | 官方 MCP（自己账号，临时查询） | [freelancer-sdk-python](https://github.com/freelancer/freelancer-sdk-python)；[Fiverr MCP](https://github.com/KyuRish/mcp-server-for-fiverr-unofficial)（`uvx fiverr-mcp-server`） | Apify Upwork actor | `codex mcp add upwork --url https://mcp.upwork.com/mcp` | 条款内容仅见于厂商博客；全站监控在条款内不可行 |

把这张表投影到八个创业方向上，免费可行性的差异更直观。

| 创业方向 | 现成组合 | 免费可行性 | 最值得买的付费项 |
|---|---|---|---|
| AI SaaS（月订阅） | Reddit 存档 + HN 短语检索 + Product Hunt 官方 MCP + TrustMRR 收入基准 + marketingskills | 高；G2 / Capterra 深度评论除外 | Apify 评论 actor |
| Chrome 浏览器插件 | 详情页抓取 + Reddit / HN 短语检索；nichebot 的“5k+ 用户扩展的 1–2★ 评论”思路仅可参考 | 中；品类级数据要自建 | Apify CWS actor |
| 开源项目商业化 | `gh` + SPDX + star-history + npm / PyPI 下载量 + DeepWiki + HN | 高，全链路免费 | 不需要 |
| 海外工具网站（广告 / 订阅） | Trends MCP + free-seo-mcp + Keyword Planner（CPC）+ [google-ads-transparency-mcp](https://github.com/block-town/google-ads-transparency-mcp) + saas-growth-agents 的新词雷达 | 高，但需住宅 IP | DataForSEO $50 |
| AI Agent / Skill | GitHub 链路 + VoltAgent 索引 + last30days；X 只做抽查 | 中；X 是短板 | X API 小额预算 |
| 数字产品（单次销售） | Etsy API（若有 key）+ 自动补全 + Trends | 低；销量口径只有付费估算 | eRank / EverBee |
| 自动化服务（项目收费） | Upwork 官方 MCP 临时探查 + Freelancer.com API + Fiverr MCP + Reddit | 中；Upwork 只能小样本 | Apify Upwork actor |
| 跨境电商（商品利润） | Amazon 本地抓取 + 自动补全 + McAuley 评论 + Creative Center | 中低；销量与历史曲线要付费 | Keepa + 一个 TikTok Shop 工具 |

## 排行榜、开源核查链与方向化打分没有现成方案

把所有调研到的流水线逐一对照你的架构图，有八个环节没有任何开源项目解决。第一是**持久化排行榜**：现有工具都是一次性扫描或简单的追加日志，没有跨运行稳定的机会 ID、随时间合并的聚类、分数历史和趋势方向；用 LLM 生成 `cluster_key` 做聚类是最便宜的办法，但 slug 会在多次运行之间漂移，没有任何仓库解决跨运行的聚类稳定性。第二是**与你的数据源地图匹配的多市场覆盖**：开源覆盖本质上只有 Reddit + HN + App Store，没有任何项目把 Etsy、Gumroad、Amazon、TikTok Shop 当作点子发现的需求来源。第三是你明确描述的**“需求 → GitHub 现成开源项目 → 许可证 → 技术实现 → 商业化空间”这一步**，没有项目做；`gapscout` 只把 GitHub Issues 当作抱怨来源。第四是**基于实测数据的盈利证据**：开源项目里的盈利模式分数全是 LLM 估计。第五是**八个方向各自的打分 profile**：`MaxKmet` 的评分表只针对 B2C App（留存、k 因子、ASO），B2B SaaS、开源商业化、数字产品、自动化服务都没有对应物。第六是**校准**：没有任何项目公布回测或标注基准，没有证据表明这些评分表有预测力。第七是**持久且合规的 Reddit 访问**。第八是**从排行榜条目到开发的移交**。

其中第三项虽然没有成品，但每个零件都是免费的，可以由 Codex 的一个自建 skill 串起来：先用 `idea-reality-mcp` 的 `idea_check` 做预检，再用 `gh api search/repositories` 取候选仓库的 star、`license.spdx_id` 与 `pushed_at`；SPDX 字段返回 `NOASSERTION` 或为空时，用 `licensee`（[repo](https://github.com/licensee/licensee)）或 `scancode-toolkit` 做文件级核查；用 `stargazers/history` 看势头，用 npm 下载量 API 和 `pypistats` 看真实使用量（下载量是比 star 更强的需求信号）；用 DeepWiki 的 `ask_question` 或 `repomix --remote` 读实现；最后用 TrustMRR 同类产品收入和 Product Hunt 上的付费替代品判断商业化空间。许可证判断要沿用本次调研反复遇到的三条规则：无许可证等于保留所有权利，只能读思路；AGPL 组件（SearXNG、Firecrawl 引擎、RSSHub）作为未修改的独立服务通过网络调用通常不影响你自己的代码，但这是一般性法律评论而非法律意见（[Kyle Mitchell](https://writing.kemitchell.com/2021/01/24/Reading-AGPL)）；CC BY-NC 与 n8n 的 Sustainable Use License 这类条款不适合进入将来要卖的产品。

排行榜的打分公式不必从零设计，但要清楚现有评分表的共识与分歧。十余个项目在维度上高度一致：提及频次、痛感强度、付费意愿、对现有方案的不满、竞争缺口、时效性、跨来源印证。分歧在聚合方式与“容易做”的正负号上：`gapscout` 用四个 1–5 分因子的几何平均（[README](https://raw.githubusercontent.com/joaquimmj/gapscout/HEAD/README.md)），`MaxKmet` 对任何低于 25 分的维度施加乘法惩罚（[idea-scoring SKILL.md](https://raw.githubusercontent.com/MaxKmet/idea-validation-agents/HEAD/skills/idea-scoring/SKILL.md)），`AdvancingTitans/pain-miner` 干脆拒绝给出综合分；`business-ideas-dataset` 和 `nichebot` 奖励“两周内能上线”，`Reddit_Scrapper` 却把容易做的点子判为“零防御性”并扣分。对你的方向而言，Chrome 插件、工具站和数字产品的商业模式本身就建立在快速构建上，所以可构建性与防御性应当拆成两个维度，由各方向的 profile 决定权重。

调研笔记给出了一个可作为起点的评分方案，这里如实标注：它是调研者综合上述项目提出的，权重与阈值没有经过任何验证。方案分四步。先过证据闸门：每条结论必须有原话和 URL，且至少 5 个不同作者（或 `needminer` 的“至少 2 个独立来源、2 个产品、6 条文本”），否则标记 `INSUFFICIENT_EVIDENCE` 进入观察名单。然后对六个维度各打 0–100 分并注明“实测”还是“判断”：需求强度 25%、付费意愿与盈利模式 20%、竞争缺口 15%、可行性与首笔收入时间 15%（在这里加入“已有开源项目且许可证允许商用”的子检查）、可触达性 15%、时机 10%。聚合时采用加权和乘以低分惩罚再乘以数据完整度折扣，需求与盈利两个维度必须有数据；75 分以上推进，55–74 分做一次不超过 100 美元、两周的最高风险假设测试，35–54 分观察，35 分以下丢弃。最后在上榜前过一遍怀疑者清单并为每个机会填写反证字段。之所以用乘法而不是纯加权和，是因为需求或盈利为零的点子不应被其他维度的高分救回来。

基础设施层则完全不需要自建，也不需要独立的深度研究框架。搜索用 Codex 内置的 `web_search`（默认 `cached`，需要时效时设为 `live`，[config.schema.json](https://raw.githubusercontent.com/openai/codex/HEAD/codex-rs/core/config.schema.json)）加自托管的 SearXNG 与 MIT 许可的 `mcp-searxng` 桥（[repo](https://github.com/ihor-sokoliuk/mcp-searxng)）；后者的意义在于拿到可落库、可复现的原始 SERP 行，并且采集可以在模型循环之外用 cron 跑、不消耗 token。SearXNG 的 JSON 输出默认关闭，必须在 `settings.yml` 里开启。抓取按成本阶梯走：`curl` 加 trafilatura / MarkItDown 处理静态页，Crawl4AI 的 `crwl` 处理 JS 页面，Scrapling 自带的 stdio MCP 处理有防护的页面（[repo](https://github.com/D4Vinci/Scrapling)），Playwright MCP 处理需要交互的流程；隐身浏览器修的是指纹而不是 IP 信誉，数据中心 IP 被拦时只有住宅出口或付费 API 能解决。存储走文件优先：采集器把原始 JSONL 追加进私有 git 仓库，去重脚本按规范化 URL 或内容哈希写入单个 DuckDB 文件，Codex 通过 `duckdb` 命令行或 `mcp-server-motherduck` 只读查询（[repo](https://github.com/motherduckdb/mcp-server-motherduck)）。调度用本地 cron 加 `codex exec --json --output-schema`，或 GitHub Actions 加 `openai/codex-action`（[repo](https://github.com/openai/codex-action)）。GPT Researcher、local-deep-research 这类框架在 Codex 已是编排者的情况下是冗余的，LangChain 的 `open_deep_research` 等知名仓库已归档。

## 推荐组合：四个技能包、十来个 MCP、一个 DuckDB 文件

按环节整理的推荐方案如下。数据源层的选择见上一节的大表，这里只列流水线环节。

| 环节 | 首选免费方案 | 备选 | 付费补充 | 接入 Codex 的方式 | 现成还是自建 |
|---|---|---|---|---|---|
| 搜索 | Codex 内置 `web_search` + 本机 SearXNG + `mcp-searxng` | `uvx duckduckgo-mcp-server`；匿名的 Exa 托管 MCP | Brave / Tavily 搜索 API | `config.toml` 中 `web_search = "live"`；`[mcp_servers.searxng] command="npx" args=["-y","mcp-searxng"]` 并设置 `SEARXNG_URL` | 现成 |
| 抓取 | `curl` + trafilatura / MarkItDown → Crawl4AI `crwl` → Scrapling MCP → Playwright MCP | `uvx mcp-server-fetch`；Jina Reader | Firecrawl 云；Apify / Bright Data MCP 的免费月额度 | `scrapling mcp`；`codex mcp add playwright npx "@playwright/mcp@latest"` | 现成 |
| 多源讨论发现 | last30days-skill | reddit-pain-research；pain-miner CLI | ScrapeCreators key 作为回填 | `npx skills add mvanhorn/last30days-skill -g -a codex` | 现成 |
| 信号短语闸门 | 自建脚本，规则取自 Houseofmvps `patterns.ts`、BID 查询句式、Whinelist 模板（均 MIT） | lefttree / sunny-kobe 的关键词表 | — | 仓库内 Python 脚本 | 自建，零件现成 |
| LLM 抽取 | Codex 自身，输出严格 JSON（问题、人群、付费意愿等级、现有方案、原话、URL） | — | — | 自建 skill，放在 `.agents/skills/` | 自建；字段设计可参考 nichebot 与 rawalrahul，但二者无许可证，须重写 |
| 清洗与存储 | JSONL 入 git → 哈希去重 → DuckDB | SQLite + sqlite-utils + Datasette；[dbhub](https://github.com/bytebase/dbhub) | MotherDuck / Supabase（价格未查） | `codex mcp add duckdb -- uvx mcp-server-motherduck --db-path /abs/path/intel.duckdb` | 现成工具，表结构自建 |
| 市场需求 / 竞争 / 盈利分析 | marketingskills（`customer-research`、`competitor-profiling`、`pricing`）+ pm-skills（`market-sizing`、`competitor-analysis`） | emotix founder 技能（改写后）；Anthropic `competitive-brief`（Apache-2.0） | DataForSEO、Firecrawl MCP 作为 `competitor-profiling` 的数据后端 | `codex plugin marketplace add ...` | 现成 |
| 开源方案与许可证核查 | idea-reality-mcp + `gh api` + licensee + star-history + DeepWiki / repomix | github-mcp-server；scancode-toolkit | 不需要 | `uvx idea-reality-mcp`；`codex mcp add deepwiki --url https://mcp.deepwiki.com/mcp` | 自建 skill 串联现成零件 |
| 验证与淘汰 | idea-hunt 六道 kill-gate + MaxKmet 评分与最高风险假设测试 | [anti-sycophant 技能](https://github.com/machinesoul11/anti-sycophant-ai-agent-skills)（MIT） | — | 复制 `SKILL.md`；MaxKmet 自带 `AGENTS.md` | 现成，需按方向改写评分表 |
| 商业机会排行榜 | 自建：稳定 ID、聚类合并、分数历史、方向 profile | 借鉴 Horizon 的 profile 机制与 gapscout 的几何平均 | — | DuckDB 表 + Markdown 报告 | 必须自建 |
| 调度 | 本地 cron + `codex exec` | GitHub Actions + `openai/codex-action` | — | `codex exec --json --output-schema schema.json` | 现成 |
| 移交 Codex 开发 | 排行榜条目 + 证据文件作为输入的自建 skill | [idea-to-ship-skills](https://github.com/nelsonwerd/idea-to-ship-skills)（MIT，作者警告其非常耗 token） | — | `$skill-name` | 自建薄层 |

落地顺序建议分六步，每一步都以“先记录哪里失败，再决定是否花钱”为原则。第一步是环境冒烟测试，用一到两天完成：建好 `.agents/skills/`、`AGENTS.md` 和 `config.toml` 骨架，然后在你实际运行 Codex 的那台机器上逐个验证可达性，尤其是 Reddit、YouTube、Google Play 和 Google Trends 是否对你的出口 IP 放行。这一步同时决定一个架构选择：浏览器类和反爬类采集应当放在本地机器或住宅 IP 上，云端只跑 API 采集和 Codex 分析。第二步接入零成本且稳定的来源，包括 GitHub、HN、arXiv / Papers with Code、Stack Exchange、应用商店评论、Product Hunt 和 TrustMRR，同时把 JSONL → DuckDB 的落库链路和八短语闸门做出来；到这一步系统已经能产出有原话和链接的证据。第三步接 Reddit：用 Arctic Shift 存档加网页搜索定位帖子、再拉评论树，采到即落本地，并安装 last30days 做发现；设计上要假设这条免费通道在 2027 年 3 月前后失去新数据，短语匹配与打分层保持与来源无关。第四步自建抽取、聚类、打分和排行榜，并把“开源方案与许可证核查”做成独立 skill；验证环节直接挂 idea-hunt 的闸门和 MaxKmet 的评分流程。第五步接消费趋势通道，先上 Trends 的 RSS 路径、free-seo-mcp、Amazon 自动补全与本地抓取、Google 广告透明度 MCP。第六步才引入带预算上限的付费补充，优先级依次是 Apify 与 Bright Data 的免费月额度、DataForSEO 的 50 美元充值、Keepa 和一个 TikTok Shop 工具；规则是只有当免费或本地工具返回“被拦截”时才升级到付费通道。

落地之前，下面这些结论需要你自己验证，因为调研中它们要么未经一手核实，要么来源互相冲突。

| 待验证结论 | 现有依据 | 可信度 | 验证办法 |
|---|---|---|---|
| Reddit 公共 API 于 2027 年 3 月关闭，RSS 已于 2026-11-13 下线 | 三个仓库 README + 新闻搜索摘要；官方原文未打开 | 多源一致，未经一手核实 | 阅读 r/redditdev 公告与 Data API 条款原文 |
| Reddit 匿名 `.json` 是否仍可用 | 多个 README 称 403；last30days 等称家庭 IP 可用 | 冲突 | 在自己的出口 IP 上实测 |
| 所有 skill 与 MCP “在 Codex 中可用” | README 与源码阅读 | 未实测 | 逐个冒烟测试，尤其是 Product Hunt 与 Hugging Face 的 OAuth 流程 |
| ScrapeCreators 免费额度 | 博客称 100 额度；CLI README 与 last30days 称 10,000 次免费调用 | 冲突 | 注册后查看账户 |
| Brave 搜索 API 免费层 | 第三方称 2,000 次免费层已在 2026 年 2 月改为每月 $5 额度；另一方称无免费方案 | 冲突，全部二手 | 查看官方定价页 |
| 各付费工具价格（Apify actor、Keepa、DataForSEO、EchoTik、SerpApi 等） | 厂商页或第三方页面的搜索摘要 | 二手 | 购买前复核 |
| TikTok Shop 能否免费抓取 | omkarcloud 称可以；2scraper 实测全被拦 | 冲突 | 默认按不可行规划 |
| Product Hunt 官方 MCP 的工具、限额与 API 商用条款 | 第三方 README 与安装页 | 二手 | 阅读 api.producthunt.com/v2/docs |
| Upwork 条款禁止用官方接口持续监控全站 | 厂商博客 | 二手 | 阅读 Upwork API 与 MCP 条款 |
| Amazon PA-API 的实际停用日期 | 官方通知写 2026-05-15；第三方写 2026-04-30 | 冲突 | 对新手无实际影响，可忽略 |
| 推荐评分方案的权重与阈值 | 调研者综合多个未经验证的评分表 | 未验证 | 用自己的历史判断做小样本回测 |

## 结论

这次调研改变了“该把力气花在哪”的判断。采集不再是护城河，因为几乎每个数据源都有人做过免费或低价的通道；真正稀缺的是三样没人做的东西：一个跨来源、可追溯到原话与链接的证据库，一个能跨运行保持稳定并记录分数历史的排行榜，以及对评分是否有预测力的校准。没有任何开源或公开的商业项目发表过回测，所以最早开始积累“当时的分数与后来的结果”的人，拿到的是别人复制不了的资产。这也意味着第一版不必追求八个方向全覆盖：开源项目商业化、AI SaaS 和海外工具网站三个方向全链路免费，适合先跑通；数字产品与跨境电商的量化口径需要付费数据并从零设计，适合放在第二批。

另外两个推论值得现在就落实。一是 Reddit 依赖必须对冲：把应用商店低星评论、HN 评论、Stack Exchange 和 Discourse 论坛当作同等地位的证据源，并从第一天起把采到的 Reddit 内容落到本地，因为免费存档很可能在 2027 年 3 月之后停止增长。二是调研过程中暴露的空白本身就是候选机会：GitHub 上没有任何有分量的 Chrome Web Store 研究型 MCP，也没有面向 Etsy、Gumroad 的在维护开源需求工具，而 GummySearch 退出后，仍在维护且许可证允许商用的开源继任者 star 都只有两位数。你的系统建成之后，第一批应当拿去打分的点子，可以就是它自己缺的这几个零件。
