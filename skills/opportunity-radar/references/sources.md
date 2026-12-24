# 数据来源

## 脚本直接支持的来源（免费、免登录、无需密钥）

| 命令 | 来源与接口 | 能拿到什么 | 限制 | 实测情况（2026-12-24） |
|---|---|---|---|---|
| `collect hn` | Hacker News 的 Algolia 搜索接口 | 评论和帖子全文、作者、时间、链接；`--kind` 可选 `comment` / `story` / `ask_hn` / `show_hn` | 评论没有分数；人群偏技术；检索出的评论大多跑题，靠相关性过滤筛掉 | 可用 |
| `collect se` | Stack Exchange API 2.3 | 问题标题和正文、分数、浏览量、标签。默认站点 `softwarerecs`（专门求推荐软件）、`stackoverflow`、`superuser`、`webapps` | 匿名额度按 IP 计，每天约 300 次，共享出口时更少；设置环境变量 `STACKEXCHANGE_KEY` 可提高。内容更新慢，`--since` 建议给到 1000 天以上 | 可用 |
| `collect reddit` | Arctic Shift 存档（志愿者运营） | 指定子版块内的评论或帖子全文、作者、时间 | 必须指定 `--sub`，没有全站搜索；分数和评论数滞后；不保证可用；Reddit 收紧接口后存档可能停止更新 | 测试时该服务对检索请求一律返回 500（服务端故障），采集逻辑只有离线测试，未实测 |
| `collect appstore` | iTunes 搜索接口 + App Store 评论订阅源 | 按关键词找应用，取每个应用最近的低星评论（每页 50 条，最多 10 页） | 评论没有独立链接，证据链接指向应用的评论页；只有最近约 500 条；连续请求偶尔返回 403，脚本会自动重试 | 可用 |
| `collect gh-issues` | GitHub 搜索接口 | 按点赞排序的 issue 标题和正文、点赞数 | 匿名每分钟 10 次搜索，脚本已自动放慢；短语匹配较松，靠信号权重过滤 | 可用 |
| `oss-check` | GitHub 搜索接口；可选 npm、PyPI 下载量 | 候选仓库的星标、许可证、最近推送、是否归档、未关闭 issue 数 | 搜索结果按星标排序，前几名常常不相关，必须读过再选；许可证只取 GitHub 识别出的那一个，识别不出时需人工读 LICENSE | 可用 |

实测是在一台云端机器上各跑了一两个关键词，不代表在你的网络和更大的请求量下同样稳定。每次开工先跑 `radar.py doctor`。某个来源返回的字段和预期不一致时，采集结果会是 0 条或报错，不会写入错误数据；遇到这种情况如实告诉用户，并改用下面的补充方式。

## 相关性过滤

带 `--topic` 采集时，脚本会记录关键词是否出现在信号短语前后 300 个字符以内。不满足的证据仍然入库，但 `evidence` 默认不返回（`stats` 里的 `off_topic` 是这类证据的条数）。实测中 Hacker News 按「信号短语 + invoice」检索到的 40 条评论，有 36 条属于这种情况。想看被筛掉的内容加 `--include-off-topic`。App Store 评论来自按关键词搜到的应用，一律视为相关。

Stack Exchange 带关键词时每个站点只按关键词检索一次，信号短语在本地匹配；`softwarerecs` 站的提问本身就是在找软件，自带一个 3 分的信号。

设置 `GITHUB_TOKEN` 可以把 GitHub 搜索提高到每分钟 30 次；没有也能用。

## 八类信号短语

`python3 scripts/radar.py signals` 列出全部。采集时每类信号会用 3 个检索短语各搜一次，再和关键词组合。

| 信号 id | 含义 | 权重 |
|---|---|---|
| `wish_tool` | 希望有人开发一个工具 | 4 |
| `alternative` | 正在寻找替代产品 | 4 |
| `too_expensive` | 嫌贵，存在低价替代机会 | 4 |
| `would_pay` | 明确的付费意愿 | 5 |
| `automate` | 自动化需求 | 3 |
| `tired_manual` | 重复劳动痛点 | 4 |
| `simple_tool` | 想要轻量的工具 | 3 |
| `free_alternative` | 找免费或开源替代 | 3 |
| `workaround`、`churn` | 已经自己凑方案；已经弃用现有产品（不单独检索，只在入库时识别） | 3 |

一条证据的信号权重是命中的各类权重之和，最高 10。App Store 两星及以下的评论额外加 2。`evidence --min-weight 3` 是默认的阅读门槛。

## 八个方向该用哪些来源

| 方向 | 脚本采集 | 需要你补充的（用已接入的 MCP 或网页搜索） |
|---|---|---|
| AI SaaS | `hn`、`reddit`、`se`、`appstore` | Product Hunt 上的同类产品和评论；竞品定价页 |
| Chrome 浏览器插件 | `reddit`、`hn`、`se --site webapps` | Chrome 商店里同类插件的用户数、评分和低星评论（直接读详情页） |
| 开源项目商业化 | `gh-issues`、`hn --kind show_hn`、`oss-check --npm/--pypi` | 仓库的星标增长；读代码和 issue |
| 海外工具网站 | `reddit`、`se`、`hn` | 搜索趋势、搜索量和点击单价；搜索结果首页现状 |
| AI Agent / Skill | `gh-issues`、`hn`、`oss-check` | 各技能目录和 MCP 列表里是否已有同类 |
| 数字产品 | `reddit`（相关兴趣版块） | Etsy、Gumroad 上同类商品的价位和评价数 |
| 自动化服务 | `reddit`（行业版块）、`hn` | 外包平台上同类需求的描述和预算 |
| 跨境电商 | `reddit`（品类版块） | Amazon 榜单和差评、TikTok 相关话题 |

## 脚本没有覆盖的来源怎么补

这些来源要么有官方 MCP，要么没有稳定的免费接口。用补充来源得到的事实，写进对应维度的 `reason` 并附链接；它们不进证据库，也不计入证据门槛。

| 来源 | 免费可行的做法 | 现实情况 |
|---|---|---|
| Product Hunt | 官方远程 MCP（`https://mcp.producthunt.com/mcp`，浏览器登录授权）；或网页搜索 | 调研时未实测登录流程 |
| Google Trends | 社区维护的 Trends MCP，或直接看网页 | 非官方接口在云服务器 IP 上经常被限流，只适合在本机低频使用 |
| Chrome 商店 | 直接读少量插件的详情页 | 没有官方读取接口，也没有成熟的开源工具；批量扫描需付费 |
| Trustpilot / G2 / Capterra | 网页搜索摘要找线索 | 直接抓取基本都会被拦；批量评论需付费（约每千条数美元） |
| X | 网页搜索找公开帖子 | 没有免费官方接口；用登录 cookie 的工具有封号风险，本 Skill 不用 |
| Amazon | 自动补全词、公开榜单页 | 销量排名和价格历史需付费工具 |
| TikTok / TikTok Shop | 公开话题页抽查 | 销量数据免费拿不到 |
| Etsy / Gumroad | 手工看搜索结果页 | 抓取会被拦，销量只有付费估算 |
| Upwork | 官方 MCP 只面向自己账号的招聘和求职 | 全站监控不在条款允许范围内 |
| Indie Hackers | 网页搜索 | 没有接口；独立开发者收入数据可查 TrustMRR |

以上「现实情况」来自 2026 年 12 月对各项目文档的调研，没有逐项实测，价格是二手数字。

## 关于 Reddit

多个开源项目的文档和媒体报道称 Reddit 的公开数据接口将在 2027 年 3 月前后关闭，调研时没能打开 Reddit 官方公告核实。按最坏情况设计：采到的内容当场入库，同一个机会尽量用 Hacker News、Stack Exchange、应用商店评论交叉印证，不让任何机会只靠 Reddit 一个来源成立。
