# Tech-Trend and Commercial-Product-Landscape Data Sources: open-source MCP servers, CLIs and free APIs usable from OpenAI Codex CLI (state as of 2026-12-24)

Method note for the report writer: repo stars / SPDX license / last-push dates were pulled from the GitHub repository-search API on 2026-12-24; tool lists and install commands were read from each repo's README on the default branch. Nothing was cloned, installed or executed (read-only constraint), so "exists and is documented" is verified but "runs correctly" is NOT. "STALE" = no push in 9+ months (before ~2026-03-24). Hosts such as producthunt.com, ossinsight.io, trustmrr.com and huggingface.co were blocked from this sandbox, so facts about them come from web-search summaries and third-party READMEs, and are marked where secondary.

## 1. Cross-cutting: how do these tools plug into Codex CLI, and which 2026 ecosystem changes invalidate older advice?

### Takeaway
Codex takes both stdio servers (`codex mcp add <name> -- npx|uvx ...`) and remote Streamable-HTTP servers (`codex mcp add <name> --url <url>` with optional `--bearer-token-env-var` or `codex mcp login`), so nearly everything below is directly connectable. Four 2026 changes matter: OSS Insight shut down (Dec 4, 2026), GitHub locked the stargazer list but shipped a star-history endpoint (Sep 4, 2026), Product Hunt launched an official remote MCP (Nov 2026), and Papers with Code was revived by Hugging Face with a no-auth hosted MCP.

### Cited Findings
- Codex config lives in `~/.codex/config.toml` under `[mcp_servers.<name>]`; remote servers need only `url = "..."` plus optional `bearer_token_env_var`; CLI form is `codex mcp add github --url https://api.githubcopilot.com/mcp/ --bearer-token-env-var GITHUB_PAT_TOKEN`; stdio form uses `command`/`args`/`env` — [github-mcp-server install-codex.md](https://github.com/github/github-mcp-server/blob/main/docs/installation-guides/install-codex.md)
- OpenAI's MCP docs list `url` as the one required field for streamable-HTTP servers; bearer token and OAuth (`codex mcp login <server>`) are both supported; project-scoped `.codex/config.toml` is honoured for trusted projects — [OpenAI Codex MCP docs](https://developers.openai.com/codex/mcp)
- Stdio example published by a server author: `codex mcp add arxiv -- uvx arxiv-mcp-server` — [blazickjp/arxiv-mcp-server](https://github.com/blazickjp/arxiv-mcp-server)
- No-auth remote example published by a server author: `codex mcp add paperswithcode --url https://paperswithcode.co/mcp` — [huggingface/pwc-cli](https://github.com/huggingface/pwc-cli)
- `openai/codex`: 139,797 stars, Apache-2.0, pushed 2026-12-24 — [openai/codex](https://github.com/openai/codex)
- **OSS Insight is dead as a live source**: "OSSInsight shut down on December 4, 2026. The site is a read-only archive, the public API has stopped"; data up to 2026-11-30 is downloadable from Hugging Face datasets (`ossinsight/github-events`, `github-repos`, `ossinsight-aggregates`, `github-users`); repo archived — [pingcap/ossinsight README](https://github.com/pingcap/ossinsight). Public API now returns 410 Gone, and the announcement points to GH Archive as the surviving raw source — [OSSInsight shutdown announcement](https://ossinsight.io/blog/ossinsight-is-shutting-down) (via search summary; host blocked from sandbox)
- **GitHub stargazer lockdown + replacement**: in mid-2026 GitHub restricted stargazer listing (REST and GraphQL `Repository.stargazers`) to repo admins/collaborators ([changelog 2026-06-30](https://github.blog/changelog/2026-06-30-upcoming-access-restrictions-to-public-api-endpoints-and-ui-views/)); on 2026-09-04 it shipped `GET /repos/{owner}/{repo}/stargazers/history` returning weekly buckets with per-day counts, ≤~33 requests for any repo, usable without a PAT — [emanuelef/daily-stars-explorer README](https://github.com/emanuelef/daily-stars-explorer); [GitHub changelog 2026-09-04](https://github.blog/changelog/2026-09-04-new-api-endpoint-provides-privacy-safe-star-history-data); a companion `/stargazers/count` endpoint is also described — [star-history blog](https://www.star-history.com/blog/new-github-star-history-api)
- **Product Hunt official MCP**: Streamable HTTP at `https://mcp.producthunt.com/mcp`, OAuth with PKCE (no API key), covers product search, reviews, leaderboards and launch drafting — [adi-family/mp-producthunt README](https://github.com/adi-family/mp-producthunt); [Product Hunt MCP install page](https://www.producthunt.com/mcp/install); launch dated ~Nov 9-10, 2026 by secondary coverage — [aitoolly](https://aitoolly.com/ai-news/article/2026-11-10-product-hunt-launches-official-model-context-protocol-server-to-integrate-discovery-and-launching-in)
- **Papers with Code**: Meta retired the site in July 2025 (302 redirect to HF Trending Papers; `paperswithcode.com/api/v1` stopped) — [Codesota shutdown record](https://www.codesota.com/papers-with-code/shutdown); Hugging Face now publishes `huggingface/pwc-cli` (230 stars, no SPDX license detected, pushed 2026-12-18): CLI + Skill + hosted anonymous read-only MCP at `https://paperswithcode.co/mcp` — [huggingface/pwc-cli](https://github.com/huggingface/pwc-cli)
- Registries for discovery: `modelcontextprotocol/servers` (93,132 stars), `punkpeye/awesome-mcp-servers` (99,529 stars, MIT) — [modelcontextprotocol/servers](https://github.com/modelcontextprotocol/servers); [punkpeye/awesome-mcp-servers](https://github.com/punkpeye/awesome-mcp-servers)
- Multi-source aggregators worth reusing rather than rebuilding:

| Repo | Stars / License / Last push | Run | What it covers | Auth | Caveats |
|---|---|---|---|---|---|
| [mnemox-ai/idea-reality-mcp](https://github.com/mnemox-ai/idea-reality-mcp) | 840 / MIT / 2026-09-18 | `uvx idea-reality-mcp` (stdio) | One tool `idea_check`: `quick` = GitHub + HN; `deep` adds npm, PyPI, Stack Overflow; returns 0-100 "reality score", top competitors, trend direction | none; optional `GITHUB_TOKEN` for rate limits | Product Hunt source removed 2026-07-17 because the PH API has no text search on posts |
| [claude-world/trend-pulse](https://github.com/claude-world/trend-pulse) | 72 / MIT / 2026-12-01 | `uvx --from "trend-pulse[mcp]" trend-pulse-server`; CLI `uvx trend-pulse trending` | 20 zero-auth built-ins incl. Hacker News (Firebase+Algolia), GitHub Trending page, PyPI (pypistats), npm downloads, Docker Hub, Stack Overflow, arXiv, Product Hunt (official Atom feed); plugin for Indie Hackers homepage posts | none | PH scores are rank-based only (feed has no vote counts); several plugin sources "return nothing" (login walls) |

### Inferences
- Any tutorial or MCP that depends on `api.ossinsight.io` (e.g. `damonxue/mcp-ossinsight`, 14 stars, last push 2025-05-14) is now non-functional; star-growth analysis should move to the native GitHub star-history endpoint.
- Tools that reconstruct star history by paging stargazers (older star-history forks, hourly-star tools) are broken for third-party repos; only tools updated after Sep 2026 work.
- For Codex, remote no-auth HTTP servers (DeepWiki, paperswithcode.co, HF anonymous) are the lowest-friction additions: one `codex mcp add --url` line, no runtime.

### Gaps
- The exact official Codex TOML reference page was not fetched; a Mintlify mirror shows a different `transport = {...}` table shape. The `url`-under-`[mcp_servers.x]` form is what OpenAI's docs and GitHub's guide show, but confirm against the installed Codex version.
- Product Hunt's own MCP documentation could not be fetched (host blocked); tool names, rate limits and exactly which data is available without sign-in are known only via the third-party README above.

## 2. GitHub: official MCP vs `gh`, Trending, star growth, license detection, repo-understanding tools

### Takeaway
Use `gh api` / the official GitHub MCP for search, metadata, license and releases; get Trending from a static JSON mirror (no API exists); get star velocity from the new native `stargazers/history` endpoint; study a competitor's implementation with DeepWiki MCP (free, no auth) plus repomix/gitingest. OSS Insight is gone.

### Cited Findings
- Core inventory:

| Repo | Stars / License / Last push | Runtime + run command | Tools / capability | Auth | Caveats |
|---|---|---|---|---|---|
| [github/github-mcp-server](https://github.com/github/github-mcp-server) | 35,507 / MIT / 2026-12-24 | Remote: `https://api.githubcopilot.com/mcp/` (Streamable HTTP). Local: `docker run -i --rm -e GITHUB_PERSONAL_ACCESS_TOKEN ghcr.io/github/github-mcp-server` or Go binary `github-mcp-server stdio` | Default toolsets: `context, repos, issues, pull_requests, users`. Others: `actions, code_security, dependabot, discussions, gists, git, labels, notifications, orgs, projects, secret_protection, security_advisories, stargazers`, etc. Relevant tools: `search_repositories`, `search_code`, `search_commits`, `search_issues`, `get_file_contents`, `get_repository_tree`, `list_commits`, `list_releases`, `get_latest_release`. Flags: `--toolsets`, `--tools`, `--read-only`. Bundled skills incl. `repository-discovery`, `repository-health-review`, `codebase-exploration` (`--features=skills`) | Remote: PAT via bearer header (Codex) or OAuth; local: OAuth on first use or `GITHUB_PERSONAL_ACCESS_TOKEN` | `stargazers` toolset only lists/sets *your* stars (`list_starred_repositories`, `star_repository`, `unstar_repository`) — no star-history or Trending tool |
| [isboyjc/github-trending-api](https://github.com/isboyjc/github-trending-api) | 33 / MIT / 2026-12-23 | No install: `curl https://raw.githubusercontent.com/isboyjc/github-trending-api/main/data/{daily,weekly,monthly}/{all,python,...}.json` (also `.xml` RSS, jsDelivr CDN) | GitHub Trending page scraped by GitHub Actions into static JSON (title, url, description, language, stars, forks, ...) | none | Third-party mirror; verified live in this session: `daily/all.json` had `pubDate` Wed, 23 Dec 2026 |
| [hetaoBackend/mcp-github-trending](https://github.com/hetaoBackend/mcp-github-trending) | 62 / MIT / 2026-03-18 (STALE) | Python 3.12, `pip install mcp-github-trending` | `get_github_trending_repositories(language, since, spoken_language)`, `get_github_trending_developers` → returns `stars`, `forks`, `current_period_stars` | none | Scrapes github.com/trending; borderline stale |
| [NiklasTiede/Github-Trending-API](https://github.com/NiklasTiede/Github-Trending-API) | 66 / MIT / 2026-10-24 | Self-host Docker (`docker run -p 5000:5000 github-trending-api`) | REST API for trending repos/developers | none | "There is currently no hosted public instance" |
| [huchenme/github-trending-api](https://github.com/huchenme/github-trending-api) | 841 / MIT / 2023-01-06 (STALE) | — | The old "missing API" | — | Dead; listed only so it is not picked by mistake |
| [emanuelef/daily-stars-explorer](https://github.com/emanuelef/daily-stars-explorer) | 417 / MIT / 2026-11-20 | Docker self-host or hosted demo | Daily star history + commits/PRs/issues/forks timelines + HN/Reddit/YouTube mentions around spikes | none for stars (uses new endpoint); PAT for other timelines | Hourly stars permanently unavailable after 2026 API change |
| [star-history/star-history](https://github.com/star-history/star-history) | 9,900 / MIT / 2026-12-20 | Web + `api.star-history.com/chart?repos=...` image endpoint | Star-history charts/badges | none/sealed token for embeds | Chart images, not a data API |
| [ClickHouse/github-explorer](https://github.com/ClickHouse/github-explorer) | 183 / no license / 2026-08-16 | SQL against free ClickHouse Playground (`play.clickhouse.com/play?user=play`), `github_events` table | Arbitrary SQL over GH Archive events since 2011 (e.g. count `WatchEvent` per repo per week) | none | See Gaps re: reported under-counting of non-push events in recent data |
| [igrigorik/gharchive.org](https://github.com/igrigorik/gharchive.org) | 3,120 / MIT (code), CC-BY-4.0 (site) / 2025-05-25 | Hourly JSON dumps at gharchive.org; BigQuery public dataset | Raw public GitHub timeline | none (BigQuery free tier applies) | Repo push date is for site code only, not the dataset |
| [google/deps.dev](https://github.com/google/deps.dev) | 473 / Apache-2.0 / 2026-12-15 | "Resources for the deps.dev API" (HTTP/gRPC) | Package versions, dependency graphs, licenses, advisories across ecosystems | — | — |
| [ecosyste-ms/packages](https://github.com/ecosyste-ms/packages) | 119 / AGPL-3.0 / 2026-12-23 | Open REST API (`packages.ecosyste.ms`, `repos.ecosyste.ms`) | Package/version/dependency metadata, dependents, download counts across registries | Mostly public | Data CC-BY-SA; rate limit figures conflict: pricing page lists 300 req/h free pool, 1,000 req/h with key, 5,000 req/h higher tier, while repos API docs still say 5,000 req/h per IP — [ecosyste.ms pricing](https://ecosyste.ms/pricing); [ecosyste.ms API](https://ecosyste.ms/api) |
| [librariesio/libraries.io](https://github.com/librariesio/libraries.io) | 1,164 / AGPL-3.0 / 2026-12-16 | REST API with free key | Package search, SourceRank, dependents | free key | — |

- License detection:

| Tool | Stars / License / Last push | Use |
|---|---|---|
| GitHub search API `license.spdx_id` field | — | Returned inline by `gh api -X GET search/repositories -f q='repo:owner/name'`; used for every row in this document; returns `NOASSERTION` for non-standard texts (e.g. `modelcontextprotocol/servers`, `aboutcode-org/scancode-toolkit`) and null when no LICENSE file exists — verified in this session against [github/github-mcp-server](https://github.com/github/github-mcp-server) etc. |
| [licensee/licensee](https://github.com/licensee/licensee) | 925 / MIT / 2026-12-22 | Ruby gem & CLI; "detect a project's open source license (SPDX) from LICENSE files, package manifests, and README" — the engine behind GitHub's own detection |
| [aboutcode-org/scancode-toolkit](https://github.com/aboutcode-org/scancode-toolkit) | 2,710 / NOASSERTION (mixed) / 2026-12-23 | Deep per-file license/copyright/dependency scan — for due diligence before forking a codebase commercially |

- Repo-understanding tools (for studying technical implementation):

| Repo | Stars / License / Last push | Run | Notes |
|---|---|---|---|
| DeepWiki MCP (official, Cognition) | hosted service | `codex mcp add deepwiki --url https://mcp.deepwiki.com/mcp` | Free, remote, no auth, public GitHub repos only; tools `read_wiki_structure`, `read_wiki_contents`, `ask_question` — [Devin docs](https://docs.devin.ai/work-with-devin/deepwiki-mcp); [Cognition blog](https://cognition.ai/blog/deepwiki-mcp-server) |
| [regenrek/deepwiki-mcp](https://github.com/regenrek/deepwiki-mcp) | 1,397 / MIT / 2026-11-22 | `npx -y mcp-deepwiki@latest` | Unofficial; README says "Maintenance has ended" and tells users to migrate to the official DeepWiki MCP — do not adopt |
| [AsyncFuncAI/deepwiki-open](https://github.com/AsyncFuncAI/deepwiki-open) | 18,650 / MIT / 2026-12-18 | Self-host | Open-source DeepWiki-style wiki generator (GitHub/GitLab/Bitbucket) if hosted DeepWiki is unavailable or repo is private |
| [yamadashy/repomix](https://github.com/yamadashy/repomix) | 30,089 / MIT / 2026-12-23 | `npx repomix --remote owner/repo [--compress]`; Docker `ghcr.io/yamadashy/repomix` | Packs a whole repo into one AI-friendly file; plain shell, ideal for Codex |
| [coderamp-labs/gitingest](https://github.com/coderamp-labs/gitingest) | 16,401 / MIT / 2026-12-23 | `pip install gitingest` / pipx; or replace `hub`→`ingest` in a GitHub URL | Prompt-friendly digest + token count; PAT only for private repos |
| [idosal/git-mcp](https://github.com/idosal/git-mcp) | 8,580 / Apache-2.0 / 2026-05-08 | Remote `https://gitmcp.io/{owner}/{repo}` or generic `https://gitmcp.io/docs` | Free, no auth, "doesn't collect personal information or store queries"; doc fetch + code search per repo. No push in ~7.5 months — watch for staleness |
| [upstash/context7](https://github.com/upstash/context7) | 66,877 / MIT / 2026-12-23 | Remote `https://mcp.context7.com/mcp`; tools `resolve-library-id`, `query-docs` | Up-to-date *library docs*, not competitor analysis; free API key recommended for higher rate limits |

- Rate limits: unauthenticated GitHub REST allows 60 requests/hour, a PAT raises that to 5,000/hour — [emanuelef/daily-stars-explorer README](https://github.com/emanuelef/daily-stars-explorer)

### Inferences
- `gh` CLI beats the MCP for this workflow's read paths: one shell call returns stars, SPDX license, `pushed_at`, `archived` for many repos at once (multiple `repo:` qualifiers OR'ed in one search query worked in this session), costs zero context for tool schemas, and Codex already runs shell. Add the official MCP only when you want Codex to chain code search / file reads / release listing without composing API paths, and run it `--read-only` with `--toolsets repos` (or `default,stargazers`).
- "Commercialization room" check for an OSS project can be done entirely free: license via search API → activity via `pushed_at`/commits/releases → momentum via `stargazers/history` → ecosystem pull via npm/PyPI downloads (section 9) and ecosyste.ms dependents → architecture via DeepWiki `ask_question` or `repomix --remote`.
- Trending-by-velocity can be self-computed: search API `created:>YYYY-MM-DD sort:stars` for new breakouts plus `stargazers/history` deltas for a watchlist; the isboyjc static JSON gives GitHub's own Trending list for free.
- No high-star, actively maintained "GitHub Trending MCP" exists (best is 62 stars and borderline stale); a curl to the static JSON mirror is more reliable than any of them.

### Gaps
- GitHub search API rate limits (commonly cited as 30 req/min authenticated, 10 unauthenticated) and the `GET /repos/{owner}/{repo}/license` endpoint were not re-verified against docs.github.com in this session.
- A search summary of ClickHouse's "Everything You Always Wanted To Know About GitHub" page claimed that since mid-2025 the GH Archive feed "reports almost only PushEvent", which would undercount stars/forks in recent data. This could not be confirmed from a primary source (the repo README does not mention it); treat GH Archive/ClickHouse star counts for 2025-2026 as suspect until tested.
- Whether `repomix` still ships a built-in MCP mode was not confirmed in the README excerpt read; the CLI `--remote` mode is confirmed.
- deps.dev's "free, no key" status and libraries.io's 60 req/min limit are from prior knowledge, not re-verified.
- Page size of the star-history endpoint is reported inconsistently by secondary sources (30 weeks/page vs "30 results, max 100 pages").

## 3. Hacker News: official APIs and the best MCP wrappers

### Takeaway
HN needs no MCP at all — the Firebase API (feeds/items/users) and Algolia HN Search API (full-text, `show_hn` tag, points filters) are free and keyless; if an MCP is wanted, `cyanheads/hn-mcp-server` (active, npx, stdio + HTTP) or `iannuttall/hn-get` (CLI + MCP in one npm package) are the best maintained.

### Cited Findings
- Both upstream APIs are "public, no-auth": Firebase `https://hacker-news.firebaseio.com/v0/` for feeds/items/users and Algolia `https://hn.algolia.com/api/v1/` for full-text search — [devrelopers/hackernews-mcp README](https://github.com/devrelopers/hackernews-mcp); [HN Search API docs](https://hn.algolia.com/api)
- Algolia limit of 10,000 requests/hour per IP is widely repeated in third-party library READMEs but was not found in Algolia's own page; search results cap at 1,000 hits per query — [HN Search API](https://hn.algolia.com/api) (via search summary)
- Inventory:

| Repo | Stars / License / Last push | Run | Tools | Auth | Caveats |
|---|---|---|---|---|---|
| [cyanheads/hn-mcp-server](https://github.com/cyanheads/hn-mcp-server) | 8 / Apache-2.0 / 2026-12-17 | `npx -y @cyanheads/hn-mcp-server` (stdio; also Streamable HTTP, Docker) | `hn_get_stories` (top/new/best/ask/show/jobs), `hn_get_thread` (cursor-paged comment tree), `hn_get_user`, `hn_search_content` (Algolia: keyword, author, date range, min points, tags); ships an `hn-guide` skill | none | Low stars but most thorough docs; handles 429s, partial failure |
| [iannuttall/hn-get](https://github.com/iannuttall/hn-get) | 5 / MIT / 2026-10-29 | CLI `npx hn-get frontpage --limit 30`, `hn-get search "sqlite" --sort points --since 30d`, `hn-get show --sort points`; MCP `npx -y hn-get mcp` | `hn_search`, `hn_list`, `hn_item`, `hn_item_comments`, `hn_user`, `hn_user_activity`, `hn_replies`, `hn_who_is_hiring` | none | JSON-first CLI is ideal for Codex shell use; also a Cloudflare Worker HTTP API + RSS |
| [devrelopers/hackernews-mcp](https://github.com/devrelopers/hackernews-mcp) | 17 / MIT / 2026-12-11 | Rust, build from source (stdio) | `get_stories`, `get_item`, `get_user`, `search` (tags incl. `show_hn`, `ask_hn`, `front_page`, `min_points`) | none | Needs Rust toolchain |
| [erithwik/mcp-hn](https://github.com/erithwik/mcp-hn) | 77 / MIT / 2025-07-14 (STALE) | `uvx mcp-hn` / Smithery | `get_stories` (top/new/ask_hn/show_hn), `get_story_info`, `search_stories`, `get_user_info` | none | Most-starred but 17 months without a push |
| [pskill9/hn-server](https://github.com/pskill9/hn-server) | 40 / MIT / 2024-12-31 (STALE) | Node | basic story fetch | none | Abandoned |
| [imprvhub/mcp-claude-hackernews](https://github.com/imprvhub/mcp-claude-hackernews) | 11 / MPL-2.0 / 2026-12-04 | Node | stories/comments | none | Claude-Desktop oriented |
| [tomwojcik/news-ycombinator-mcp](https://github.com/tomwojcik/news-ycombinator-mcp) | 5 / MIT / 2026-10-01 | — | full comment trees + search | none | — |

- `mnemox-ai/idea-reality-mcp` and `claude-world/trend-pulse` (section 1) both include HN as a zero-auth source — [idea-reality-mcp](https://github.com/mnemox-ai/idea-reality-mcp); [trend-pulse](https://github.com/claude-world/trend-pulse)

### Inferences
- For "what is newly trending technically?" a single curl is enough: `https://hn.algolia.com/api/v1/search_by_date?tags=show_hn&numericFilters=points>50` (Show HN with traction) or `.../search?tags=front_page`; Firebase `topstories.json` / `showstories.json` return ID lists that need one fetch per item, so Algolia is cheaper for batch pulls.
- An MCP adds value only for deep comment-tree reading with truncation control (context safety) — `hn_get_thread` in cyanheads or `hn-get item --comments --depth 2`.
- The HN MCP space is fragmented into many <100-star repos; none is a de-facto standard, so pin a version and prefer ones with a push in the last 3 months.

### Gaps
- No official statement of Firebase HN API rate limits was found (commonly described as unlimited).
- None of the servers was executed; quality judgement is from README depth and recency only.

## 4. arXiv / papers / Hugging Face trending

### Takeaway
`blazickjp/arxiv-mcp-server` (uvx, no key, documented Codex command) is the arXiv default; `openags/paper-search-mcp` is the free-first multi-source fallback; the Hugging Face official MCP (`https://huggingface.co/mcp`) and the revived Papers with Code MCP (`https://paperswithcode.co/mcp`, no auth) cover trending models/papers and SOTA leaderboards.

### Cited Findings
| Repo / service | Stars / License / Last push | Run | Tools | Auth / limits | Caveats |
|---|---|---|---|---|---|
| [blazickjp/arxiv-mcp-server](https://github.com/blazickjp/arxiv-mcp-server) | 3,356 / Apache-2.0 / 2026-12-11 | `codex mcp add arxiv -- uvx arxiv-mcp-server` | `search_papers` (query, category, date, sort), `download_paper` (HTML first, PDF fallback → local Markdown), `list_papers`, `read_paper`, `read_paper_section`, `citation_graph` (Semantic Scholar), `watch_topic` alerts; `semantic_search`/`reindex` need `[pro]` extra | none; optional free Semantic Scholar key; "arXiv enforces ~3 seconds between requests (handled server-side)" | Local storage of downloaded papers |
| [openags/paper-search-mcp](https://github.com/openags/paper-search-mcp) | 3,356 / MIT / 2026-10-02 | `uvx` / pip; MCP + CLI (`paper-search search "query" -s fast`) + Skills | `search_papers` across arXiv, PubMed, bioRxiv/medRxiv, Google Scholar, Semantic Scholar, Crossref, OpenAlex, dblp, SSRN, etc.; download/read | "free-first"; optional free keys: Semantic Scholar, OpenAlex (key "increases the keyless daily budget 10x") | Google Scholar scraping fragile; IEEE opt-in paid |
| [huggingface/hf-mcp-server](https://github.com/huggingface/hf-mcp-server) | 332 / MIT / 2026-12-23 | Remote `https://huggingface.co/mcp` (Streamable HTTP; `?login` for OAuth, or `Authorization: Bearer <HF_TOKEN>`); local `npx @llmindset/hf-mcp-server` | Hub search tools for models, datasets, Spaces, papers (semantic paper search), docs, collections; tool visibility follows token scope | "anonymous callers receive read-only discovery tools"; free HF token unlocks more | Tool set is configurable per account; no dedicated "trending" tool confirmed |
| [huggingface/pwc-cli](https://github.com/huggingface/pwc-cli) | 230 / no SPDX license detected / 2026-12-18 | `codex mcp add paperswithcode --url https://paperswithcode.co/mcp`; CLI `pwc search "..." --limit 3`, `pwc paper info <arxiv-id>` (prebuilt binary installer) | One tool per research command: papers, related work, lineage, tasks, methods, conferences, organizations, frameworks, benchmarks, leaderboard evaluations; "discover recent, trending, and related work" | "needs no API key or sign-in"; public reads anonymous | New (2026) revival on `paperswithcode.co`; license unclear |
| [andybrandt/mcp-simple-arxiv](https://github.com/andybrandt/mcp-simple-arxiv) | 203 / MIT / 2026-11-11 | pip/uvx | search + read arXiv | none | Minimal alternative |
| [zongmin-yu/semantic-scholar-fastmcp-mcp-server](https://github.com/zongmin-yu/semantic-scholar-fastmcp-mcp-server) | 167 / MIT / 2026-03-20 (STALE, borderline) | Python FastMCP | Semantic Scholar paper/author/citation/recommendation | optional free S2 key | — |
| [smaniches/semantic-scholar-mcp](https://github.com/smaniches/semantic-scholar-mcp) | 34 / MIT / 2026-12-14 | — | "14 typed tools": paper search, citation graphs, author profiles, recommendations | optional key | Small but active |
| [oksure/openalex-research-mcp](https://github.com/oksure/openalex-research-mcp) | 63 / MIT / 2026-12-22 | `npx openalex-research-mcp setup`; also a Claude-Skill CLI (`openalex works "..." -n 5`) | Literature search, citation analysis, author/institution analysis, research-trend tools | OpenAlex email / API key | See OpenAlex key change below |
| [kukapay/hf-trending-mcp](https://github.com/kukapay/hf-trending-mcp) | 4 / MIT / 2025-03-28 (STALE) | Python | `get_trending_models`, `get_trending_datasets`, `get_trending_spaces` | none | Abandoned |

- OpenAlex: "starting February 13, 2026, an API key is required" (free key from openalex.org/settings/api); free key gives 100,000 credits/day; keyless access is tiny — [OpenAlex users group announcement](https://groups.google.com/g/openalex-users/c/rI1GIAySpVQ); [OpenAlex auth docs](https://developers.openalex.org/api-reference/authentication)
- Hugging Face Trending Papers is the named successor to Papers with Code's trending feed, but lacks PWC's task-based SOTA coverage (9,327 benchmarks) — [Codesota](https://codesota.com/papers-with-code)

### Inferences
- Minimal Codex setup for research-trend tracking: `arxiv` (uvx) + `paperswithcode` (remote, no auth) + `huggingface` (remote, anonymous or free token). All three are free and two need no runtime.
- For a business-opportunity pipeline, papers are a leading indicator best joined to GitHub: PWC/HF "trending paper → has code repo → star velocity" is the useful chain; PWC MCP's `frameworks`/`benchmarks` tools help judge maturity.
- Plain curl remains viable for arXiv (`export.arxiv.org/api/query?search_query=cat:cs.AI&sortBy=submittedDate`, Atom XML) but the MCP's Markdown conversion and section reads save a lot of context.

### Gaps
- Hugging Face JSON endpoints for trending (e.g. `huggingface.co/api/models?sort=trendingScore`, `/api/daily_papers`) are from prior knowledge; huggingface.co was blocked in the sandbox and official docs were not fetched.
- Semantic Scholar's current keyless/keyed rate limits were not retrieved.
- `huggingface/pwc-cli` has no detected license — reuse terms unclear.

## 5. Product Hunt: official API v2, official MCP, and community MCPs

### Takeaway
Product Hunt now has three free access paths: the official remote MCP (OAuth, Nov 2026) for search/reviews/leaderboards, the GraphQL API v2 with a free developer token (6,250 complexity points per 15 min, no text search on posts), and a keyless Atom feed. Community MCPs exist but the most-starred one is stale and unlicensed.

### Cited Findings
- Official MCP: `https://mcp.producthunt.com/mcp`, Streamable HTTP, OAuth with PKCE (CIMD/DCR), "no API key"; capabilities described as product search, product profiles "with makers, pricing, ratings, and review highlights", alternatives, category browse, leaderboards "on any day, week, month, or year"; public data available, sign-in "unlocks investable startup rankings and managing your own drafts and launches" — [adi-family/mp-producthunt README](https://github.com/adi-family/mp-producthunt) (third-party description of the official server); [Product Hunt MCP install page](https://www.producthunt.com/mcp/install)
- Write actions (submit, edit, reschedule) require explicit confirmation per Product Hunt's instructions to the assistant — [aiidelist guide](https://aiidelist.com/blog/product-hunt-mcp) (secondary)
- API v2 rate limits: GraphQL endpoint "6250 complexity points for every 15 minutes"; other `/v2/*` endpoints 450 requests per 15 minutes; limits are per application; 429 on excess — [Product Hunt API rate-limit docs](https://www.producthunt.com/v2/docs/rate_limits/headers) (via search summary)
- Developer token is created at `producthunt.com/v2/oauth/applications` (requires a PH account; any `redirect_uri` accepted) — [jaipandya/producthunt-mcp-server README](https://github.com/jaipandya/producthunt-mcp-server)
- **No text search on posts in the API**: `posts(search: $query)` fails with "Field 'posts' doesn't accept argument 'search'"; idea-reality-mcp removed its PH source on 2026-07-17 for this reason — [mnemox-ai/idea-reality-mcp README](https://github.com/mnemox-ai/idea-reality-mcp)
- "The public API exposes no upvote, comment, or submit mutations at all" (read-only in practice) — [pmcostadev/producthunt README](https://github.com/pmcostadev/producthunt)
- Keyless option: Product Hunt "Official Atom feed" gives latest featured launches (rank only, no vote counts) — [claude-world/trend-pulse README](https://github.com/claude-world/trend-pulse)
- Community servers:

| Repo | Stars / License / Last push | Run | Tools / fields | Auth | Caveats |
|---|---|---|---|---|---|
| [jaipandya/producthunt-mcp-server](https://github.com/jaipandya/producthunt-mcp-server) | 57 / none detected (README badge says MIT, but no LICENSE file — 404) / 2025-04-19 (STALE) | `pip install product-hunt-mcp` then `product-hunt-mcp` (stdio); Docker build | `get_posts` (topic, order, featured, posted_before/after), `get_post_details`, `get_post_comments`, `get_comment`, `get_collection(s)`, `get_topic`, `search_topics`, `get_user`, `get_viewer`, `check_server_status` | `PRODUCT_HUNT_TOKEN` (free developer token) | 20 months without a push; license ambiguity |
| [pmcostadev/producthunt](https://github.com/pmcostadev/producthunt) | 1 / MIT / 2026-09-09 | Self-deploy to Vercel (Streamable HTTP `/api/mcp`); single-user mode with `PRODUCTHUNT_TOKEN` | 18 read-only tools: `ph_get_posts` (date range, topic, featured; order RANKING/NEWEST/VOTES/FEATURED_AT), `ph_get_post` (makers, media), `ph_get_post_comments`, `ph_get_comment_thread`, `ph_vote_velocity` (hourly vote buckets), `ph_search_topics`, `ph_get_topic`, `ph_search_collections`, `ph_get_user`, `ph_graphql` (arbitrary read queries), ... | PH OAuth app or developer token | Requires hosting; best-designed tool surface |
| [pipeworx-io/mcp-producthunt](https://github.com/pipeworx-io/mcp-producthunt) | 0 / MIT / 2026-11-17 | Remote `https://gateway.pipeworx.io/producthunt/mcp` | `top_launches`, `producthunt_get_post` (+ ~30 shared gateway meta-tools) | none shown | Third-party gateway in the data path; inflates tool context |
| [Jing-yilin/producthunt-mcp-server](https://github.com/Jing-yilin/producthunt-mcp-server) | 1 / MIT / 2026-01-10 (STALE) | — | — | token | Fork-like |

### Inferences
- Because the PH API cannot search posts by keyword, "what products exist for need X" must be answered either via the official MCP's product search (new capability not present in API v2), via topic-filtered `posts(topic:..., order: VOTES)` pulls stored locally and searched offline, or via web search restricted to producthunt.com (other researchers' scope).
- For a daily "new launches" ingest, a GraphQL curl with the developer token (`posts(order: RANKING, postedAfter: ...)` returning name, tagline, votesCount, commentsCount, topics, makers, website) is simpler and more auditable than any community MCP; 6,250 complexity points/15 min is ample for one daily batch.
- Pricing of launched products is not a field of API v2 per the community tool descriptions (votes, comments, topics, makers, media are); the official MCP reportedly exposes pricing and review highlights, making it the better source for "how are they priced".

### Gaps
- Product Hunt API terms on commercial use: older documentation is widely remembered as restricting commercial use without contacting PH, but no result in this session confirmed the current wording (producthunt.com blocked). Must be checked at api.producthunt.com/v2/docs before building a commercial product on the data.
- Official MCP tool names, rate limits and anonymous-vs-signed-in data boundaries are unverified from a primary source; whether Codex's OAuth client flow (`codex mcp login`) works with PH's CIMD/DCR was not tested.
- Whether individual voter/maker fields are still redacted in API v2 responses was not verified.

## 6. Indie Hackers and indie revenue data (TrustMRR, Open Startups, marketplaces)

### Takeaway
Indie Hackers has no official API and no credible open-source scraper/MCP on GitHub; the practical free revenue source in 2026 is TrustMRR's official API (free key, 20 req/min, payment-provider-verified revenue) plus an existing MIT-licensed MCP wrapper and an open census dataset.

### Cited Findings
- No official Indie Hackers API was found; every result is a third-party scraper (mostly paid Apify actors) reading "the public Algolia search API embedded in the Indie Hackers website and the Firebase REST API", with ~30,000-35,000 products indexed; revenue is self-reported and unverified — [Apify forlex/indie-hackers-scraper](https://apify.com/forlex/indie-hackers-scraper); [Apify mattdef/indiehackers-product-scraper](https://apify.com/mattdef/indiehackers-product-scraper.md) (vendor pages, claims unverified)
- GitHub search for "indie hackers scraper" / "indiehackers mcp" / "indie hackers api" returned only 0-1-star repos: `rasreee/indie-hackers-products-scraper-api` (1 star, last push 2021-10-31, STALE), `piloterr/indiehackers-scraper` (0 stars, MIT, 2026-12-18, a wrapper for a commercial scraping API) — [rasreee repo](https://github.com/rasreee/indie-hackers-products-scraper-api); [piloterr repo](https://github.com/piloterr/indiehackers-scraper)
- `trend-pulse` ships an `indie_hackers` plugin: "Ranked homepage posts with upvotes and comments" (posts only, not product revenue) — [claude-world/trend-pulse README](https://github.com/claude-world/trend-pulse)
- TrustMRR official API: base `https://trustmrr.com/api/v1` (e.g. `GET /api/v1/startups`, detail by slug), Bearer key from the developer dashboard (keys start `tmrr_`), 20 requests/minute per key, rate-limit headers, 429 on excess — [TrustMRR API reference](https://trustmrr.com/docs/api) (via search summary)
- TrustMRR is free to use; revenue is verified by syncing with the payment provider (Stripe, LemonSqueezy, Polar, ...) through a read-only key; deeper history for non-revenue metrics (MRR timeline, churn, traffic) requires an account and authenticated API access — [TrustMRR FAQ](https://www.trustmrr.com/faq); [trustmrr.com/llms.txt](https://trustmrr.com/llms.txt) (via search summary)
- Inventory:

| Repo | Stars / License / Last push | Run | What you get | Auth | Caveats |
|---|---|---|---|---|---|
| [AbdelhakRazi/trustmrr-mcp](https://github.com/AbdelhakRazi/trustmrr-mcp) | 16 / MIT / 2026-03-04 (STALE) | Remote Streamable HTTP `https://trustmrr-mcp-production.up.railway.app/mcp` with `Authorization: Bearer <TrustMRR key>` | Browse/search/filter/sort startups by revenue, MRR, growth, price, category, on-sale status; startup details | TrustMRR API key | Community-hosted on Railway — your key transits a third party; self-host instead |
| [mifanr/trustmrr-research](https://github.com/mifanr/trustmrr-research) | 7 / no license / 2026-09-07 | `python3 report_v2.py` offline on bundled data; `fetch.py` re-pulls (~1 hour at 18 req/min) | Anonymized census of all 10,150 TrustMRR products (pulled 2026-09-04) + analysis scripts | none for bundled data | Product names hashed; findings: `mrr` counts subscriptions only (ShipFast: $1,270,003 lifetime revenue, mrr 0); 2,654 products (26.1%) have never earned anything; 390 records have MRR ≥ $5,000 |
| [xammen/trustmrrr-db](https://github.com/xammen/trustmrrr-db) | 34 / none / 2026-03-10 (STALE) | — | TrustMRR data dump | — | Undocumented |
| [openrevenueorg/openrevenueorg](https://github.com/openrevenueorg/openrevenueorg) | 17 / MIT / 2025-12-13 (STALE) | Self-host | "Open-source alternative to TrustMRR" | — | A platform to run, not a data source |

### Inferences
- For "how much traction do existing products have" in the indie/SaaS segment, TrustMRR API + a nightly local snapshot (JSONL/SQLite) is the best free signal available; filter by category and sort by last-30-day revenue rather than `mrr` (per the census caveat).
- Indie Hackers product data can technically be read from the site's embedded Algolia index (as paid scrapers do), but there is no maintained open tool, the data is self-reported, and ToS compliance is unverified — treat IH as a qualitative source (posts) rather than a revenue database.
- A thin self-hosted stdio wrapper around TrustMRR's 2-3 endpoints is trivial to write and avoids sending the key through the community Railway deployment.

### Gaps
- No free/open tools or APIs were found (or searched in depth) for Open Startups/Baremetrics open dashboards, Starter Story, Acquire.com, Flippa or Microns listings; their scrapeability and ToS remain unassessed.
- Indie Hackers' Terms of Service regarding scraping were not retrieved.
- Whether TrustMRR API keys require a listed startup or a paid plan was not confirmed from the primary docs (FAQ says the product is free).

## 7. App Store / Google Play: charts, search, reviews, ASO

### Takeaway
Apple's own keyless endpoints (iTunes Search API + RSS top-chart JSON) plus the `facundoolano` scraper libraries cover search, charts, reviews, similar apps and pricing for free; `appreply-co/mcp-appstore` wraps both stores as an MCP but must be cloned and run with node. Real keyword volume/difficulty data is not free.

### Cited Findings
| Repo / API | Stars / License / Last push | Run | Capability | Auth | Caveats |
|---|---|---|---|---|---|
| Apple RSS top charts | official | `curl` JSON from `rss.marketingtools.apple.com` (top free / paid per country) | Up to 50 apps by default, 100 by adjusting the limit; >100 errors | none | Not CORS-open (server-side only); no documented rate limit; the older `itunes.apple.com` RSS feed is reported as closed to automated access by robots.txt in one guide and as still working in another — [dev.to scrapemint](https://dev.to/scrapemint/apple-publishes-its-app-store-charts-as-a-free-json-feed-rank-trackers-charge-40mo-for-it-40m); [parse-tunes issue](https://github.com/tracking-weasel/parse-tunes/issues/2) |
| iTunes Search API | official | `curl "https://itunes.apple.com/search?term=...&entity=software&country=us"` | App search + lookup (price, rating, rating count, genre, release dates, seller) | none | "approximately 20 calls per minute" per Apple's archived docs, as relayed by a third party — [Apify tkmvictim actor notes](https://apify.com/tkmvictim/appstore-history.md) |
| [facundoolano/google-play-scraper](https://github.com/facundoolano/google-play-scraper) | 3,022 / MIT / 2026-12-20 | Node library (`npm i google-play-scraper`) | `app`, `list` (collections/top charts), `search`, `developer`, `suggest`, `reviews`, `similar`, `permissions`, `datasafety`, `categories` | none | HTML scraping; throttle to avoid blocks |
| [facundoolano/app-store-scraper](https://github.com/facundoolano/app-store-scraper) | 1,460 / MIT / 2025-07-27 (STALE) | Node library | `app`, `list`, `search`, `developer`, `privacy`, `suggest` (up to 50 completions), `similar`, `reviews`, `ratings`, `versionHistory` | none | 17 months without a push; still the dependency of the MCP below |
| [JoMingyu/google-play-scraper](https://github.com/JoMingyu/google-play-scraper) | 1,028 / MIT / 2026-12-07 | Python (`pip install google-play-scraper`) | App details, reviews, search | none | Python alternative |
| [MrAdex77/google-play-scraper](https://github.com/MrAdex77/google-play-scraper) | 111 / MIT / 2026-12-21 | Node/TypeScript | "App details, search, top charts, reviews, p..." fully typed | none | Newer typed alternative |
| [appreply-co/mcp-appstore](https://github.com/appreply-co/mcp-appstore) | 80 / MIT / 2026-10-22 | `git clone` + `npm install`; `codex mcp add mcp-appstore -- node /abs/path/mcp-appstore/server.js` (README gives the analogous `claude mcp add`) | 17 tools for both stores: `search_app`, `get_app_details`, `analyze_top_keywords`, `analyze_reviews`, `fetch_reviews`, `get_similar_apps`, `get_pricing_details`, `get_developer_info`, `get_version_history`, `get_android_categories`, `get_keyword_scores`, six `suggest_keywords_by_*` strategies | none | Not on npx; `get_keyword_scores` is explicitly **synthetic** ("NOT measured from the App Store or Google Play ... generated from the keyword string alone") — do not use for decisions; 10-min response cache |
| [JiantaoFu/AppInsightMCP](https://github.com/JiantaoFu/AppInsightMCP) | 26 / MIT / 2026-09-20 | Node | App Store + Play insight tools | none | Smaller alternative |
| [AsoBeast/asobeast](https://github.com/AsoBeast/asobeast) | 283 / AGPL-3.0 / 2026-12-24 | Self-host via Docker Compose (`docker compose -f docker-compose.pull.yml up -d --wait`); has an MCP server | Daily keyword rank tracking for App Store + Google Play, competitor watch, metadata drafting; "reads public store data with requests from your own server. You need no ASO vendor account or API key" | none self-hosted; hosted = 7-day trial then paid | AGPL; heavier (database + scheduler) |
| [appeeky/aso-skills](https://github.com/appeeky/aso-skills) | 2,453 / MIT / 2026-12-01 | `npx skills add appeeky/aso-skills` | Agent skills (ASO audit, keyword research, competitor analysis, market intelligence, ...) with frameworks and rubrics | Skills call the Appeeky API for store data | Skill text is MIT and reusable; the data backend is a vendor service (pricing not checked) |
| [appgoblin-dev/appgoblin](https://github.com/appgoblin-dev/appgoblin) | 74 / none detected / 2026-12-10 | REST `/api/v1/` + MCP `https://appgoblin.info/api/v1/mcp` (Streamable HTTP) | Apps, companies, keywords, SDKs, rankings; free app datasets (TSV+XZ) and free ASO keyword tools on the site | API key (Bearer), "rate-limited per key (tier-based)" | SDK/ad-network intelligence is the differentiator; tier pricing not checked |

### Inferences
- For opportunity discovery the free stack is: Apple RSS top charts (daily snapshot per country/genre) → iTunes Search/lookup for price and rating counts → `app-store-scraper`/`google-play-scraper` `reviews` for pain mining and `similar` for competitor graphs. All keyless, all callable from Codex via `node -e` or a small script, no MCP needed.
- Rating count growth between snapshots is the only free traction proxy; download and revenue estimates (Sensor Tower, AppMagic, data.ai style) have no free equivalent in this inventory.
- If an MCP is preferred, `appreply-co/mcp-appstore` is the only reasonably starred two-store server, but it should be pinned and its synthetic keyword tool ignored.

### Gaps
- No official Apple statement on RSS-feed rate limits; an Apple developer-forum question on this went unanswered.
- Google Play has no official chart/search API; all Play data here is HTML scraping with unknown block thresholds.
- Paid supplement pricing (Appeeky, AppGoblin tiers, Sensor Tower, AppMagic) was not researched.

## 8. Chrome Web Store: reality of APIs, scrapers and datasets

### Takeaway
There is no official public read API for Chrome Web Store listings (only developer-side publish tooling), user counts are rounded store figures, and open-source options are thin: one active self-hosted scraper API from a commercial scraping vendor, a few stale libraries, and paid Apify actors as the supplement.

### Cited Findings
- No official API exposes listing metrics: a Chromium Extensions forum thread states user counts are visible only in the Developer Dashboard with "no official API"; Google staff declined to elaborate on sharing user counts — [chromium-extensions feature request thread](https://groups.google.com/a/chromium.org/g/chromium-extensions/c/7n_FVfIMxic)
- Scraped user counts are "the store's rounded figures" — [Apify maydit/chrome-web-store-intel](https://apify.com/maydit/chrome-web-store-intel)
- The store can be crawled via its sitemap, which is split into about 33 shards — [Apify gio21/chrome-web-store-scraper](https://apify.com/gio21/chrome-web-store-scraper) (vendor claim)
- Inventory:

| Repo | Stars / License / Last push | Run | Data | Auth | Caveats |
|---|---|---|---|---|---|
| [omkarcloud/chrome-web-store-scraper](https://github.com/omkarcloud/chrome-web-store-scraper) | 2 / MIT / 2026-11-17 | `git clone` + `pip install -r requirements.txt` + `python run.py` → local REST API, e.g. `curl "http://localhost:8000/extensions/details?extension=<id>"` | Extension details (users, rating, rating_count, category, version, updated_at, size, permissions, host_permissions, developer legal name/email/address, privacy disclosures, related extensions); up to 20,000 reviews per extension; top charts, 30 categories, 100+ collections; .crx link | none | Very low stars; author is a commercial scraping vendor; scrapes developer contact data (privacy/ToS risk); not executed here |
| [XavierZambrano/chrome-web-store-scraper](https://github.com/XavierZambrano/chrome-web-store-scraper) | 21 / MIT / 2025-02-09 (STALE) | Python/Scrapy | Extension listing scrape | none | Likely broken by store redesigns |
| [AdamSlack/chrome-web-store-scraper](https://github.com/AdamSlack/chrome-web-store-scraper) | 26 / MIT / 2021-07-23 (STALE) | `npm i chrome-web-store-scraper` | — | none | Pre-2023 store UI; assume dead |
| [Leizhenpeng/chrome-extension-meta](https://github.com/Leizhenpeng/chrome-extension-meta) | 15 / none / 2024-05-06 (STALE) | Node package | "fetch statistics from the Chrome Web Store" | none | Stale, unlicensed |
| [mandatoryprogrammer/chrome-extension-manifests-dataset](https://github.com/mandatoryprogrammer/chrome-extension-manifests-dataset) | 61 / none / 2020-10-05 (STALE) | Dataset | >100K manifest.json files | — | Historical only |
| [mikusnuz/cws-mcp](https://github.com/mikusnuz/cws-mcp) | 4 / MIT / 2026-10-19 | MCP | Upload/publish/status for *your own* extension | Google publisher credentials | Publisher-side, not market research |

- Paid supplement: Apify Chrome Web Store actors are pay-per-result, e.g. "from $1.40 / 1,000 extension details", "from $1.80 / 1,000 results", "$0.50 per 1,000 snapshots" — [Apify fjordlabs/chrome-web-store](https://apify.com/fjordlabs/chrome-web-store); [Apify vujeen/chrome-web-store-scraper](https://apify.com/vujeen/chrome-web-store-scraper.md)
- Chrome-Stats (chrome-stats.com) states every user "can programmatically access the rich extension data" via its API and offers raw-data exports on paid tiers — [chrome-stats.com blog](https://chrome-stats.com/blog) (via search summary; pricing unconfirmed)

### Inferences
- No Chrome Web Store *research* MCP of any standing exists on GitHub; this is a genuine gap (and arguably a small opportunity in itself).
- Lowest-risk free approach for a small watchlist: fetch individual `chromewebstore.google.com/detail/<id>` pages through whatever web-fetch/crawl tool the workflow already has and parse users/rating/updated date; for category-wide sweeps, either self-host the omkarcloud scraper in a sandbox or spend a few dollars on an Apify actor.
- Because user counts are rounded buckets, growth detection needs review-count and rating-count deltas rather than the user figure.

### Gaps
- No open, downloadable, current CWS dataset was found (DebugBear-style datasets were not located on GitHub).
- Chrome-Stats API pricing/free quota not verified (a Capterra listing shows a free tier and $14.99/month Pro, but its identity with chrome-stats.com is unconfirmed).
- The omkarcloud scraper's actual reliability and whether it needs proxies was not tested.

## 9. Package-ecosystem demand signals (npm, PyPI, crates, Docker Hub)

### Takeaway
Download counts are best fetched with plain keyless HTTP (npm downloads API, pypistats.org) — MCP wrappers in this space are tiny and add little; `trend-pulse` and `idea-reality-mcp` already bundle npm/PyPI signals if an MCP is wanted.

### Cited Findings
- npm downloads API (`api.npmjs.org/downloads/point|range/{period}/{package}`): single-package queries limited to 18 months of data per request; bulk queries limited to 128 packages and 365 days — [npm blog: API rate limiting rolling out](https://blog.npmjs.com/post/164799520460/api-rate-limiting-rolling-out.html) (archived post)
- Scoped packages are not supported in bulk requests; 129 names returns "exceeded max bulk size of 128" (secondhand) — [Apify scrapyx npm scraper notes](https://apify.com/scrapyx/npm-packages-scraper.md)
- Inventory:

| Repo | Stars / License / Last push | Run | Capability | Auth |
|---|---|---|---|---|
| [hugovk/pypistats](https://github.com/hugovk/pypistats) | 243 / MIT / 2026-12-06 | `pip install pypistats`; `pypistats recent <pkg>`, `pypistats overall <pkg>` | CLI over the PyPI Stats API (recent day/week/month, by Python version, by system) | none |
| [Artmann/package-registry-mcp](https://github.com/Artmann/package-registry-mcp) | 39 / MIT / 2025-12-02 (STALE) | `npx package-registry-mcp` | `search-npm-packages`, `get-npm-package-details`, `list-npm-package-versions`, cargo equivalents (incl. total/recent downloads), PyPI, NuGet | none |
| [ofershap/mcp-server-npm-plus](https://github.com/ofershap/mcp-server-npm-plus) | 1 / MIT / 2026-03-10 (STALE) | npx | npm search, bundle size, vulnerabilities, download trends, dependency trees | none |
| [pipeworx-io/mcp-pypi-stats](https://github.com/pipeworx-io/mcp-pypi-stats) | 0 / MIT / 2026-11-09 | Remote gateway | PyPIStats wrapper | none |
| [ecosyste-ms/packages](https://github.com/ecosyste-ms/packages) | 119 / AGPL-3.0 / 2026-12-23 | REST | Cross-registry metadata incl. downloads, dependents, repo links | mostly public (limits in section 2) |

- `trend-pulse` built-ins: "PyPI — pypistats.org — Package download trends + growth signals", "npm — Downloads API", "Docker Hub — Public API — Popular container images" — [claude-world/trend-pulse README](https://github.com/claude-world/trend-pulse)
- `idea-reality-mcp` deep mode queries npm and PyPI for competing packages — [mnemox-ai/idea-reality-mcp README](https://github.com/mnemox-ai/idea-reality-mcp)

### Inferences
- For "is an OSS project actually used?", weekly npm/PyPI downloads over 12 months (one curl each) are a stronger demand signal than stars, and combine well with ecosyste.ms dependents count.
- A 10-line shell function in the Codex workflow (`npm_dl <pkg>`, `pypi_dl <pkg>`) beats any MCP here: zero schema overhead, no stale dependency.

### Gaps
- pypistats.org API rate limits, crates.io API policy and Docker Hub pull-count endpoint limits were not retrieved this session.
- Current official npm documentation for the downloads API was not found; limits above are from a 2017 npm blog post.

## 10. Website traffic / tech stack / funding free signals (brief)

### Takeaway
Free traffic signal = Cloudflare Radar domain ranking (free token; exact rank only for top 100, buckets beyond); free tech-stack detection = open Wappalyzer forks run locally; funding/traffic detail (Similarweb, Crunchbase) is paid-only in 2026.

### Cited Findings
- Cloudflare Radar API: `GET /radar/ranking/top` (popular or trending domains), domain rank details and timeseries; Bearer API token; ordered rank for the top 100 only, buckets (top 200k, top 1M, ...) for the rest; data derived from 1.1.1.1 DNS queries — [Cloudflare Radar ranking API](https://developers.cloudflare.com/api/resources/radar/subresources/ranking/methods/top); [domain ranking datasets](https://developers.cloudflare.com/radar/investigate/domain-ranking-datasets/)
- The dedicated Radar MCP (`radar.mcp.cloudflare.com/mcp`; tools `get_domains_ranking`, `get_domain_rank_details`, `get_domains_ranking_timeseries`, `get_internet_services_ranking`) is **deprecated** in favour of the unified `https://mcp.cloudflare.com/mcp` with two generic tools (`search`, `execute`), OAuth or API-token bearer — [cloudflare/mcp-server-cloudflare apps/radar README](https://github.com/cloudflare/mcp-server-cloudflare/blob/main/apps/radar/README.md); [cloudflare/mcp](https://github.com/cloudflare/mcp) (1,305 stars, Apache-2.0, pushed 2026-12-23); [cloudflare/mcp-server-cloudflare](https://github.com/cloudflare/mcp-server-cloudflare) (4,553 stars, Apache-2.0)
- Similarweb's official MCP has no separate fee but requires a subscription with API access (API-only, Business or Enterprise) and consumes the same data credits as the REST API — [Similarweb MCP docs](https://developers.similarweb.com/docs/similarweb-mcp); a reseller blog claims API access was struck from the $199/$399/$649 self-serve packages on 2026-10-31, contradicted by Similarweb's own packages page — [ContextBolt](https://contextbolt.com/blog/similarweb-mcp-pricing/) vs [Similarweb packages](https://www.similarweb.com/packages/sales/)
- Crunchbase "no longer offers the Basic API"; existing keys cannot be regenerated — [Crunchbase Basic docs](https://data.crunchbase.com/docs/crunchbase-basic-getting-started); enterprise API agreements reported from about $30,000/year — [multiples.vc comparison](https://multiples.vc/compare/crunchbase-api-alternatives) (vendor claim). `Cyreslab-AI/crunchbase-mcp-server` (18 stars, MIT, 2026-09-19) needs a paid Crunchbase key — [repo](https://github.com/Cyreslab-AI/crunchbase-mcp-server)
- Open tech-stack detectors (Wappalyzer went closed-source): [projectdiscovery/wappalyzergo](https://github.com/projectdiscovery/wappalyzergo) (1,142 stars, MIT, 2026-12-20, Go library), [rverton/webanalyze](https://github.com/rverton/webanalyze) (1,200 stars, MIT, 2026-09-19, Go CLI for mass scanning), [s0md3v/wappalyzer-next](https://github.com/s0md3v/wappalyzer-next) (431 stars, GPL-3.0, 2026-12-13, Python CLI), [enthec/webappanalyzer](https://github.com/enthec/webappanalyzer) (636 stars, GPL-3.0, 2026-12-23, maintained fingerprint database), [dochne/wappalyzer](https://github.com/dochne/wappalyzer) (287 stars, GPL-3.0, "The last commit of Wappalyzer before it went private")

### Inferences
- Radar rank buckets are coarse but adequate to separate "real traffic" from "no traffic" competitors for free; combine with TrustMRR revenue, GitHub stars and store rating counts rather than paying for Similarweb early.
- `webanalyze` (MIT, single Go binary) is the cleanest BuiltWith substitute to call from Codex shell; GPL forks are fine for internal analysis but note copyleft if redistributed.

### Gaps
- Tranco list, BuiltWith free API and OpenCorporates free tier were not covered by any retrieved source this session.
- Whether Cloudflare Radar API access is free of charge for all accounts was not explicitly confirmed (it requires only a standard Cloudflare API token).
- No GitHub MCP server for tech-stack detection was found (search returned nothing).

## 11. Per-source recommendation: best free pick, fallback, paid supplement, and where plain API + curl beats an MCP

### Takeaway
Roughly half the sources are better served by a keyless/free API from the shell than by any MCP (GitHub metadata, GitHub Trending, HN, npm/PyPI, Apple charts, TrustMRR); MCPs earn their place for arXiv full-text reading, DeepWiki repo Q&A, Papers with Code, Hugging Face and Product Hunt's new official server.

### Cited Findings
| Source | Best free pick | Fallback | Paid supplement | Does curl/shell beat MCP? |
|---|---|---|---|---|
| GitHub search / metadata / license | `gh api search/repositories` (returns stars, `license.spdx_id`, `pushed_at`, `archived`) — verified working this session | Official [github/github-mcp-server](https://github.com/github/github-mcp-server) remote `https://api.githubcopilot.com/mcp/` with PAT, `--read-only`, `repos` toolset | none needed | Yes for bulk metadata; MCP for code search / file reads |
| GitHub Trending | Static JSON mirror [isboyjc/github-trending-api](https://github.com/isboyjc/github-trending-api) via curl (fresh as of 2026-12-23) | `trend-pulse` GitHub source; [hetaoBackend/mcp-github-trending](https://github.com/hetaoBackend/mcp-github-trending) (borderline stale) | none | Yes |
| GitHub star growth | Native `GET /repos/{owner}/{repo}/stargazers/history` ([changelog](https://github.blog/changelog/2026-09-04-new-api-endpoint-provides-privacy-safe-star-history-data)) | [emanuelef/daily-stars-explorer](https://github.com/emanuelef/daily-stars-explorer); OSS Insight archive datasets on Hugging Face (to 2026-11-30) | none | Yes |
| Repo understanding | DeepWiki MCP `https://mcp.deepwiki.com/mcp` (free, no auth) | `npx repomix --remote owner/repo`; `gitingest`; GitMCP `https://gitmcp.io/docs` | none | Mixed: MCP for Q&A, shell for full-code packing |
| License due diligence | Search API SPDX field | [licensee/licensee](https://github.com/licensee/licensee) CLI; [scancode-toolkit](https://github.com/aboutcode-org/scancode-toolkit) for per-file scan | FOSSA/Snyk-class tools (not researched) | Yes |
| Hacker News | Algolia `hn.algolia.com/api/v1/search?...` + Firebase API via curl, or `npx hn-get ...` CLI | [cyanheads/hn-mcp-server](https://github.com/cyanheads/hn-mcp-server) (`npx -y @cyanheads/hn-mcp-server`) for deep threads | none | Yes |
| arXiv | [blazickjp/arxiv-mcp-server](https://github.com/blazickjp/arxiv-mcp-server) (`codex mcp add arxiv -- uvx arxiv-mcp-server`) | [openags/paper-search-mcp](https://github.com/openags/paper-search-mcp) | none | No — MCP's Markdown/section reads are worth it |
| Papers / SOTA / trending ML | Papers with Code MCP `https://paperswithcode.co/mcp` (no auth) + Hugging Face MCP `https://huggingface.co/mcp` (anonymous read tools) | [oksure/openalex-research-mcp](https://github.com/oksure/openalex-research-mcp) with free OpenAlex key | none | No |
| Product Hunt | Official MCP `https://mcp.producthunt.com/mcp` (OAuth) for search/reviews/leaderboards; GraphQL API v2 with free developer token for scheduled batch pulls | Atom feed (keyless, rank only); self-hosted [pmcostadev/producthunt](https://github.com/pmcostadev/producthunt) | Apify PH actors (pay-per-result; prices not collected) | curl for daily batch; MCP for keyword search (API has none) |
| Indie revenue | TrustMRR API `https://trustmrr.com/api/v1` (free key, 20 req/min) via curl | [mifanr/trustmrr-research](https://github.com/mifanr/trustmrr-research) offline census; [AbdelhakRazi/trustmrr-mcp](https://github.com/AbdelhakRazi/trustmrr-mcp) (self-host it) | Apify Indie Hackers / TrustMRR actors | Yes |
| Indie Hackers | `trend-pulse` `indie_hackers` plugin (homepage posts only) | none credible | Apify IH actors (Algolia/Firebase-based) | n/a — no good free option for product data |
| App Store | Apple RSS chart JSON + iTunes Search API via curl | [appreply-co/mcp-appstore](https://github.com/appreply-co/mcp-appstore) (clone + node; ignore synthetic keyword scores); [facundoolano/app-store-scraper](https://github.com/facundoolano/app-store-scraper) | AppGoblin API tiers; Appeeky; Sensor Tower-class (prices not collected) | Yes for charts/search; library for reviews |
| Google Play | [facundoolano/google-play-scraper](https://github.com/facundoolano/google-play-scraper) (Node) or [JoMingyu/google-play-scraper](https://github.com/JoMingyu/google-play-scraper) (Python) | `mcp-appstore` | same as above | Library call from shell |
| ASO keywords | Store autocomplete via scrapers' `suggest`; self-hosted [AsoBeast](https://github.com/AsoBeast/asobeast) (AGPL) for rank tracking | [appeeky/aso-skills](https://github.com/appeeky/aso-skills) skill text (MIT) as analysis frameworks | Appeeky / AsoBeast hosted | n/a |
| Chrome Web Store | Direct detail-page fetch for a watchlist; self-hosted [omkarcloud/chrome-web-store-scraper](https://github.com/omkarcloud/chrome-web-store-scraper) for sweeps (unvetted) | none maintained | Apify CWS actors from ~$0.50-$1.80 per 1,000 results; Chrome-Stats | n/a — no MCP exists |
| npm / PyPI demand | `api.npmjs.org/downloads/...` curl; `pypistats` CLI | `trend-pulse`; `idea-reality-mcp` deep mode; ecosyste.ms API | none | Yes |
| Traffic / stack / funding | Cloudflare Radar API (free token); [rverton/webanalyze](https://github.com/rverton/webanalyze) | Unified Cloudflare MCP `https://mcp.cloudflare.com/mcp` | Similarweb (API plan + data credits); Crunchbase (enterprise, reported ~$30k/yr) | Yes |
| Idea pre-check (cross-source) | [mnemox-ai/idea-reality-mcp](https://github.com/mnemox-ai/idea-reality-mcp) `uvx idea-reality-mcp` (GitHub + HN + npm + PyPI + SO) | [claude-world/trend-pulse](https://github.com/claude-world/trend-pulse) | — | No — reuse instead of rebuilding |

### Inferences
- A minimal, all-free Codex configuration consistent with the user's priorities: 4-5 MCP entries (`arxiv` via uvx; `deepwiki`, `paperswithcode`, `huggingface`, `producthunt` as remote URLs; optionally `idea-reality` via uvx) plus a shell toolkit of curl/`gh` wrappers for GitHub metadata, Trending JSON, star history, HN Algolia, npm/PyPI downloads, Apple RSS/iTunes, TrustMRR and Cloudflare Radar. This keeps tool-schema context small and avoids dependence on low-star, single-maintainer MCP wrappers.
- The three questions map cleanly: "what is newly trending technically?" → Trending JSON + HN Algolia (Show HN) + PWC/HF trending + arXiv; "does OSS already solve X, license, activity, commercialization room?" → `gh` search + SPDX + star history + npm/PyPI downloads + DeepWiki/repomix; "what products exist, pricing, traction?" → Product Hunt official MCP + TrustMRR + app-store charts/rating counts + Chrome Web Store pages + Radar rank.
- Weakest free coverage (candidates for paid supplement or custom build): Chrome Web Store category-wide data, Indie Hackers product revenue, app download/revenue estimates, website traffic beyond rank buckets, funding data.
- Supply-chain hygiene: many wrappers here have <100 stars and one maintainer; prefer official/remote first-party servers (GitHub, Product Hunt, Hugging Face, DeepWiki, Cloudflare), pin versions for npx/uvx packages, and avoid routing API keys through community-hosted gateways (e.g. the Railway-hosted TrustMRR MCP, Pipeworx gateway).

### Gaps
- Nothing was executed: install commands, tool lists and "works with Codex" claims are from READMEs; a smoke test of each chosen server under Codex (especially OAuth flows for Product Hunt and Hugging Face) is still required.
- Product Hunt API commercial-use terms and the official MCP's limits remain unverified from primary sources.
- Sandbox network blocks prevented live checks of producthunt.com, ossinsight.io, trustmrr.com, huggingface.co, hn.algolia.com, api.npmjs.org and Apple endpoints; endpoint paths for those come from documentation and third-party READMEs.
- Open Startups/Baremetrics, Starter Story, Acquire.com/Flippa/Microns, Tranco, BuiltWith and OpenCorporates were not substantively researched.
