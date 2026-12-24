# User-voice data sources: open-source MCP servers, CLIs and scrapers for mining real user needs (state as of 2026-12-24)

Method note (applies to every section): star counts, SPDX licence and last-push dates come from the GitHub Search API queried on 2026-12-24; tool lists, install commands and caveats come from each repo's README at HEAD on the same day. Nothing was cloned, installed or executed, so "works" always means "the maintainer's README says it works". "Stale" = no push for 9+ months (before ~2026-03-24). Codex connection facts: Codex registers stdio servers with `codex mcp add <name> -- <command>` or a `[mcp_servers.<name>]` table in `~/.codex/config.toml`, and remote servers with a `url` key (Streamable HTTP) — [OpenAI Codex MCP docs](https://developers.openai.com/codex/mcp). So any `npx`/`uvx` stdio server below is directly usable from Codex; "skills" install via `npx skills add <repo> -a codex`.

## 1. Reddit: which MCP servers still work in late 2026, and what are the API terms?

### Takeaway
The Reddit landscape changed fundamentally in autumn 2026: Reddit ended RSS (2026-11-13), stopped accepting new public-API requests (2026-10-31), and says the remaining public Data API closes in March 2027, so every "create a Reddit app and paste client id/secret" MCP only works for people who already hold approved credentials. For a new user the only free, keyless, MCP-ready path is `jordanburke/reddit-mcp-server` in keyless mode (reads the Arctic Shift archive); everything else is either a hosted third-party service, a browser-session tool, or an unauthenticated scraper that Reddit blocks from many networks.

### Cited Findings

**Reddit platform/API status (the constraint that decides everything else)**
- Reddit announced on 2026-09-30 that it is ending RSS feeds and its public Data API and moving apps to its Developer Platform; timeline: 2026-10-31 stops accepting new requests for public API access; 2026-11-13 RSS ends (feeds answer "Not Found"); 2027-01-12 starts removing access for apps that have not registered at developers.reddit.com/app-registration; March 2027 closes public API access for all remaining apps — [jordanburke/reddit-mcp-server README](https://github.com/jordanburke/reddit-mcp-server), which cites the [r/redditdev post](https://www.reddit.com/r/redditdev/comments/1wubcvf/); same dates in [karanb192/reddit-mcp-buddy README](https://github.com/karanb192/reddit-mcp-buddy)
- Press coverage confirms the same dates (RSS retired 2026-11-13, remaining public Data API access ends March 2027, unregistered apps lose access from 2027-01-12); Devvit is the intended replacement for supported apps/bots, while "researchers, social listening tools and AI assistants will need commercial deals instead" — [TechRepublic](https://www.techrepublic.com/article/news-reddit-rss-public-api-shutdown/), [Decrypt](https://decrypt.co/379892), [Techwyse](https://www.techwyse.com/news/social-media/reddit-rss-feeds-ending-public-api-shutdown-2027), [TechCrunch 2026-09-30](https://techcrunch.com/2026/09/30/reddit-is-killing-rss-feeds-ending-public-api-access-because-of-ai-bots/) (search-result summaries only; the articles and the original Reddit posts could not be fetched from this environment)
- Earlier step: on 2025-11-11 Reddit introduced the "Responsible Builder Policy" and closed self-service access to the public data API; developers must request access and get explicit approval — [r/redditdev announcement mirror](https://r.datuan.dev/r/redditdev/comments/1oug31u/introducing_the_responsible_builder_policy_new/noc7fhe/?context=3), [CPO Magazine](https://www.cpomagazine.com/digital/reddits-2026-api-changes-what-enterprise-data-and-privacy-teams-need-to-know/)
- "Reddit's unauthenticated API no longer works. As of mid-2026, Reddit blocks unauthenticated API requests with HTTP 403"; existing OAuth credentials (apps created at /prefs/apps before Nov 2025 or approved by Developer Support) still work at 60–100 req/min until March 2027 if registered by 2027-01-12 — [jordanburke/reddit-mcp-server README](https://github.com/jordanburke/reddit-mcp-server)
- Independent confirmation of the unauthenticated block: "Reddit now blocks unauthenticated requests from many networks (`HTTP 403 ... blocked by network security`)"; OAuth app-only limit "about 100 requests per minute" — [eliasbiondo/reddit-mcp-server README](https://github.com/eliasbiondo/reddit-mcp-server); "legacy JSON endpoints ... are now behind login walls" — [reddrix README](https://github.com/Coding-Doctor-Omar/reddrix)
- GummySearch (was $29–$199/mo) shut down on 2025-11-30 — [dancolta/subscope README](https://github.com/dancolta/subscope)

**Reddit MCP servers (all stdio unless noted)**

| Repo | Stars / licence / last push | Runtime + run command | Tools | Credentials | Status & caveats |
|---|---|---|---|---|---|
| [karanb192/reddit-mcp-buddy](https://github.com/karanb192/reddit-mcp-buddy) | 934 / MIT / 2026-12-23 | TS; `npx -y reddit-mcp-buddy` (also `--http`, Docker) | `browse_subreddit` (sort + time hour…all), `search_reddit` (filter subreddit/author/time/flair; sort relevance/hot/top/new/comments), `get_post_details` (comments: up to 500 requested, depth up to 10), `get_post_images`, `find_subreddits`, user analysis, `reddit_explain`; opt-in write tools | **Required**: `REDDIT_CLIENT_ID` + `REDDIT_CLIENT_SECRET` of an already-approved app. README: "there is no way to get new credentials"; without them every Reddit tool errors | Actively maintained, cleanest output, but **no longer keyless** (its keyless path was RSS). Dies with the public API in March 2027 |
| [jordanburke/reddit-mcp-server](https://github.com/jordanburke/reddit-mcp-server) | 384 / MIT / 2026-12-19 | TS; `npx reddit-mcp-server` (Docker, HTTP mode with bearer token) | `browse_subreddit`, `get_top_posts`, `get_reddit_post`, `get_post_comments`, `get_more_comments`, `search_reddit`, `get_user_info/posts/comments`, `get_subreddit_info/rules`, `get_trending_subreddits`, write tools | **Optional**. With OAuth creds: all tools, live, 60–100 rpm. **Keyless mode**: reads come from Arctic Shift | Best free pick for new users. Keyless limits: post search **needs a `subreddit`**; sort/`time_filter` ignored (newest only); scores/comment counts lag ("often 0 or 1 on recent posts"); keyword search on large subreddits is slow/throttled; Arctic Shift is "run by one volunteer", no uptime guarantee |
| [dialog-tools/reddit-research-mcp](https://github.com/dialog-tools/reddit-research-mcp) | 293 / MIT / 2026-11-18 | Python/FastMCP, **hosted**: `https://mcp.dialog.tools/mcp`; Codex via `npx -y mcp-remote https://mcp.dialog.tools/mcp …` | 3 meta-tools (`discover_operations`, `get_operation_schema`, `execute_operation`) → `discover_subreddits` (semantic search over 20,000+ subreddits), `search_subreddit`, `fetch_posts`, `fetch_multiple`, `fetch_comments` | None on user side ("server handles authentication") | Free, built for customer discovery with citations (upvote counts + direct URLs). Hosted dependency on a company (Dialog); README says nothing about what happens after Reddit's March 2027 closure |
| [eliasbiondo/reddit-mcp-server](https://github.com/eliasbiondo/reddit-mcp-server) | 170 / MIT / 2026-10-24 | Python; `uvx reddit-no-auth-mcp-server` | `search`, `search_subreddit`, `get_post`, `get_subreddit_posts`, `get_user`, `get_user_posts` | Optional; `REDDIT_PROXY`; falls back to OAuth app creds | Keyless path uses the browser JSON endpoints, which "Reddit blocks … from many networks" (403) |
| [Arindam200/reddit-mcp](https://github.com/Arindam200/reddit-mcp) | 301 / MIT / 2025-12-21 (stale, 12 mo) | Python | `search_posts(query, subreddit, sort, time_filter, limit)` etc. | `REDDIT_CLIENT_ID` required | Works only with existing creds |
| [adhikasp/mcp-reddit](https://github.com/adhikasp/mcp-reddit) | 448 / MIT / 2025-05-11 (stale, 19 mo) | Python; `uvx --from git+https://github.com/adhikasp/mcp-reddit.git mcp-reddit` | `fetch_hot_threads`, post detail with comments; **no search tool** | None configured (`env: {}`) | Stale; no search; see Inferences |
| [Hawstein/mcp-server-reddit](https://github.com/Hawstein/mcp-server-reddit) | 188 / MIT / 2026-06-10 | Python; `uvx mcp-server-reddit` | 8 browse tools (`get_frontpage_posts`, `get_subreddit_hot/new/top/rising_posts`, `get_post_content`, `get_post_comments`, `get_subreddit_info`); **no search tool** | None; uses `redditwarp` against "Reddit's public API" | No keyword search, so weak for demand mining; see Inferences |
| [GridfireAI/reddit-mcp](https://github.com/GridfireAI/reddit-mcp) | 19 / MIT / 2025-03-25 (stale, 21 mo) | Python/PRAW; `uvx reddit-mcp` | `search_posts` (within a subreddit), `search_subreddits`, `get_submission`, `get_comments_by_submission`, `get_comment`, `get_subreddit` | `REDDIT_CLIENT_ID/SECRET` required | Stale; only for existing creds |
| [redditapis/redditapis-mcp](https://github.com/redditapis/redditapis-mcp) | 180 / MIT / 2026-11-24 | JS; `npx -y redditapis-mcp@latest`; hosted `https://api.redditapis.com/mcp` | 76 tools (40 Reddit reads, monitors, account tools) | **Paid third-party key** `REDDITAPIS_KEY` (redditapis.com) | Commercial unofficial API; MCP wrapper is MIT, the data service is not open |
| [jacklenzotti/pullpush-mcp](https://github.com/jacklenzotti/pullpush-mcp) | 4 / MIT / 2026-03-26 (borderline stale) | TS; `npx -y pullpush-mcp` | `search_comments` (q, subreddit, author, after/before incl. `30d`, sort by `created_utc`/`score`, size ≤100), `search_submissions` (q, title, selftext, score `>100`, num_comments filters) | None | Only MCP found that does **site-wide full-text comment search**; depends on PullPush uptime (see section 2) |

**Non-MCP Reddit libraries/CLIs**
- [praw-dev/praw](https://github.com/praw-dev/praw): 4,315 stars, BSD-2-Clause, pushed 2026-12-22, Python; official-API wrapper, so it needs approved credentials — [GitHub](https://github.com/praw-dev/praw)
- [Coding-Doctor-Omar/reddrix](https://github.com/Coding-Doctor-Omar/reddrix): 169 stars, MIT, pushed 2026-11-21; `pip install -U reddrix`; no login/API key; keyword search via Reddit's current "shreddit" search, full comment threads with 24+ fields; scrapes New Reddit HTML/internal endpoints that are "protected by Cloudflare", ships a stealth mode and proxy support, and its README advertises residential proxies ($0.85/GB) for when you get blocked — [README](https://github.com/Coding-Doctor-Omar/reddrix)
- [datavorous/yars](https://github.com/datavorous/yars): 252 stars, MIT, pushed 2026-08-03; README warns "Use with rotating proxies, or Reddit might gift you with an IP ban" — [README](https://github.com/datavorous/yars)

### Inferences
- `adhikasp/mcp-reddit` and `Hawstein/mcp-server-reddit` take no credentials and call Reddit's public endpoints; given the documented mid-2026 403 block on unauthenticated requests, both are probably broken or unreliable from most networks, and neither has a search tool anyway. Treat both as not recommended.
- Any workflow built on a personal Reddit OAuth app has a hard expiry of March 2027 (earlier, 2027-01-12, if the app is unregistered). Building the user's system around `reddit-mcp-buddy` or PRAW would be building on a path Reddit has scheduled for removal.
- Codex cloud/sandbox IPs are data-centre IPs, so unauthenticated Reddit scraping (eliasbiondo, yars, reddrix without proxies) is the least likely to work there; archive-based reads (Arctic Shift) are IP-agnostic.
- Reddit's stated position that social-listening and AI-assistant use needs a commercial agreement means scraping or logged-in-session automation carries ToS risk; the archive route is the lowest-friction option but still redistributes Reddit content without Reddit's blessing.

### Gaps
- Could not open Reddit's own announcement, Data API Terms, or Responsible Builder Policy text from this environment (reddit.com and news hosts are blocked), so the "100 QPM free tier" figure is only corroborated by third-party READMEs (60–100 req/min), not by Reddit's own page.
- No source found for what commercial Reddit data licensing costs for a small team.
- `dialog-tools`' continuity plan after March 2027 is undocumented.

## 2. Reddit historical/archive alternatives and open-source "pain point finder" projects

### Takeaway
Arctic Shift is the dependable free archive (documented API, no key) but its keyword search only works inside a named subreddit or author; PullPush is the only free API with site-wide full-text search and is reported as intermittently down. A wave of small open-source GummySearch replacements exists (Whinelist, needminer, pain-miner, subscope, dsh-reddit-research), most of them under 100 stars; the ones built on Arctic Shift, HN Algolia and App Store feeds survive Reddit's shutdown, the ones built on Reddit RSS or `.json` do not.

### Cited Findings

**Archives**
- [ArthurHeitmann/arctic_shift](https://github.com/ArthurHeitmann/arctic_shift): 2,155 stars, **no licence file detected**, pushed 2026-12-18. Base URL `https://arctic-shift.photon-reddit.com`; "No uptime or performance guarantees"; endpoints `/api/posts/search`, `/api/comments/search`, `/api/comments/tree`, `/api/posts|comments/search/aggregate`, subreddit and user search, ID lookup (500 ids) — [API README](https://github.com/ArthurHeitmann/arctic_shift/blob/master/api/README.md)
- Arctic Shift search parameters: `subreddit`, `author`, `after`, `before`, `limit` 1–100 or `auto` (100–1000), `sort` asc/desc by `created_utc`, `fields`; post keyword params `title`, `selftext`, `query` and comment keyword param `body` are "Only in use with `author` or `subreddit` parameter (not supported with very active users or subreddits)" — i.e. **no global full-text search** — [API README](https://github.com/ArthurHeitmann/arctic_shift/blob/master/api/README.md)
- Arctic Shift comment tree: `/api/comments/tree?link_id=…&limit=9999` returns all comments of a post (limit up to 25,000) — [API README](https://github.com/ArthurHeitmann/arctic_shift/blob/master/api/README.md)
- Arctic Shift "collects its data through Reddit's API", so "the archive may stop getting new posts" after March 2027; already-archived data would remain — [jordanburke/reddit-mcp-server README](https://github.com/jordanburke/reddit-mcp-server)
- A real end-to-end test on 2026-11-13 (same day RSS ended) pulled r/esp32, 3 days, 84 posts and 33 comments through Arctic Shift in 28 s; the tool also notes Arctic Shift returns HTTP 422 on some comment calls and needs back-off — [liangdabiao/dsh-reddit-research README](https://github.com/liangdabiao/dsh-reddit-research)
- PullPush: "provides free access to Reddit's historical data without requiring authentication"; search endpoints accept a global `q` across comments and submissions plus subreddit/author/date/score filters — [jacklenzotti/pullpush-mcp README](https://github.com/jacklenzotti/pullpush-mcp)
- PullPush reliability is disputed: third-party pages describe it as volunteer-run with outages "sometimes for weeks", a 1–2 month data lag, and conflicting rate limits (~1,000 req/hour vs ~15 req/min soft / 30 hard). Several of these pages are published by a paid competitor, so weight accordingly — [redditapis.com comparison](https://www.redditapis.com/blogs/best-pushshift-alternatives-2026), [xpoz.ai guide](https://www.xpoz.ai/blog/tutorials/how-to-get-historical-reddit-data-after-pushshift/)
- Helper libraries: [maxjo020418/BAScraper](https://github.com/maxjo020418/BAScraper) (24 stars, MIT, pushed 2026-02-18, async Python wrapper for PullPush + Arctic Shift); [marciob/reddit-search](https://github.com/marciob/reddit-search) (2 stars, no licence, pushed 2026-11-14, a Claude-Code-style skill that searches via PullPush + Arctic Shift with no auth)

**Open-source pain-point / idea miners**

| Repo | Stars / licence / last push | What it does | Data path | Verdict |
|---|---|---|---|---|
| [kaamz07/Whinelist](https://github.com/kaamz07/Whinelist) | 0 / MIT / 2026-12-10 | "GummySearch replacement that looks beyond Reddit": topic → six themes (solution requests, pain, ideas, money talk, opportunities, advice) with quotes + links; `node bin/whinelist.js "shopify merchants" --g2 … --appstore … --play …` | Reddit, G2, Google Play via **Context.dev** parsers (free account = 1,000 credits/month ≈ 65 scans); HN and App Store search via free official APIs; Claude Haiku writes the summary | Closest in spirit to the user's signal table; brand new and unstarred; depends on a third-party parser API |
| [happysproutstore-lang/needminer](https://github.com/happysproutstore-lang/needminer) | 0 / MIT / 2026-10-19 | CLI: category + countries → complaint types, verbatim "I wish…/please add…" quotes, willingness-to-pay phrases, opportunity score; Markdown/CSV/JSON | **Zero keys, no Reddit**: iTunes Search API, App Store reviews RSS, HN Algolia, Stack Exchange API 2.3 (300 req/day anonymous), optional pytrends + Gemini | Most robust against platform lock-downs; `git clone` + `pip install -e .` |
| [AdvancingTitans/pain-miner](https://github.com/AdvancingTitans/pain-miner) | 21 / MIT / 2026-07-11 | Python CLI + agent skill (`SKILL.md`): finds communities, mines hot threads, outputs micro-SaaS ideas with `post_intent`, `commercial_signals`, `source_health` | Reddit via Arctic Shift (no login), HN Algolia + Firebase, V2EX; flags anonymous `.json` 403s explicitly | Good skill template; default no-login |
| [sunny-kobe/pain-miner](https://github.com/sunny-kobe/pain-miner) | 4 / no licence / 2026-05-18 | `python -m pain_miner search "API testing" --platforms hn,reddit` → scored report with source URLs | HN Algolia, Reddit `.json` (now blocked), Product Hunt GraphQL (token), X API (bearer), or OpenCLI browser session (`opencli:reddit`) | Reddit path only viable through OpenCLI |
| [liangdabiao/dsh-reddit-research](https://github.com/liangdabiao/dsh-reddit-research) | 25 / NOASSERTION / 2026-11-16 | DeepSeek-Harness plugin: subreddit crawl → five-way classification, pain-point scorecard (prevalence 50 × severity 30 × trend 20), commercial signals (buy/pay/churn) | Arctic Shift only | Methodology worth copying; tied to the DSH host, not Codex |
| [dancolta/subscope](https://github.com/dancolta/subscope) | 34 / MIT / 2026-12-19 | Claude Code plugin surfacing buyer-intent threads with 8 buying-signal patterns | "reads Reddit's public RSS feeds" | README still describes RSS as the data source; RSS ended 2026-11-13, so current function is unverified. Claude-Code-specific |
| [camillaai/reddit-pain-point-research](https://github.com/camillaai/reddit-pain-point-research) | 3 / MIT / 2026-11-19 | Pure markdown skill: uses the host agent's web search to find Reddit threads, "without using the Reddit API" | Host web search | No code; portable to any agent with web search |
| [Mohamedsaleh14/Reddit_Scrapper](https://github.com/Mohamedsaleh14/Reddit_Scrapper) | 222 / NOASSERTION / 2026-02-16 (stale) | GPT-scored marketing pain points | Reddit API (needs creds) | Most-starred of the group but stale and credential-bound |
| [lefttree/reddit-pain-points](https://github.com/lefttree/reddit-pain-points) | 10 / MIT / 2026-02-04 (stale) | Gemini-analysed product ideas | Reddit | Stale |
| [theomarsoliman/app-ideas-from-reddit](https://github.com/theomarsoliman/app-ideas-from-reddit) | 81 / MIT / 2026-09-20 | Static dataset: 614 app ideas from Reddit requests "where someone asked for software that does not exist yet" | — | Useful seed dataset, not a tool |
| [archoor/painspotter-mcp](https://github.com/archoor/painspotter-mcp) | 1 / MIT / 2026-06-15 | Hosted MCP `https://painspotter.ai/mcp/` with pre-analysed opportunities from Reddit, HN, Product Hunt, Stack Exchange | Vendor's own pipeline; needs `X-API-Key`, free tier with quota | Hosted product, not reusable code |

### Inferences
- For "search all of Reddit for 'I wish there was a tool that…'" the free options are (a) PullPush `q=` when it is up, (b) Arctic Shift iterated over a curated subreddit list, or (c) the agent's own web search with `site:reddit.com` followed by thread hydration through Arctic Shift's `/api/comments/tree`. Option (c) is the pattern used by last30days (`--reddit-threads`) and the camillaai skill and is the most resilient.
- Because Arctic Shift itself ingests through Reddit's API, the free archive route has a plausible end-of-fresh-data date around March 2027; the system should store what it collects locally rather than assume re-query later.
- None of the open-source GummySearch replacements has meaningful adoption (all ≤34 stars except stale Reddit_Scrapper); they are best used as reference implementations for phrase lists and scoring, not as dependencies.

### Gaps
- PullPush live status and real rate limits could not be checked (no first-party status page reachable); figures above are from competitor-authored pages.
- Arctic Shift publishes no numeric rate limit; only "limited API" and throttling behaviour are documented.
- Did not verify whether subscope has moved off RSS in code (README unchanged).

## 3. Hacker News: best MCP servers and comment-search support

### Takeaway
HN is the easiest platform: the official Firebase API and the Algolia HN Search API are both public and keyless, and several maintained MCP servers expose full-text comment search with Ask HN / Show HN tags and date filters. `cyanheads/hn-mcp-server` is the most capable (npx, Docker, hosted, "Install in Codex" badge); the older servers named in the brief (pskill9, devabdultech, erithwik) are stale.

### Cited Findings

| Repo | Stars / licence / last push | Run command | Tools | Comment search / filters |
|---|---|---|---|---|
| [cyanheads/hn-mcp-server](https://github.com/cyanheads/hn-mcp-server) | 8 / Apache-2.0 / 2026-12-17 | `npx -y @cyanheads/hn-mcp-server` (env `MCP_TRANSPORT_TYPE=stdio`), `bunx`, Docker, or hosted Streamable HTTP `https://hn.caseyjhand.com/mcp` | `hn_get_stories` (top/new/best/ask/show/jobs), `hn_get_thread` (depth, maxComments, resumable cursor), `hn_get_user`, `hn_search_content` | Yes: Algolia search over stories, **comments**, polls, jobs; filters by type tags (Ask HN, Show HN, Launch HN), author, `storyId`/`parentId`, `dateRange` (ISO 8601), `minPoints`, `minComments`; exact-phrase quotes and `-` exclusion. No API key |
| [iannuttall/hn-get](https://github.com/iannuttall/hn-get) | 5 / MIT / 2026-10-29 | CLI `npx hn-get search "sqlite" --sort points --since 30d`; MCP `npx -y hn-get mcp`; also remote MCP + HTTP API on a Cloudflare Worker | `hn_search`, `hn_list`, `hn_item`, `hn_item_comments`, `hn_user`, `hn_user_activity`, `hn_replies`, `hn_who_is_hiring` | Yes; JSON-first CLI is convenient for Codex shell pipelines (`--format ndjson`) |
| [tomwojcik/news-ycombinator-mcp](https://github.com/tomwojcik/news-ycombinator-mcp) | 5 / MIT / 2026-10-01 | `uvx hn-mcp` | `get_thread` (depth control, `reply_count`), `get_comment_tree`, search, user | "full-text search across stories and comments with filters"; Algolia, no key |
| [devrelopers/hackernews-mcp](https://github.com/devrelopers/hackernews-mcp) | 17 / MIT / 2026-12-11 | Rust; must `cargo build --release` (no npx/uvx) | `get_stories`, `get_item`, `get_user`, `search` | `search` takes `tags` (`story`, `comment`, `ask_hn`, `show_hn`, `front_page`), `sort` relevance/date, `min_points`; every item carries `hn_url` |
| [erithwik/mcp-hn](https://github.com/erithwik/mcp-hn) | 77 / MIT / 2025-07-14 (stale, 17 mo) | `uvx mcp-hn` | `get_stories` (top, new, ask_hn, show_hn), `get_story_info`, `search_stories`, `get_user_info` | Story search only per README |
| [pskill9/hn-server](https://github.com/pskill9/hn-server) | 40 / MIT / 2024-12-31 (stale, 24 mo) | Node, build from source | story lists | No search documented |
| [devabdultech/hn-mcp](https://github.com/devabdultech/hn-mcp) | 19 / MIT / 2025-04-05 (stale, 20 mo) | Node | — | Not reviewed in depth |
| [karanb192/hn-mcp](https://github.com/karanb192/hn-mcp) | 6 / MIT / 2025-10-12 (stale, 14 mo) | Node | browse/search/comments/users | Not reviewed in depth |

- Underlying APIs: official HN Firebase API (docs repo [HackerNews/API](https://github.com/HackerNews/API), 13,517 stars, MIT) and Algolia HN Search (`search` and `search_by_date` endpoints, `tags=comment`, `numericFilters=created_at_i>…`) — [HN Search API docs](https://hn.algolia.com/api)
- The often-quoted "10,000 requests per hour" Algolia HN limit comes only from community packages; other third-party sources say the limit is undocumented — [hacker-news-api npm README](https://app.unpkg.com/hacker-news-api@2.0.0/files/README.md) vs [Apify actor notes](https://apify.com/puskin/hn-scraper.md)

### Inferences
- Stale HN servers probably still function because both upstream APIs are unchanged and keyless, but there is no reason to choose them over the maintained ones.
- For the user's phrase list, HN comment search with exact-phrase quotes plus `dateRange` (cyanheads) or `--since 30d` (hn-get) gives direct, citable hits with permalinks at zero cost; this should be the first source wired into the system.

### Gaps
- No first-party statement of the Algolia HN rate limit was found.
- Star counts of the best-maintained HN servers are very low (5–17), so longevity depends on single maintainers.

## 4. Review sites (Trustpilot, G2, Capterra) and App Store / Google Play reviews

### Takeaway
App-store reviews are the one review source that is genuinely free and open: mature MIT scrapers plus a keyless Apple RSS feed, and a working MCP (`appreply-co/mcp-appstore`). Trustpilot, G2 and Capterra are the opposite: no open-source scraper was found that reliably works without paid proxies or a hosted API, and their official APIs are gated to paying business customers, so these three should be treated as paid supplements.

### Cited Findings

**App Store / Google Play**

| Repo | Stars / licence / last push | Run / install | What it gives | Caveats |
|---|---|---|---|---|
| [appreply-co/mcp-appstore](https://github.com/appreply-co/mcp-appstore) | 80 / MIT / 2026-10-22 | No npm package: `git clone`, `npm install`, then stdio `node /abs/path/mcp-appstore/server.js` | 17 tools incl. `search_app`, `get_app_details`, `fetch_reviews` (ios/android, `country`, `lang`, `sort` newest/rating/helpfulness, `num` up to 1000, each review has a `url`), `analyze_reviews`, `get_similar_apps`, `get_pricing_details`, `get_version_history`, keyword tools | No key. Wraps the scrapers below, so inherits their limits |
| [facundoolano/google-play-scraper](https://github.com/facundoolano/google-play-scraper) | 3,022 / MIT / 2026-12-20 | `npm install google-play-scraper` (Node library) | app details, search, reviews, similar, permissions | Unofficial scraping of Google Play |
| [JoMingyu/google-play-scraper](https://github.com/JoMingyu/google-play-scraper) | 1,028 / MIT / 2026-12-07 | `pip install google-play-scraper` (Python) | app details, reviews with sort/filter by score, paging | Unofficial |
| [facundoolano/app-store-scraper](https://github.com/facundoolano/app-store-scraper) | 1,460 / MIT / 2025-07-27 (stale, 17 mo) | `npm install app-store-scraper` | app, search, similar, `reviews` | `reviews` page "maximum allowed is `10`" |
| [cowboy-bebug/app-store-scraper](https://github.com/cowboy-bebug/app-store-scraper) | 102 / MIT / 2021-02-16 (stale, ~6 years) | `pip install app-store-scraper` | App Store reviews | Abandoned |
| [KenanAtmaca/aso-mcp](https://github.com/KenanAtmaca/aso-mcp) | 6 / MIT / 2026-06-12 | `npx aso-mcp` (Node 22+) | 20 ASO tools: keywords, competitors, review sentiment; "No API key required", 155+ countries | App Store focus; low adoption |
| [happysproutstore-lang/needminer](https://github.com/happysproutstore-lang/needminer) | 0 / MIT / 2026-10-19 | `pip install -e .` CLI | App Store reviews → complaint classes, wish quotes, willingness-to-pay | See section 2 |

- Apple's keyless reviews feed: `itunes.apple.com/<country>/rss/customerreviews/page=<1..10>/id=<appId>/sortby=mostrecent/json`, 50 reviews per page, max 10 pages = about 500 most-recent reviews per app per country; not formally documented by Apple; the official App Store Connect reviews API only covers apps you own — [Apify actor documentation](https://apify.com/bovi/appstore-reviews.md), [Apple developer forum thread](https://developer.apple.com/forums/thread/758029)
- needminer documents using the iTunes Search API and the "customer reviews RSS (most recent, 50/page)" with no key — [needminer README](https://github.com/happysproutstore-lang/needminer)
- App Store Connect / Google Play Console MCP servers (e.g. [erayendes/app-store-connect-mcp](https://github.com/erayendes/app-store-connect-mcp), 76 stars, MIT; [mikusnuz/app-publish-mcp](https://github.com/mikusnuz/app-publish-mcp), 46 stars, MIT) manage **your own** apps' reviews, not competitors' — [GitHub search results](https://github.com/search?q=app+store+reviews+mcp&type=repositories)

**Trustpilot**
- [irfanalidv/trustpilot_scraper](https://github.com/irfanalidv/trustpilot_scraper) (24 stars, MIT, pushed 2026-11-01; `pip install trustpilot_scraper`, CLI `trustpilot-scraper www.example.com --max-pages 3 -o reviews.csv`) parses the page's `__NEXT_DATA__` JSON, but its own README states plain HTTP clients "usually get **HTTP 403**", re-checked 2026-10-31, and its sample run shows "Blocked (HTTP 403); using a page saved from the browser" — [README](https://github.com/irfanalidv/trustpilot_scraper)
- Other Trustpilot scrapers on GitHub are tiny or stale: hakimkhalafi/trustpilot-scraper (29 stars, last push 2021), robertvy/TrustpilotReviewScraper (8 stars, 2024-12) — [GitHub search](https://github.com/search?q=trustpilot+scraper&type=repositories)
- Trustpilot MCPs found are thin wrappers over hosted paid/freemium services: [eduair94/reviewcensus-mcp](https://github.com/eduair94/reviewcensus-mcp) (1 star; hosted `https://api.reviewcensus.com/mcp`, 9 read-only tools, works without a key at 100 questions/day, trial key 100 requests for 7 days, paid packs; "unofficial API"; server code is not in the repo), [HasData/trustpilot-mcp](https://github.com/HasData/trustpilot-mcp) (0 stars, MIT, HasData's hosted API), [scrapereviews/mcp-server](https://github.com/scrapereviews/mcp-server) (0 stars, MIT)
- Official Trustpilot API access is reported as an add-on for Premium and Enterprise business plans; a free business account does not include it; no per-review price published — [dataimpulse.com overview](https://dataimpulse.com/blog/trustpilot-api/), [bigideasdb review-site APIs](https://bigideasdb.com/review-site-apis) (secondary sources)

**G2 / Capterra**
- No maintained open-source scraper returning G2 review text was found: [2scraper/g2-scraper](https://github.com/2scraper/g2-scraper) (7 stars, MIT, pushed 2026-12-13) exports products, categories, rating scales and review **counts**, not review bodies; [omkarcloud/g2-scraper](https://github.com/omkarcloud/g2-scraper) (65 stars, no licence, pushed 2026-12-07) and [omkarcloud/capterra-scraper](https://github.com/omkarcloud/capterra-scraper) (4 stars) contain no detected source language and appear to front a hosted API (the Capterra repo describes access "via a simple REST API"; pricing not checked); older scrapers date from 2019–2023 — [GitHub search G2](https://github.com/search?q=g2+scraper&type=repositories), [GitHub search Capterra](https://github.com/search?q=capterra+scraper&type=repositories)
- [zen-studio-labs/g2-capterra-reviews-mcp](https://github.com/zen-studio-labs/g2-capterra-reviews-mcp) (0 stars, MIT, pushed 2026-11-03): hosted on Apify, covers G2, Capterra, TrustRadius, Gartner Peer Insights; "Pay per review" plus a start fee, billed to the user's Apify account; needs Apify sign-in — [README](https://github.com/zen-studio-labs/g2-capterra-reviews-mcp)
- Apify price points: all-in-one G2/Capterra/Trustpilot scraper "from $3.99 / 1,000 reviews"; another G2 & Capterra actor "from $10.00 / 1,000 results"; one actor warns that G2, TrustRadius and Capterra anti-bot protections can make runs return empty — [zen-studio actor](https://apify.com/zen-studio/software-review-scraper/api/cli), [taroyamada actor](https://apify.com/taroyamada/g2-capterra-review-intelligence?fpr=data), [georgy.malanichev actor](https://apify.com/georgy.malanichev/g2-trustpilot-review-aggregator.md)
- G2's API and Trustpilot's Business API are described as gated to commercial subscribers managing their own reviews; Capterra has "no public review API documented" — [bigideasdb review-site APIs](https://bigideasdb.com/review-site-apis), [netrows comparison](https://www.netrows.com/blog/best-customer-review-apis-2026) (secondary sources)
- Whinelist reads "25 G2 (1–3 star) reviews", 200 Google Play and 500 App Store reviews per product through Context.dev's parsers at 1 credit per app, with 1,000 free credits/month — [Whinelist README](https://github.com/kaamz07/Whinelist)

### Inferences
- For B2B SaaS complaints, the cheapest realistic route to G2/Capterra text is a pay-per-result Apify actor (order of $4–10 per 1,000 reviews) or Context.dev's free monthly credits; self-hosted scraping would need residential proxies and a headless browser and will break often.
- Low-star review mining on App Store / Google Play is a strong free substitute for Trustpilot/G2 when the target product has a mobile app; it yields verbatim complaints with ratings, dates and URLs.
- A cheap indirect route for Trustpilot/G2 is the agent's own web search (snippets) rather than scraping; this gives leads but not systematic coverage.

### Gaps
- No Bright Data per-1,000 pricing for review datasets was found; official Trustpilot/G2 API prices are not public.
- Did not verify whether `facundoolano/app-store-scraper` (no push since 2025-07) still returns reviews; `mcp-appstore` depends on it for iOS.
- Whether Google Play scrapers are throttled from data-centre IPs was not tested.

## 5. X/Twitter: realistic free options and risks

### Takeaway
There is no free official tier any more: X's API is pay-per-use (about $0.005 per post read), and every free alternative depends on logged-in cookies/accounts (ban and ToS risk) or on third-party mirrors with shallow search. X is the weakest free source for demand mining and should be a low-priority, optional lane.

### Cited Findings
- X API is pay-per-usage with prepaid credits and no subscriptions; post reads cost $0.005 per resource and user reads $0.010; pay-per-use is capped at 3 million post reads per month (Enterprise above that) — [X API pricing docs](https://docs.x.com/x-api/getting-started/pricing), [post cap doc](https://docs.x.com/x-api/fundamentals/post-cap.md)
- No free tier for new developers; legacy free users reportedly got a one-time $10 voucher when moved to pay-as-you-go — [postproxy.dev pricing summary](https://www.postproxy.dev/blog/x-api-pricing-2026/), [Open Terms Archive memo](https://opentermsarchive.org/en/memos/x-replaces-its-dollar200-entry-level-api-plan-with-a-pay-per-use-model/)
- The official bearer token covers "recent posts, about the last week" unless the project has full-archive access — [last30days CONFIGURATION.md](https://github.com/mvanhorn/last30days-skill/blob/HEAD/CONFIGURATION.md)

| Tool | Stars / licence / last push | How it authenticates | Notes |
|---|---|---|---|
| [vladkens/twscrape](https://github.com/vladkens/twscrape) | 3,081 / MIT / 2026-12-23 | Pool of X accounts via `auth_token` + `ct0` cookies; `pip install twscrape`; CLI `twscrape search "…" --limit=20` | Actively maintained. README: "X/Twitter's Terms of Service discourage using multiple accounts"; banned sessions return 403 and the account is deactivated |
| [d60/twikit](https://github.com/d60/twikit) | 4,811 / MIT / 2026-03-10 (stale, 9 mo) | Account login, no API key | A vendor blog reports the upstream release "broken since Mar 18, 2026" with a fork `twifork` maintained — [sorsa.io](https://api.sorsa.io/blog/snscrape-twint-twikit-alternative) (vendor source) |
| [jackwener/twitter-cli](https://github.com/jackwener/twitter-cli) | 3,117 / Apache-2.0 / 2026-12-20 | Browser cookies or `TWITTER_AUTH_TOKEN` + `TWITTER_CT0`; `uv tool install twitter-cli` | `twitter search "AI agent" -t Latest --max 50 --since 2026-01-01 -o results.json`; YAML/JSON output suits Codex shell use |
| [nirholas/XActions](https://github.com/nirholas/XActions) | 701 / Apache-2.0 / 2026-12-23 | `npx xactions login` unlocks search; profile/timeline reads without account | CLI + MCP server (~165–170 tools) with approval-gated writes; "no paid API" |
| [escape9th/x-post-reader](https://github.com/escape9th/x-post-reader) | 331 / MIT / 2026-10-18 | None: uses the FxEmbed/fxtwitter public mirror | Skill + MCP + CLI; reads tweets, replies, threads, timelines free. Own README: search is a "shallow index" that "often returns empty/404"; mirror limited to ~1,000 req/min |
| [EnesCinr/twitter-mcp](https://github.com/EnesCinr/twitter-mcp) | 413 / MIT / 2026-11-03 | Official X API keys | Post + search via the paid API |
| [adhikasp/mcp-twikit](https://github.com/adhikasp/mcp-twikit) | 237 / MIT / 2025-03-14 (stale, 21 mo) | twikit login | Stale, built on a library reported broken |
| [the-convocation/twitter-scraper](https://github.com/the-convocation/twitter-scraper) | 644 / MIT / 2026-04-01 | Account login for search | Node port of n0madic/twitter-scraper |
| [JustAnotherArchivist/snscrape](https://github.com/JustAnotherArchivist/snscrape) | 5,474 / GPL-3.0 / 2023-11-15 | — | Dead for X |
| [zedeus/nitter](https://github.com/zedeus/nitter) | 14,435 / AGPL-3.0 / 2026-10-09 | Needs real account sessions | README notice: "On 24 August 2026, cease and desist letters were sent by X Corp. demanding a permanent takedown of Nitter instances and the project's repository"; maintainer seeking legal help (2026-10-10) |

- `elizaOS/agent-twitter-client` did not appear in GitHub repository search by exact name on 2026-12-24 — [GitHub search](https://github.com/search?q=repo%3AelizaOS%2Fagent-twitter-client&type=repositories)
- last30days supports X through any of: official bearer token, a signed-in `grok` CLI, browser cookies (`AUTH_TOKEN` + `CT0`, "Bird CLI"), `XAI_API_KEY`, or `XQUIK_API_KEY`; it labels cookie-jar/Bird as free and the others as key-based — [last30days CONFIGURATION.md](https://github.com/mvanhorn/last30days-skill/blob/HEAD/CONFIGURATION.md)
- Browser-session tools read X through the user's own logged-in Chrome: OpenCLI `twitter search/timeline/thread…` and bb-browser `site twitter/search` — [OpenCLI README](https://github.com/jackwener/OpenCLI), [bb-browser README](https://github.com/epiral/bb-browser); Agent-Reach marks its twitter channel "experimental … may fail at any time" and login-required — [Agent-Reach README](https://github.com/Panniantong/Agent-Reach)

### Inferences
- X Corp sending cease-and-desist letters to Nitter in 2026 signals active enforcement; cookie-based scraping with a personal account risks suspension, so if X is used at all it should be with a throwaway account or the paid API under a spend cap.
- At $0.005 per post, a modest budget ($10–20/month = 2,000–4,000 posts) is enough for targeted phrase searches; this is the cleanest "paid supplement".
- X content tends to be less detailed than Reddit/HN/review text for pain-point evidence; deprioritising it costs little.

### Gaps
- No independent (non-vendor) confirmation of twikit's breakage or of current ban rates for cookie-based tools.
- X write/"link post" prices conflict across sources and are irrelevant here; the read prices should be re-checked on docs.x.com before budgeting.

## 6. YouTube comments/transcripts, Stack Exchange, Discourse and Discord

### Takeaway
All three have solid free paths: YouTube via `yt-dlp` / `youtube-comment-downloader` (no key) or the official Data API (10,000 units/day free), Stack Exchange via its official API (300 requests/day anonymous, 10,000 with a free key) with a maintained MCP, and Discourse via the official `@discourse/mcp` which works read-only against any public forum. Discord has no clean option.

### Cited Findings

**YouTube**
- [yt-dlp/yt-dlp](https://github.com/yt-dlp/yt-dlp): 217,817 stars, Unlicense, pushed 2026-12-22; last30days uses it for keyless YouTube search, transcripts and "YouTube comments … free and keyless, no API key" (top comments by likes) — [last30days CONFIGURATION.md](https://github.com/mvanhorn/last30days-skill/blob/HEAD/CONFIGURATION.md)
- [egbertbouman/youtube-comment-downloader](https://github.com/egbertbouman/youtube-comment-downloader): 1,295 stars, MIT, pushed 2026-10-15; `pip install youtube-comment-downloader`; `youtube-comment-downloader --url … --limit N --sort … --format jsonl|json|csv`; "without using the Youtube API" — [README](https://github.com/egbertbouman/youtube-comment-downloader)
- [jdepoix/youtube-transcript-api](https://github.com/jdepoix/youtube-transcript-api): 8,751 stars, MIT, pushed 2026-12-03 (Python transcripts library) — [GitHub](https://github.com/jdepoix/youtube-transcript-api)
- Transcript MCPs: [kimtaeyoon83/mcp-server-youtube-transcript](https://github.com/kimtaeyoon83/mcp-server-youtube-transcript) (621 stars, MIT, pushed 2026-12-17, npx; notes YouTube may block cloud/VPN IPs with HTTP 429 or empty transcripts, with an optional Apify fallback) and [jkawamoto/mcp-youtube-transcript](https://github.com/jkawamoto/mcp-youtube-transcript) (513 stars, MIT, pushed 2026-12-05; `uvx --from git+https://github.com/jkawamoto/mcp-youtube-transcript mcp-youtube-transcript`; built-in residential-proxy support "to prevent IP blocks"). Neither returns comments
- Comment-capable MCPs: [wynandw87/claude-code-youtube-mcp](https://github.com/wynandw87/claude-code-youtube-mcp) (23 stars, no licence, pushed 2026-12-08; clone + build; transcripts work keyless, `get_video_comments`/`search_videos` need a YouTube Data API key), [lee-s-dev/youtube-research-mcp](https://github.com/lee-s-dev/youtube-research-mcp) (10 stars, MIT, pushed 2026-05-19; `uvx`; transcripts and channel analysis keyless via yt-dlp, `get_video_comments` needs an API key, has `get_quota_usage`), [tubealfred/youtube-mcp](https://github.com/tubealfred/youtube-mcp) (14 stars, MIT; hosted `https://mcp.tubealfred.com/`, 34 tools incl. comments, 50 free credits/month, no YouTube key), [pauling-ai/youtube-mcp-server](https://github.com/pauling-ai/youtube-mcp-server) (47 stars, MIT; OAuth, aimed at managing your own channel)
- YouTube Data API v3 default quota is 10,000 units per day, resetting at midnight Pacific; `commentThreads.list` costs 1 unit; `search.list` is listed at 100 units in most versions of the cost table (one doc version describes a separate ~100-calls/day search bucket) — [Google quota cost table](https://developers.google.com/youtube/v3/determine_quota_cost), [Quota and compliance audits](https://developers.google.com/youtube/v3/guides/quota_and_compliance_audits?hl=en)

**Stack Overflow / Stack Exchange**
- [cyanheads/stackexchange-mcp-server](https://github.com/cyanheads/stackexchange-mcp-server): 2 stars, Apache-2.0, pushed 2026-12-21; npm `@cyanheads/stackexchange-mcp-server` (stdio) or hosted `https://stackexchange.caseyjhand.com/mcp`; tools `stackexchange_search_questions` (full-text, tag filters, score threshold, sort), `stackexchange_get_thread` (answers + comments), `stackexchange_get_post_revisions`, `stackexchange_get_tag_faq`, `stackexchange_get_top_answerers`, `stackexchange_get_user`, `stackexchange_list_sites`; works across all network sites; optional `STACKEXCHANGE_API_KEY` (paging past page 25 requires it); quota remaining surfaced on every response — [README](https://github.com/cyanheads/stackexchange-mcp-server)
- [gscalzo/stackoverflow-mcp](https://github.com/gscalzo/stackoverflow-mcp): 73 stars, no licence, pushed 2025-03-09 (stale, 21 mo); `npx -y @gscalzo/stackoverflow-mcp`; tools `search_by_error`, `search_by_tags`, `analyze_stack_trace` (debugging-oriented, not demand mining) — [README](https://github.com/gscalzo/stackoverflow-mcp)
- Stack Exchange API 2.3 allows about 300 requests/day per IP without a key and 10,000/day with a free app key from stackapps.com; responses carry a `backoff` field that must be honoured — [apis.io rate-limit summary](https://apis.io/rate-limits/stackexchange/stackexchange-rate-limits/); 300/day anonymous also stated in [needminer README](https://github.com/happysproutstore-lang/needminer)

**Discourse / Discord / forums**
- [discourse/discourse-mcp](https://github.com/discourse/discourse-mcp): 83 stars, MIT, pushed 2026-12-17, official; `npx -y @discourse/mcp@latest` (optionally `--site https://forum.example.com`); `discourse_select_site` picks any Discourse forum at runtime; read-only by default (write tools only with `--allow_writes` + auth); search, `discourse_filter_topics`, post/reply reads, `--default-search` prefix such as `tag:ai order:latest`; API keys only needed for private data or writes — [README](https://github.com/discourse/discourse-mcp)
- [Tyrrrz/DiscordChatExporter](https://github.com/Tyrrrz/DiscordChatExporter): 12,588 stars, MIT, pushed 2026-12-03, C#; exports chat logs to files — [GitHub](https://github.com/Tyrrrz/DiscordChatExporter)

### Inferences
- YouTube comments are best gathered with keyless `yt-dlp`/`youtube-comment-downloader` from a residential IP, falling back to the Data API key (1 unit per comment page, so 10,000 units/day is ample) when running from cloud IPs that YouTube blocks; reserve `search.list` (100 units) by finding videos through web search or yt-dlp instead.
- Stack Exchange is underused for demand signals: non-Stack-Overflow sites (Software Recommendations, Web Applications, Super User) contain literal "is there a tool that…" questions, and the API's tag/score filters make them cheap to mine.
- Discourse MCP makes product community forums (many SaaS vendors run Discourse) a free complaint/feature-request source; feature-request categories can be filtered by tag.
- Discord mining requires a bot invited to the server or a user token; no source reviewed here covers the policy implications, so treat it as out of scope for an automated pipeline.

### Gaps
- No MCP was found that returns YouTube comments without either an API key or a hosted paid service; the keyless route is CLI-only.
- Official Stack Exchange throttle documentation was not reachable; figures are from a third-party summary and a README.
- Discord ToS position on user-token exports was not researched.

## 7. Multi-platform aggregators and "give your agent internet access" toolkits

### Takeaway
Two very large projects already package most of this: `mvanhorn/last30days-skill` (a Codex-installable research skill with keyless Reddit, HN, YouTube and more) and `Panniantong/Agent-Reach` (a router that installs per-platform CLIs). `jackwener/OpenCLI` is the strongest browser-session option when a platform demands login. Smaller social-listening projects exist but are immature or wrap paid APIs.

### Cited Findings

| Repo | Stars / licence / last push | Install for Codex | Coverage relevant here | Keys / caveats |
|---|---|---|---|---|
| [mvanhorn/last30days-skill](https://github.com/mvanhorn/last30days-skill) | 87,096 / MIT / 2026-12-23 | `npx skills add mvanhorn/last30days-skill -g -a codex`; Python 3.12+; also an MCP bundle for Claude Desktop | "Reddit (with comments), Hacker News, Polymarket, and GitHub work immediately … Zero configuration"; YouTube + YouTube comments via `yt-dlp`; X, TikTok, Instagram, Bluesky, Threads, arXiv, Techmeme, Amazon reviews, LinkedIn as opt-ins | Reddit default is a "free keyless path" of unauthenticated reddit.com requests (site search, listing partials, shreddit) paced at 1 req/s to avoid 429 "on a typical home IP"; optional logged-in Reddit session with an explicit warning that it "may breach Reddit's terms"; ScrapeCreators key as backfill; X needs one of several credentials. Fixed 30-day window by design |
| [Panniantong/Agent-Reach](https://github.com/Panniantong/Agent-Reach) | 123,216 / MIT / 2026-12-22 | Tell the agent to follow `docs/install.md` from the repo (README warns the PyPI package named `agent-reach` is an unrelated project; install only from the GitHub release); remote MCP `https://agent-reach.ai/mcp/` also offered | Default channels: bilibili, v2ex, github, youtube (search, subtitles), web. Optional: **reddit (login required)**, xiaohongshu, linkedin. Experimental: twitter (login), facebook, instagram | Chinese-first project; Reddit and X both need the user's login; it orchestrates upstream tools such as OpenCLI, yt-dlp and Jina Reader. Sponsored by proxy/scraping vendors |
| [jackwener/OpenCLI](https://github.com/jackwener/OpenCLI) | 33,754 / Apache-2.0 / 2026-12-23 | `npm install -g @jackwener/opencli` + Chrome "Browser Bridge" extension; `npx skills add jackwener/opencli`; Codex plugin: `codex plugin marketplace add jackwener/OpenCLI` then `codex plugin add opencli@opencli` | 170+ site adapters incl. `reddit` (hot, search, subreddit, read, user-posts/comments), `hackernews` (top/ask/show/search), `twitter` (search, timeline, thread), `youtube` (search, transcript, comments), `stackoverflow` (search, read, tag), `producthunt`, `amazon`, `upwork`, `google` (trends, search) | Runs through the user's logged-in Chrome, so it needs a desktop browser session (not suitable for headless cloud Codex); automation of logged-in accounts carries account/ToS risk |
| [epiral/bb-browser](https://github.com/epiral/bb-browser) | 6,260 / MIT / 2026-05-29 (7 mo) | `npm install -g bb-browser`; MCP `npx -y bb-browser --mcp` | 36 platforms / 103 commands: Twitter/X, Reddit, YouTube (transcript, comments), StackOverflow, HackerNews, GitHub | Same logged-in-browser model as OpenCLI; less active |
| [runesleo/x-reader](https://github.com/runesleo/x-reader) | 1,043 / MIT / 2026-12-23 | Skill + CLI + MCP (started with `uvx`) | Reads individual URLs: X posts (oEmbed → FxTwitter → Jina), YouTube (yt-dlp), web, podcasts | A reader, not a search tool |
| [Battam1111/omniseek](https://github.com/Battam1111/omniseek) | 104 / Apache-2.0 / 2026-12-07 | Local MCP for Claude Code, Cursor, Codex | "parts of the internet web search doesn't reach"; login-walled sites off by default | Young |
| [uncoalesced/agent-wire](https://github.com/uncoalesced/agent-wire) | 6 / MIT / 2026-12-14 | `uvx agent-wire-cli install --client codex` (writes `[mcp_servers.agent_wire]` to `~/.codex/config.toml`) | 31 channels incl. Reddit, X, HN, Stack Overflow, YouTube; four-stage fetch waterfall (site API → browser-grade TLS → mirrors/Wayback → local headless browser); `wire_cite` verifies cited links | Self-described "young"; very low adoption |
| [claude-world/trend-pulse](https://github.com/claude-world/trend-pulse) | 72 / MIT / 2026-12-01 | `uvx --from "trend-pulse[mcp]" trend-pulse-server` | 37 trending sources (Google Trends RSS, HN, Product Hunt Atom, Stack Overflow hot, Indie Hackers…) | Trending lists, not complaint search; its Reddit source is "Official RSS feed", which Reddit has ended |
| [Paul-Taiwo/openlisten](https://github.com/Paul-Taiwo/openlisten) | 4 / MIT / 2026-12-09 | Docker Compose app with built-in MCP server | X (official API with monthly spend cap, default $10), HN, GitHub, Bluesky, RSS, Lobsters, Reddit (own OAuth app) | Brand-monitoring oriented; Reddit lane needs credentials |
| [ScrapeAtlas/social-media-agent-skills](https://github.com/ScrapeAtlas/social-media-agent-skills) | 127 / MIT / 2026-12-05 | `npx skills add ScrapeAtlas/social-media-agent-skills` | Skills: `comment-mining`, `reddit-research`, `social-listening-brief`, `product-demand-research` (Reddit + Amazon/Etsy/TikTok Shop reviews) | Skills are MIT but data comes from the vendor's API ("start with free credits") |

- ScrapeCreators (used by last30days as paid backfill): free tier reported as 100 credits; paid credits reported at $47 for 25,000 and $497 for 500,000; Reddit search endpoint `GET https://api.scrapecreators.com/v1/reddit/search` with `x-api-key` — [ScrapeCreators site](https://scrapecreators.com/), [aisotools pricing page](https://aisotools.com/pricing/scrape-creators); contradicted on the free allowance by [last30days CONFIGURATION.md](https://github.com/mvanhorn/last30days-skill/blob/HEAD/CONFIGURATION.md), which says its GitHub-signup flow grants "10,000 free calls"
- Apify lists a Reddit keyword-search actor at "$0.14/1K" results — [Apify actor](https://apify.com/getanyapi/reddit-search-scraper)

### Inferences
- last30days is the fastest way to get a working multi-source "what are people saying" lane inside Codex, but its 30-day window and report-style output make it a discovery tool, not the structured evidence store the user's pipeline needs; it is best used alongside dedicated MCP/CLI collectors that write raw JSON.
- last30days' keyless Reddit path relies on unauthenticated reddit.com endpoints from a home IP; given Reddit's 2026 direction it is the component most likely to degrade, and it will probably not work from data-centre IPs.
- OpenCLI is the practical fallback for login-walled sources on the user's own desktop; because Codex cloud has no logged-in Chrome, it only fits a local Codex CLI setup.
- The very high star counts of Agent-Reach and last30days show these are the community defaults, but Agent-Reach's strengths are Chinese platforms; for English-market demand mining its unique value over last30days + OpenCLI is small.

### Gaps
- The 100-credit vs 10,000-call ScrapeCreators free allowance conflict is unresolved (may be a partner-specific grant).
- Did not inspect Agent-Reach's `docs/install.md` to confirm which upstream tool backs its Reddit channel.
- No evaluation of output quality for any aggregator was possible (read-only research).

## 8. Evidence quality: do the top picks return comment bodies, scores, permalinks, and time/subreddit filters?

### Takeaway
HN, Stack Exchange and App Store/Play tools return full bodies with scores/ratings, dates and URLs, so they are evidence-grade. On Reddit there is a trade-off: credentialed servers give live scores and full filtering, while the keyless Arctic Shift path gives bodies and IDs but lagging scores and no global search.

### Cited Findings
- `reddit-mcp-buddy`: `search_reddit` filters by subreddit, author, time and flair with sort options; `get_post_details` returns the post plus comments (default 5 top-level threads × 3 levels, raisable to 20 threads / depth 10 / 500 comments), truncating comment bodies at 500 chars by default (up to 10,000); states "Reddit's data and nothing else. No sentiment scores or other invented metrics" — [README](https://github.com/karanb192/reddit-mcp-buddy)
- `jordanburke/reddit-mcp-server` keyless: `search_reddit` for posts requires `subreddit`; `browse_subreddit`/`get_top_posts` ignore sort and `time_filter` (newest only); `get_post_comments` "Recent comments may be missing; no sort"; "scores and comment counts lag, and are often 0 or 1 on recent posts", and every archive result is labelled as such — [README](https://github.com/jordanburke/reddit-mcp-server)
- Arctic Shift direct API: `after`/`before` date filters, `subreddit`, `author`, selectable `fields`, comment `body` keyword search scoped to a subreddit/author/post — [API README](https://github.com/ArthurHeitmann/arctic_shift/blob/master/api/README.md)
- `pullpush-mcp`: comment search returns hits filterable by subreddit, author, `after`/`before` (epoch or `30d`/`1y`), sortable by `score` or `created_utc`; submissions filterable by `score` and `num_comments` thresholds — [README](https://github.com/jacklenzotti/pullpush-mcp)
- `dialog-tools/reddit-research-mcp`: "Every finding links back to real Reddit posts and comments with upvote counts, awards, and direct URLs" — [README](https://github.com/dialog-tools/reddit-research-mcp)
- `cyanheads/hn-mcp-server`: comment hits carry `parentId`, `storyUrl`, full body (`view: "full"`), highlight of matched terms; `dateRange`, author, `storyId` filters; note `minPoints` cannot be combined with comments because "comments and jobs carry no points" — [README](https://github.com/cyanheads/hn-mcp-server)
- `devrelopers/hackernews-mcp`: every item carries a derived `hn_url` and ISO timestamps — [README](https://github.com/devrelopers/hackernews-mcp)
- `mcp-appstore` `fetch_reviews`: raw reviews with per-review `url`, sort newest/rating/helpfulness, country and language filters, Android developer responses — [README](https://github.com/appreply-co/mcp-appstore)
- `cyanheads/stackexchange-mcp-server`: search returns question IDs, scores, answer counts, tags, excerpts; `get_thread` pages through answers and comments — [README](https://github.com/cyanheads/stackexchange-mcp-server)
- `youtube-comment-downloader` outputs line-delimited JSON per comment with `--sort` and `--limit` — [README](https://github.com/egbertbouman/youtube-comment-downloader)

### Inferences
- HN comments have no public score, so HN evidence must be weighted by story points and reply counts rather than comment upvotes.
- For Reddit evidence that needs trustworthy upvote counts (to rank pain intensity), the keyless archive path is insufficient on recent posts; either wait a few weeks before scoring, use an existing OAuth credential until March 2027, or pay for a live-data API.
- A normalised evidence record (platform, permalink, author, created_at, body, score/rating, matched phrase) is achievable from every recommended tool except X mirrors and Trustpilot/G2 without paid services.

### Gaps
- Exact JSON field names for Reddit MCP outputs (e.g. whether `permalink` is always present in keyless mode) were not confirmed because nothing was executed.

## 9. Per-platform recommendation (best free pick, fallback, paid supplement)

### Takeaway
Wire HN, App Store/Google Play, Stack Exchange, YouTube and Discourse first (all free, keyless or free-key, npx/uvx-ready); treat Reddit as "free via archive, with an expiry risk"; treat X, Trustpilot, G2 and Capterra as paid or best-effort supplements.

### Cited Findings

| Platform | Best free pick (Codex-ready) | Fallback | Paid supplement (rough price) |
|---|---|---|---|
| Reddit | [jordanburke/reddit-mcp-server](https://github.com/jordanburke/reddit-mcp-server) keyless mode: `codex mcp add reddit -- npx reddit-mcp-server` (Arctic Shift; add OAuth creds if the user already owns an approved app) | Direct [Arctic Shift API](https://github.com/ArthurHeitmann/arctic_shift/blob/master/api/README.md) via curl for subreddit-scoped keyword search + [pullpush-mcp](https://github.com/jacklenzotti/pullpush-mcp) (`npx -y pullpush-mcp`) for site-wide phrase search when up; hosted [dialog-tools](https://github.com/dialog-tools/reddit-research-mcp) for semantic subreddit discovery; [OpenCLI](https://github.com/jackwener/OpenCLI) `reddit search` on a local logged-in browser | ScrapeCreators (reported $47 per 25,000 credits — [pricing](https://aisotools.com/pricing/scrape-creators)); Apify Reddit search actors (listed from $0.14 per 1,000 results — [Apify](https://apify.com/getanyapi/reddit-search-scraper)); [redditapis.com MCP](https://github.com/redditapis/redditapis-mcp) |
| Hacker News | [cyanheads/hn-mcp-server](https://github.com/cyanheads/hn-mcp-server): `codex mcp add hn -- npx -y @cyanheads/hn-mcp-server` | [iannuttall/hn-get](https://github.com/iannuttall/hn-get) CLI/MCP (`npx -y hn-get mcp`), [tomwojcik/news-ycombinator-mcp](https://github.com/tomwojcik/news-ycombinator-mcp) (`uvx hn-mcp`), or raw [Algolia API](https://hn.algolia.com/api) | Not needed |
| App Store / Google Play | [appreply-co/mcp-appstore](https://github.com/appreply-co/mcp-appstore) (clone + `node server.js`) | Libraries [facundoolano/google-play-scraper](https://github.com/facundoolano/google-play-scraper), [JoMingyu/google-play-scraper](https://github.com/JoMingyu/google-play-scraper); Apple reviews RSS feed (about 500 newest reviews per app per country — [Apify doc](https://apify.com/bovi/appstore-reviews.md)); [needminer](https://github.com/happysproutstore-lang/needminer) CLI | Apify app-review actors (one listed at "$0.50/1K Reviews" — [Apify](https://apify.com/slanlabs/app-store-reviews)) |
| Trustpilot | None reliable; [irfanalidv/trustpilot_scraper](https://github.com/irfanalidv/trustpilot_scraper) only where not 403-blocked | Hosted [reviewcensus-mcp](https://github.com/eduair94/reviewcensus-mcp) free allowance (100 questions/day without key) | Apify all-in-one review scraper from $3.99 per 1,000 reviews ([Apify](https://apify.com/zen-studio/software-review-scraper/api/cli)); official API only as a Premium/Enterprise add-on ([dataimpulse](https://dataimpulse.com/blog/trustpilot-api/)) |
| G2 / Capterra | None open-source; [Whinelist](https://github.com/kaamz07/Whinelist) via Context.dev free credits (1,000/month) | Agent web search snippets | [zen-studio-labs/g2-capterra-reviews-mcp](https://github.com/zen-studio-labs/g2-capterra-reviews-mcp) (Apify, pay per review; actors from $3.99–$10 per 1,000 — [Apify](https://apify.com/taroyamada/g2-capterra-review-intelligence?fpr=data)) |
| X / Twitter | [escape9th/x-post-reader](https://github.com/escape9th/x-post-reader) for reading known posts/replies (search unreliable) | Cookie-based [twscrape](https://github.com/vladkens/twscrape) or [twitter-cli](https://github.com/jackwener/twitter-cli) with a throwaway account; [OpenCLI](https://github.com/jackwener/OpenCLI) `twitter search` | Official X API pay-per-use, $0.005 per post read ([docs.x.com](https://docs.x.com/x-api/getting-started/pricing)) |
| YouTube | `yt-dlp` + [youtube-comment-downloader](https://github.com/egbertbouman/youtube-comment-downloader) from the shell; transcripts via [jkawamoto/mcp-youtube-transcript](https://github.com/jkawamoto/mcp-youtube-transcript) or [kimtaeyoon83](https://github.com/kimtaeyoon83/mcp-server-youtube-transcript) | Free YouTube Data API key (10,000 units/day — [Google](https://developers.google.com/youtube/v3/determine_quota_cost)) with [lee-s-dev/youtube-research-mcp](https://github.com/lee-s-dev/youtube-research-mcp) | Hosted [TubeAlfred](https://github.com/tubealfred/youtube-mcp) (50 free credits/month, then paid) |
| Stack Exchange | [cyanheads/stackexchange-mcp-server](https://github.com/cyanheads/stackexchange-mcp-server): `npx -y @cyanheads/stackexchange-mcp-server` with a free API key | Raw API 2.3 (300/day anonymous — [needminer README](https://github.com/happysproutstore-lang/needminer)) | Not needed |
| Discourse forums | [discourse/discourse-mcp](https://github.com/discourse/discourse-mcp): `npx -y @discourse/mcp@latest` | Forum `.json` endpoints via curl | Not needed |
| Discord | No recommended automated path | [DiscordChatExporter](https://github.com/Tyrrrz/DiscordChatExporter) for servers the user legitimately belongs to | — |
| Multi-source discovery | [mvanhorn/last30days-skill](https://github.com/mvanhorn/last30days-skill): `npx skills add mvanhorn/last30days-skill -g -a codex` | [OpenCLI](https://github.com/jackwener/OpenCLI) on a local machine with logged-in Chrome | ScrapeCreators key as last30days backfill |

### Inferences
- A sensible build order for the user's system: (1) HN + Stack Exchange + App Store/Play + Discourse MCPs (zero cost, stable official/keyless endpoints); (2) Reddit through Arctic Shift with local persistence, plus web-search-driven thread discovery; (3) YouTube comments via CLI; (4) optional paid lanes with small caps: X API, Apify for G2/Capterra/Trustpilot, ScrapeCreators for live Reddit.
- Reddit remains the richest demand-signal source but is now the highest-risk dependency; the design should assume the free Reddit lane may stop receiving fresh data around March 2027 and keep the phrase-matching/scoring layer source-agnostic.
- Reusable assets worth lifting rather than rebuilding: needminer's rule-based wish/pay phrase classifier, dsh-reddit-research's pain scorecard weights, AdvancingTitans/pain-miner's `SKILL.md` workflow and `source_health` reporting, Whinelist's six-theme taxonomy (which maps almost one-to-one onto the user's keyword table).

### Gaps
- No tool was executed, so actual reachability from the user's Codex environment (especially cloud IP blocks by Reddit, YouTube, Google Play) is untested and should be the first validation step.
- Prices for paid supplements come mostly from vendor or reseller pages and should be re-checked at purchase time.
- Product Hunt, Indie Hackers, Amazon, TikTok, Etsy, Gumroad, Upwork and Google Trends were outside this note's scope (other researchers cover them), although OpenCLI and last30days touch several of them.
