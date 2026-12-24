# Consumer Trends & Marketplace Demand Sources: open-source MCP servers, CLIs and scrapers usable from OpenAI Codex (state: 2026-12-24)

**Method notes for the report writer (read first)**

- Repo metadata (stars / SPDX license / last push / archived) comes from the GitHub repository search API, queried 2026-12-24. The repo URL is the citation for each row. "NOASSERTION" = GitHub could not classify the license; blank = no license file detected (legally "all rights reserved", not reusable).
- Tool lists, install commands, auth and anti-bot statements come from each repo's README (fetched from raw.githubusercontent.com). Nothing was cloned, installed or executed; **no tool was tested live**, so every "works / does not work" statement is the maintainer's claim or a third-party measurement, not mine.
- Official vendor pages (developers.google.com, developer.etsy.com, developers.tiktok.com, developers.facebook.com, dataforseo.com, uphunt.io) were **not reachable** from this session (network allowlist). Facts about them come from web-search summaries of those pages; treat exact numbers as "verify before relying".
- STALE flag = no push in 9+ months (before ~2026-03-24). Scrapers rot fast, so stale scrapers are presumed broken unless stated.
- Star counts are not proof of quality: several high-star repos in this space are vendor funnels (README sends you to a paid API). Flagged per row as "wrapper".
- Codex CLI connection patterns seen in READMEs: stdio `codex mcp add <name> -- uvx <pkg>` ([mcp-trendpulse README](https://github.com/AKzar1el/mcp-trendpulse)); remote `codex mcp add <name> --url https://.../mcp` ([apiguru README](https://github.com/apiguru-app/amazon-scraper-v2)); remote with key `codex mcp add serpapi --url https://mcp.serpapi.com/mcp --bearer-token-env-var SERPAPI_API_KEY` ([serpapi-mcp README](https://github.com/serpapi/serpapi-mcp)).

---

## 1. Google Trends: official API status and open-source options; which survive on a server IP?

### Takeaway
The official Google Trends API is still an application-only alpha (no general access), and `pytrends` is archived; the practical free stack is the keyless "Trending now" RSS path plus one actively maintained unofficial client/MCP (`trendspyg`, `gtrends-mcp-full`, `mcp-trendpulse`, or `google-trends-for-agent`). Every maintainer admits the Explore/interest endpoints are aggressively rate-limited (429) — reliable use from a datacenter IP needs low volume, caching, or a proxy/paid backend.

### Cited Findings

**Official API**
- Google announced the Trends API alpha in July 2025, opening access "on a rolling basis to a limited number of developers"; the alpha page still accepts applications from testers with a specific use case. — [Google Search Central blog](https://developers.google.com/search/blog/2025/07/trends-api); [alpha sign-up page](https://developers.google.com/search/apis/trends)
- Alpha data: rolling 5-year window, daily/weekly/monthly/yearly aggregation, region/sub-region breakdown, consistently scaled values (no per-request 0–100 rescale), "dozens" of terms comparable vs 5 in the UI. — [alpha page](https://developers.google.com/search/apis/trends)
- A third-party blog states it is still alpha/approved-applicants-only "as of October 2026"; no official GA announcement was found. — [lilachbullock.com](https://www.lilachbullock.com/google-trends-api/)

**Open-source inventory (GitHub API, 2026-12-24)**

| Repo | Stars | License | Last push | Runtime / run | Tools / data | Auth | Anti-bot reality (per README) |
|---|---|---|---|---|---|---|---|
| [GeneralMills/pytrends](https://github.com/GeneralMills/pytrends) | 3,724 | NOASSERTION | 2024-08-10, **ARCHIVED** | Python lib | interest over time, regions, related | none | Dead: "frequent `TooManyRequestsError (429)`", `trending_searches` returns 404 today (per [trendspyg README](https://github.com/flack0x/trendspyg) and [gtfa README](https://github.com/meka-im/google-trends-for-agent)) |
| [meka-im/google-trends-for-agent](https://github.com/meka-im/google-trends-for-agent) (`gtfa`) | 842 | MIT | 2026-12-23 | Node ≥20; CLI `npx -y -p google-trends-for-agent gtfa snapshot <term> --geo US --json`; MCP `npx -y -p google-trends-for-agent gtfa-mcp` | 4 tools: `trends_snapshot`, `trends_ask`, `trends_compare` (≤5 kw), `trends_now` (≤30 countries); adds *estimated* daily search volume calibrated on 64 Google Ads "anchor" keywords | none locally; optional `APIFY_TOKEN` | Calls undocumented endpoints; README warns "use may conflict with Google's ToS… light, interactive analysis, not bulk". On 429 it tells you to set `HTTPS_PROXY` or switch egress to its Apify Actor (residential proxies; "$5/mo Apify free tier ≈ 3,000–7,000 queries"). README is promotional and carries an Apify affiliate link. |
| [flack0x/trendspyg](https://github.com/flack0x/trendspyg) | 77 | MIT | 2026-10-01 | Python; `pip install trendspyg[mcp]` → `trendspyg-mcp` (stdio); CLI `trendspyg rss --geo US --normalize` | 9 MCP tools incl. `suggest_keywords`, trending (RSS/CSV), interest over time, related queries, region, 2–5 kw comparison, gprop YouTube/News/Images/Shopping; pytrends-compatible `TrendReq` shim | none | RSS path: no browser, sub-second, "safe to poll continuously". Explore path drives real Chrome (10–90 s) and "a handful of fresh browser sessions in a short burst (~15 min) is enough for Google to serve its hard 429 block page to that IP"; ships 24 h disk cache; `engine="http"/"auto"` avoids Chrome. |
| [mamrrez/gtrends-mcp-full](https://github.com/mamrrez/gtrends-mcp-full) | 4 | MIT | 2026-11-01 | Python ≥3.10; `uvx gtrends-mcp-full` (stdio; optional HTTP) ; `uvx gtrends-mcp-full doctor` | 32 tools: Trending Now with volume buckets (2K+, 200K+), interest over time/region/related, seasonality, momentum, share of search, `check_endpoints` | none (`related_topics` needs a signed-in cookie) | Documents its mitigation: one long-lived cookie matured ~90 s, pacing 1.5–6 s, back-off then per-endpoint-group silence, cache fallback, `GTRENDS_PROXY`. Low stars = little field validation. |
| [AKzar1el/mcp-trendpulse](https://github.com/AKzar1el/mcp-trendpulse) | 22 | MIT | 2026-12-19 | Python; `uvx mcp-trendpulse`; `codex mcp add mcp-trendpulse -- uvx mcp-trendpulse` | Trend tools: `get_trending_terms`, `get_trends`, `get_growth`, `get_ranked_trends`, `get_top_trends`, `get_interest_by_region`, `get_related_queries`, `get_related_topics`, `get_suggestions`, `get_categories` + 6 Google News tools | none | "The unofficial provider is best-effort and often throttled or temporarily unavailable. A working Trending Now RSS feed does not guarantee that the separate ranked/Explore/interest endpoints will work." Supports `HTTP(S)_PROXY`, `GOOGLE_TRENDS_DELAY`. |
| [jmanek/google-news-trends-mcp](https://github.com/jmanek/google-news-trends-mcp) | 89 | MIT | 2026-08-11 | Python; `uvx google-news-trends-mcp@latest` | Google News RSS + trending search terms by geo (RSS endpoints only) | none | RSS-only, so low block risk but no keyword-level interest curves. |
| [yiromo/pytrends-modern](https://github.com/yiromo/pytrends-modern) | 84 | NOASSERTION (custom "MITNC-1.0") | 2026-12-20 | Python; `pip install pytrends-modern[all]` | pytrends-style API + RSS + Camoufox browser mode + CLI, proxy rotation | none (optional Google sign-in profile) | Custom licence "MIT + NO CLAUDE… permits commercial use and excludes Anthropic and the other parties defined in Section 2" — non-OSI, read before reuse. |
| [akvise/trends-checker](https://github.com/akvise/trends-checker) | 411 | MIT | 2026-04-08 | Python CLI `pip install trends-checker` | multi-geo keyword comparison, JSON output | none / browser cookie / DataForSEO creds | "One script hitting 10+ regions = 429 errors immediately"; fixes offered: inject your browser cookie (free) or switch to paid DataForSEO backend. |
| [sdil87/trendspy](https://github.com/sdil87/trendspy) | 126 | MIT | 2024-12-25 **STALE** | Python lib | interest, related, trending | none | Unmaintained 2 years; presume broken. [allenalston/trendspy-related-keywords](https://github.com/allenalston/trendspy-related-keywords) (167★, MIT, 2026-11-22) builds on it. |
| [andrewlwn77/google-trends-mcp](https://github.com/andrewlwn77/google-trends-mcp) | 36 | MIT | 2025-07-13 **STALE** | — | — | — | Presume broken. |
| [HasData/google-trends-mcp](https://github.com/HasData/google-trends-mcp) | 5 | MIT | 2026-12-08 | `npx`/`uvx` launcher to hosted API | 1 tool (interest over time/region/related) | HasData key; free 1,000 credits/mo = ~100 Trends calls | **Wrapper** for paid API — reliable but not free at volume. |

- Paid "no-429" backends: SerpApi `google_trends` engine via [serpapi/serpapi-mcp](https://github.com/serpapi/serpapi-mcp) (free plan 250 searches/month, 50/hour; Starter $25/mo for 1,000 — [serpapi.com/pricing](https://serpapi.com/pricing)); DataForSEO Trends via [dataforseo/mcp-server-typescript](https://github.com/dataforseo/mcp-server-typescript); Apify Google Trends actors (one listed "from $0.75 / 1,000 results" — [Apify store listing](https://apify.com/consummate_mandala/google-trends-scraper/pricing)).

### Inferences
- "Works from a server IP without 429s" is true only for the RSS/Trending-now path. For keyword interest curves, all four maintained projects independently describe throttling; from a cloud/datacenter egress expect blocks after a handful of calls unless you (a) cache aggressively, (b) pace ≥2–6 s, (c) route through a residential proxy, or (d) fall back to a paid backend. Run these on the user's own machine/residential IP where possible.
- Best fit for Codex: `gtrends-mcp-full` or `mcp-trendpulse` (both `uvx`, zero keys, explicit failure classification) for agent use; `trendspyg` when a Python pipeline + local history archive is wanted; `gtfa` when an absolute-volume *estimate* is useful (treat its "daily searches" as modelled, not measured).
- Apply for the official alpha anyway: it is the only ToS-clean route and gives consistently scaled data.

### Gaps
- The exact RSS URL (commonly `https://trends.google.com/trending/rss?geo=US`) could not be confirmed from a primary source in this session; trendspyg/jmanek/pytrends-modern all implement it, so read it from their source.
- No independent benchmark of 429 rates from datacenter IPs was found; maintainers' statements are the only evidence.
- Official alpha quotas/pricing are unpublished. Glimpse pricing was not researched (no reachable source).

---

## 2. Free keyword-demand validation (search volume, autocomplete, PAA, GSC/Bing, Wikipedia proxy)

### Takeaway
True Google search volume is free only through the Google Ads API Keyword Planner, which now needs Basic access (Explorer-tier tokens are barred from keyword planning). The zero-friction free substitutes are autocomplete expansion + Trends ratios + Bing Webmaster impressions (bundled in `free-seo-mcp`), with DataForSEO pay-as-you-go ($50 minimum top-up) as the cheap paid backstop.

### Cited Findings

| Repo | Stars | License | Last push | Run | What it gives | Auth / cost |
|---|---|---|---|---|---|---|
| [JohnWayneeee/free-seo-mcp](https://github.com/JohnWayneeee/free-seo-mcp) | 11 | MIT | 2026-12-20 | Python 3.11+, `git clone` + `uv sync`, `uv run --directory … free-seo-mcp` (stdio) or `free-seo-mcp-http` | 19 tools: `suggest`, `expand_alphabet`, `expand_questions`, `expand_bofu` (vs/alternative/pricing), `expand_multilingual` (Google/YouTube/Bing/DDG autocomplete); `trends_compare/related/by_region`; `bing_keyword`, `bing_related_keywords`, `bing_keyword_history`; `gsc_query`; `estimate_volumes` (Trends ratio × anchor); `reddit_search`; `sitemap_urls`, `page_outline` | Autocomplete + Trends keyless; Bing needs free `FREE_SEO_BING_API_KEY`; GSC optional service account |
| [GroMarketing/keyword-planner-mcp](https://github.com/GroMarketing/keyword-planner-mcp) | 6 | MIT | 2026-10-05 | Node; `npx keyword-planner-mcp ideas "<seed>" --sort growth` (CLI + MCP) | Google Keyword Planner numbers: monthly volume, 24-month history, YoY, 3-mo trend, peak month, competition, top-of-page bid; ideas from seed/URL/site; read-only | Free Google Ads account (no spend) + developer token with **Basic or Standard** access ("Test-account tokens return no data") + OAuth refresh token |
| [googleads/google-ads-mcp](https://github.com/googleads/google-ads-mcp) (official) | 1,343 | Apache-2.0 | 2026-12-18 | Python 3.11+, `pipx run --spec "google-ads-mcp==X.Y.Z" google-ads-mcp` | Official Google Ads API MCP (GAQL reporting + guarded mutations) | Same Ads API credentials |
| [isiahw1/mcp-server-bing-webmaster](https://github.com/isiahw1/mcp-server-bing-webmaster) | 34 | MIT | 2026-12-23 | `npx -y @isiahw1/mcp-server-bing-webmaster@latest` | Bing Webmaster Tools API incl. keyword analysis | Free `BING_WEBMASTER_API_KEY` |
| [saurabhsharma2u/search-console-mcp](https://github.com/saurabhsharma2u/search-console-mcp) | 346 | MIT | 2026-12-20 | `npx search-console-mcp setup` | GSC + Bing Webmaster + GA4 + AdSense | OAuth / `BING_API_KEY` (own sites only) |
| [AminForou/mcp-gsc](https://github.com/AminForou/mcp-gsc) | 2,478 | MIT | 2026-12-09 | Python | Google Search Console queries/pages | OAuth; **own verified sites only** |
| [dataforseo/mcp-server-typescript](https://github.com/dataforseo/mcp-server-typescript) (official, v3) | 273 | Apache-2.0 | 2026-12-09 | `npx dataforseo-mcp-server@latest` (stdio) / `--mode http`; hosted `https://mcp.dataforseo.com/v3/mcp` (OAuth) | Keyword volume, Labs keyword ideas, SERP, Trends, Amazon/merchant data | `DATAFORSEO_LOGIN/PASSWORD`; paid PAYG |
| [every-app/open-seo](https://github.com/every-app/open-seo) | 31,293 | MIT | 2026-12-21 | Self-host (Cloudflare) or hosted $10/mo; exposes MCP + skills | Open-source Semrush/Ahrefs-style UI: keyword research etc. | **Needs DataForSEO key** (pay-per-use) — the app is free, the data is not |
| [hithereiamaliff/mcp-keywords-everywhere](https://github.com/hithereiamaliff/mcp-keywords-everywhere) | 11 | MIT | 2026-04-02 | MCP (runtime not checked) | Keywords Everywhere API | Paid credits |
| [chukhraiartur/seo-keyword-research-tool](https://github.com/chukhraiartur/seo-keyword-research-tool) | 168 | MIT | 2023-05-10 **STALE** | Python | Autocomplete + People Also Ask + Related Searches | Uses SerpApi under the hood for PAA — presume outdated |
| [sundios/people-also-ask](https://github.com/sundios/people-also-ask) | 142 | none | 2026-01-04 **STALE** | Python | PAA scraper | Scrapes Google SERP — fragile, no license |
| [pipeworx-io/mcp-wikiviews](https://github.com/pipeworx-io/mcp-wikiviews) | 0 | MIT | 2026-11-06 | Remote MCP `https://gateway.pipeworx.io/wikiviews/mcp` | Wikipedia pageview stats | none (third-party gateway that also injects ~30 shared meta-tools) |

- Google Ads API access tiers: "Explorer" tokens (launched Oct 2025, 2,880 ops/day) are "restricted from… keyword planning"; Basic access allows 15,000 operations/day and its permissible-use table includes keyword research (`KeywordPlanIdeaService`). Developer tokens were scheduled to sunset 9 Sep 2026 with access levels moving to the Google Cloud project; some brand-verified projects report Basic rejections. — [Explorer access announcement](https://developers.google.com/ads/blog/posts/2025/10/explorer-access-is-now-available-for); [access levels doc](https://developers.google.com/google-ads/api/docs/access-levels); [Feb 2026 update](https://developers.google.com/ads/blog/posts/2026/02/an-update-on-google-ads-api-developer)
- Bing Webmaster API `GetKeywordStats` returns weekly broad- and strict-match impression counts for a keyword (`q`, `country`, `language`); key is generated in Bing Webmaster Tools. — [analyticsedge reference](https://bing-webmaster-api.analyticsedge.com/getkeywordstats/); [Microsoft getting-started](https://learn.microsoft.com/en-gb/bingwebmaster/getting-started)
- DataForSEO: pay-as-you-go, $50 minimum top-up, no subscription, funds do not expire; a third-party explainer lists Google Ads search volume at about $0.06 per task of up to 1,000 keywords (Standard queue) / $0.09 Live as of Dec 2026. — [dataforseo.com/pricing](https://dataforseo.com/pricing); [apiserpent explainer](https://apiserpent.com/blog/dataforseo-pricing-explained)
- Wikimedia Pageviews API is public, free and keyless but requires a descriptive `User-Agent`; cited limits conflict (100–200 req/s, per-IP throttling observed lower). — [Wikimedia access policy](https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/documentation/access-policy.html); [Phabricator T219857](https://phabricator.wikimedia.org/T219857)
- Official Ahrefs MCP repo is archived ([ahrefs/ahrefs-mcp-server](https://github.com/ahrefs/ahrefs-mcp-server), 99★, archived, last push 2026-02-19); Semrush publishes skills for its hosted MCP ([semrush/skills](https://github.com/semrush/skills), Apache-2.0). Both need paid subscriptions. "Free Ahrefs data" MCPs such as [cnych/seo-mcp](https://github.com/cnych/seo-mcp) (259★, last push 2025-04-14, STALE) rely on scraping Ahrefs' free tools via captcha solvers — avoid.

### Inferences
- Recommended free ladder for "does anyone search for this?": (1) autocomplete expansion (`free-seo-mcp` or direct `curl` to suggest endpoints) → (2) Trends ratio vs an anchor keyword → (3) Bing impressions as an absolute anchor → (4) Google Keyword Planner via `keyword-planner-mcp` once Basic access is granted. Keyword Planner is the only free source of Google's own volume + CPC (CPC is a direct monetisation signal for ad-funded tool sites).
- GSC MCPs are irrelevant for *discovering* demand (own-site data only); useful later, once a tool site is live.
- If Basic access is refused, $50 of DataForSEO credit buys on the order of hundreds of thousands of keyword volumes — the cheapest "paid supplement" in this whole inventory.

### Gaps
- Whether Bing keyword-research methods require a verified site on the account was not confirmed.
- DataForSEO per-endpoint prices (Trends, Labs, Amazon) were not obtained from the official page (unreachable). 2026 saw both price increases and decreases reported by third parties — verify.
- Keywords Everywhere current credit pricing not found.

---

## 3. TikTok: official APIs, open-source scrapers/MCPs, TikTok Shop, paid fallbacks

### Takeaway
No official TikTok API is available for commercial trend research (Research API is non-commercial/academic; Commercial Content API is an EU-ad transparency tool), and free open-source scraping is brittle: it works for known videos/creators/comments but trend discovery, keyword search and TikTok Shop sit behind signatures, logins and "Security Check" walls. Treat TikTok as "free for spot checks, paid for systematic monitoring".

### Cited Findings

**Official**
- Research API: applicants must "be independent of commercial interests and able to conduct research on a not-for-profit or non-commercial basis"; approval is per research project. — [TikTok Research Tools](https://developers.tiktok.com/products/research-api); [Research API FAQ](https://developers.tiktok.com/docs/en/research-api-faq)
- Commercial Content API is offered to researchers by application to query the ads database; a 2026 third-party guide and an Apify actor describe the underlying Commercial Content Library as covering EU/EEA/Switzerland/UK ads only. — [TikTok newsroom](https://newsroom.tiktok.com/expanding-tiktoks-research-api-and-commercial-content-library?lang=en-150); [Commercial Content API page](https://developers.tiktok.com/products/commercial-content-api); [kamerozkan actor README](https://github.com/kamerozkan/tiktok-ad-library-scraper)
- Creative Center "Trends" still lists trending hashtags, songs, creators and videos by region and industry; TikTok's help article lists logging in as step one while Shopify says it is open without login (conflict). No official API. — [TikTok help: How to use Trends](https://ads.tiktok.com/help/article/how-to-use-trends); [Shopify blog](https://www.shopify.com/blog/tiktok-trend-discovery)
- TikTok is promoting "Market Scope" (first-party analytics incl. top searches by vertical / "Vertical Insights") for advertisers. — [TikTok Next 2026](https://ads.tiktok.com/business/en-US/next)

**Open-source inventory**

| Repo | Stars | License | Last push | Run | Data / tools | Auth | Reality |
|---|---|---|---|---|---|---|---|
| [Evil0ctal/Douyin_TikTok_Download_API](https://github.com/Evil0ctal/Douyin_TikTok_Download_API) (v5) | 22,120 | Apache-2.0 | 2026-12-06 | `docker compose up` (3 images); REST + CLI + MCP at `http://127.0.0.1:8000/mcp/` (streamable HTTP, bearer key) | TikTok as guest: post, profile, author's posts, comments + replies, sound and its posts, hashtag info, posts under a hashtag; keyword search needs imported login cookies ("post search refuses a guest outright, measured 2026-11-02"); **no TikTok trending board**. MCP tools: `parse_url`, `get_video`, `get_user`, `list_user_posts`, `list_comments`, `get_content_history`, `pool_status`, `download_media`, `transcribe_video`, `get_task_result` | none (self-minted guest identities); optional own cookies "at your own risk" | Best-maintained free option; headless browser mints identities. Sponsor is paid TikHub. The public demo is limited to 30 req/10 s. |
| [davidteather/TikTok-Api](https://github.com/davidteather/TikTok-Api) | 6,806 | MIT | 2026-11-28 | `pip install TikTokApi && python -m playwright install` | trending videos, hashtag, user, sound, search (Python async) | `ms_token` cookie recommended | README: `EmptyResponseException` "means TikTok is blocking the request and detects you're a bot… you may need a proxy". Datacenter IPs routinely blocked. |
| [yap-audio/tiktok-mcp](https://github.com/yap-audio/tiktok-mcp) | 77 | MIT | 2025-04-03 **STALE** | Poetry + Playwright | hashtag search, trending (wraps TikTokApi) | `ms_token`, proxy | Presume broken. |
| [Seym0n/tiktok-mcp](https://github.com/Seym0n/tiktok-mcp) | 216 | MIT | 2026-08-19 | local MCP (see README) | video subtitles/content and related lookups | **TikNeuron API key** | **Wrapper** for a paid service. |
| [techgokdeniz/tiktok-creative-center-api](https://github.com/techgokdeniz/tiktok-creative-center-api) (`npm i tiktok-discovery-api`) | 7 | none | 2026-12-06 | Node lib | Creative Center: popular hashtags, songs, creators, videos (71 countries), Top Ads, Top Ads by keyword | none | Only maintained free Creative Center client found; **no license**, tiny user base, reverse-engineered request signing. [souravjain540/tiktok-trends](https://github.com/souravjain540/tiktok-trends) (7★, 2024-10-07) is STALE. |
| [Q-Bukold/TikTok-Content-Scraper](https://github.com/Q-Bukold/TikTok-Content-Scraper) | 116 | NOASSERTION | 2026-09-29 | Python | metadata (90+ fields) for known video IDs / usernames | none | Needs IDs first — no discovery. |
| [yt-dlp/yt-dlp](https://github.com/yt-dlp/yt-dlp) | 217,819 | Unlicense | 2026-12-22 | CLI | per-video/per-user metadata + media | none | Metadata for known URLs only. |
| [omkarcloud/tiktok-shop-scraper](https://github.com/omkarcloud/tiktok-shop-scraper) | 10 | MIT | 2026-11-20 | `pip install -r requirements.txt && python run.py` (local REST) | TikTok Shop products, prices, stock, shops, best sellers | none locally; hosted RapidAPI free plan 1,000 calls/mo | Claims "unlimited free"; "TikTok Shop answers US addresses only… anywhere else, use a US datacenter proxy". |
| [2scraper/tiktok-shop-scraper](https://github.com/2scraper/tiktok-shop-scraper) | 8 | MIT | 2026-12-02 | Python | product page: price, discount, units sold, rating, seller stats | needs paid scraping-browser | README measurement 2026-09-22: curl and headless/headful Chromium on datacenter **and US residential** all got "Security Check"; only a paid 2Captcha Scraping Browser with a pre-warmed profile was served — contradicts omkarcloud's claim. |
| [afterexam/tiktok-shop-scraper](https://github.com/afterexam/tiktok-shop-scraper) | 6 | MIT | 2026-10-13 | Node | offline X-Bogus/_signature signer for TikTok Shop US search | none | Reverse-engineering of anti-bot signatures — highest ToS/legal exposure. |
| [Buer2333/tiktok-shop-mcp](https://github.com/Buer2333/tiktok-shop-mcp) | 16 | MIT | 2026-12-14 | MCP | 42 tools on the official TikTok Shop Partner API | seller app credentials | **Own shops only** — not market research. |

**Paid fallbacks (rough prices)**
- ScrapeCreators: official CLI/MCP ([ScrapeCreators/scrapecreators-cli](https://github.com/ScrapeCreators/scrapecreators-cli), 42★, no license, `npm i -g @scrapecreators/cli`, hosted MCP `https://api.scrapecreators.com/mcp`) and skills pack ([ScrapeCreators/social-media-research-skills](https://github.com/ScrapeCreators/social-media-research-skills), 10,047★, MIT, `npx skills add ScrapeCreators/social-media-research-skills`, includes `trend-discovery`, `comment-mining`, `ad-library-teardown`). Pricing: $47 per 25,000 credits (≈$1.88/1k requests), credits never expire, 100 free credits — [ScrapeCreators PAYG blog](https://scrapecreators.com/blog/pay-as-you-go-social-media-scraping-api); the CLI README instead says new accounts get 10,000 free API calls (conflict).
- TikHub: about $0.001 per request, some endpoints up to $0.01 (third-party comparison). — [socialcrawl.dev comparison](https://www.socialcrawl.dev/blog/best-tiktok-data-apis-2026)
- Apify: a TikTok trends actor is listed at $11 per 1,000 results (the search summary attributes this to `clockworks/tiktok-trends-scraper`; exact listing URL not confirmed); cheaper community actors from $0.25/1k. — [Apify pricing page](https://apify.com/pricing); [Apify listing at $0.25/1k](https://apify.com/dami_studio/tiktok-scraper)
- Bright Data MCP has TikTok structured scrapers inside its 5,000 free requests/month. — [brightdata/brightdata-mcp](https://github.com/brightdata/brightdata-mcp)
- TikTok Shop analytics SaaS (all *estimate* sales from public signals): Kalodata ≈ $46–59/mo, FastMoss ≈ $99/mo, EchoTik from $9.90/mo (vendor claim). — [creatify Kalodata pricing](https://creatify.ai/id/blog/kalodata-pricing-plans-and-what-you-ll-actually-pay-in-2026); [SmartScout comparison](https://smartscout.com/blog/tiktok-shop-analytics-tools); [EchoTik blog](https://www.echotik.live/blog/echotik-review/)

### Inferences
- Realistic free path: (a) Creative Center trends via `tiktok-discovery-api` or manual export for hashtag/product-category momentum; (b) self-hosted Evil0ctal v5 for comment mining on videos found in (a); (c) `yt-dlp` for metadata. Expect breakage every few weeks; run from a residential/US IP.
- TikTok Shop sales/“units sold” at scale is **not realistically free**: two independent READMEs describe signature + Security Check defences, and the only cheap dependable sources are paid (EchoTik/Kalodata or an Apify/ScrapeCreators actor).
- Cheapest robust paid supplement for Codex: ScrapeCreators MCP/skills (PAYG, no expiry) or Apify free $5 credit for low-volume weekly pulls.

### Gaps
- Whether Creative Center still exposes "Top Products" and whether it now forces login could not be confirmed (sources conflict; no primary page reachable).
- `tiktok-discovery-api` current working status is unverified (7 stars, no issues reviewed).
- Official TikHub pricing page not seen.

---

## 4. Amazon: official APIs, open-source scrapers/MCPs, cheap paid data, free signals and review datasets

### Takeaway
Amazon's official product API is now the Creators API (PA-API 5.0 deprecated in 2026) and is gated behind 10 qualifying affiliate sales per 30 days, so it is not a free research source for a newcomer. Free signals that do work: the keyless autocomplete endpoint, public Best Sellers / Movers & Shakers pages via a local open-source scraper (`omkarcloud/amazon-scraper`), and the 571M-review McAuley dataset for offline pain-point mining; Keepa (€49/mo) is the best-value paid add-on.

### Cited Findings

**Official**
- "PA-API will be deprecated on May 15th, 2026"; the Creators API is the supported successor, uses OAuth 2.0 with new credentials created in Associates Central (old AWS keys do not work). — [Amazon PA-API deprecation notice](https://affiliate-program.amazon.com/creatorsapi/docs/en-us/paapiv5-deprecation); [dev.to auth-layer write-up](https://dev.to/th3nate/amazon-pa-api-v5-is-shutting-down-april-30-2026-here-is-what-changes-at-the-auth-layer-22ek)
- Creators API eligibility: account "must have made 10 qualified sales in the trailing 30 days"; otherwise HTTP 403 `AssociateNotEligible`; limits expressed in TPS (figures not published); `SearchItems`, `GetItems` operations. — [Creators API docs](https://affiliate-program.amazon.com/creatorsapi/docs/); [API rates](https://affiliate-program.amazon.com/creatorsapi/docs/en-us/concepts/api-rates)
- Open-source Creators API clients exist: [sergioteula/python-amazon-paapi](https://github.com/sergioteula/python-amazon-paapi) (287★, MIT, 2026-09-16), [hakanensari/vacuum](https://github.com/hakanensari/vacuum) (561★, MIT, Ruby).
- SP-API MCPs ([mansournorouzi/amazon-sp-mcp](https://github.com/mansournorouzi/amazon-sp-mcp), 53★, no license, 2026-10-17) cover a seller's own Seller Central data only.

**Open-source / low-cost inventory**

| Repo | Stars | License | Last push | Run | Data | Auth / cost | Reality |
|---|---|---|---|---|---|---|---|
| [omkarcloud/amazon-scraper](https://github.com/omkarcloud/amazon-scraper) | 296 | MIT | 2026-12-22 | `git clone` → `pip install -r requirements.txt` → `python run.py` → `curl "http://localhost:8000/products/details?product=<ASIN>"` | Local REST API: product details (price, BSR, `bought_past_month`, variants), search, `/products/reviews` (top reviews + histogram + "Customers say"), `/best-sellers` (Top 100 Best Sellers, New Releases, Movers & Shakers, Most Wished For, Deals), 23 marketplaces | none locally ("unlimited"); hosted plugin/MCP: 1,000 free calls/month (Omkar Cloud sign-in) | Only maintained free scraper that covers best-seller/movers lists. Not an MCP locally — Codex calls it via `curl`. README does not disclose block rates; Amazon CAPTCHAs datacenter IPs. |
| [tducret/amazon-scraper-python](https://github.com/tducret/amazon-scraper-python) | 880 | MIT | 2026-11-23 | `pip3 install -U amazonscraper`; CLI `amazon2csv.py` | search → title, rating, review count CSV | none | Simple search-only; brittle. |
| [drawrowfly/amazon-product-api](https://github.com/drawrowfly/amazon-product-api) | 785 | none | 2024-07-05 **STALE** | Node CLI | search, reviews | none | Presume broken. |
| [apiguru-app/amazon-scraper-v2](https://github.com/apiguru-app/amazon-scraper-v2) | 253 | Apache-2.0 | 2026-11-28 | `codex mcp add apiguru --url https://mcp.apiguru.app/mcp`; `uvx apiguru-mcp` / `npx -y apiguru-mcp` | 12 MCP tools: product, offers, reviews, search, best sellers, deals, seller; 20 marketplaces | **Wrapper**: 3 free calls/day keyless; free key = 100 requests, then paid | Hosted API, repo is client/docs. |
| [pangolinfo/amazon-scraper-api](https://github.com/pangolinfo/amazon-scraper-api) | 62 | MIT | 2026-12-12 | parsers + hosted API/MCP | product, keyword SERP (incl. sponsored flags), Best Sellers, New Releases | **Wrapper**: 60 free credits/month | Open parser is local-HTML only. |
| [everyinfra/everyinfra-agent-plugins](https://github.com/everyinfra/everyinfra-agent-plugins) | 2,180 | Apache-2.0 | 2026-12-23 | remote MCP `https://api.everyinfra.com/mcp` | 10 unified MCP tools over "1,595 data APIs across 156 platforms" incl. Amazon, TikTok | **Wrapper**: prepaid key from $10 | Paid aggregator. |
| [cosjef/keepa_MCP](https://github.com/cosjef/keepa_MCP) | 92 | MIT | 2026-02-11 **STALE (10 mo)** | local clone, configured by path (see README) | 10–11 tools incl. `keepa_search_deals`, `keepa_best_sellers`, product history, token status | `KEEPA_API_KEY` (paid) | Thin wrapper over a stable API, so staleness is low-risk. Python alt: [akaszynski/keepa](https://github.com/akaszynski/keepa) (324★, Apache-2.0, 2026-10-30). |
| [oxylabs/amazon-scraper](https://github.com/oxylabs/amazon-scraper) | 3,420 | none | 2026-12-09 | docs for paid API | search, product, reviews, best sellers | Oxylabs account (free trial) | Marketing repo. |
| [rigwild/mcp-server-amazon](https://github.com/rigwild/mcp-server-amazon) | 68 | MIT | 2026-07-25 | Node | product search + purchase using your logged-in cookies | own Amazon cookies | Shopping agent, not research; account-risk. |
| [purahmanian/junglescout-mcp](https://github.com/purahmanian/junglescout-mcp) | 0 | MIT | 2026-06-07 | MCP | keyword volume, sales estimates (Jungle Scout Developer API) | paid JS plan with API access | Unofficial. |

- Keepa API: entry plan €49/month for 20 tokens/minute (unused tokens expire after 60 min); product = 1 token/ASIN, Best Sellers list = 50 tokens; no free API tier; separate from the €29 Keepa Pro subscription. — [RevenueGeeks Keepa pricing](https://revenuegeeks.com/keepa-pricing/); [Nexscope Keepa API guide](https://www.nexscope.ai/blog/keepa-api-guide)
- Jungle Scout's official MCP is tied to the enterprise "Cobalt" product (demo/qualification required, no public price); standard plans start around $29–49/month per aggregators. — [Jungle Scout MCP](https://www.junglescout.com/products/jungle-scout-mcp/); [Capterra](https://www.capterra.com/p/249574/Jungle-Scout/pricing/)
- Amazon autocomplete: `https://completion.amazon.com/api/2017/suggestions?mid=ATVPDKIKX0DER&alias=aps&prefix=<kw>` is keyless in practice but undocumented/unofficial. — [gist documenting the endpoint](https://gist.github.com/odrianoaliveira/090ac57a0502604f672c03e87782966e); [SerpApi's paid equivalent](https://serpapi.com/amazon-autocomplete-api)
- Amazon Reviews 2023 (McAuley Lab): 571.54M reviews, 33 categories, interactions May 1996–Sep 2023, with item metadata; hosted on Hugging Face. — [HF dataset card](https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023/blob/main/README.md?code=true); processing scripts [hyp1231/AmazonReviews2023](https://github.com/hyp1231/AmazonReviews2023) (323★, MIT, 2025-03-11)
- Oxylabs' classic MCP exposes `amazon_search_scraper` / `amazon_product_scraper` but "Web Scraper API is currently available to existing customers only"; new users are pointed to [oxylabs/web-api-mcp](https://github.com/oxylabs/web-api-mcp) (131★, MIT, 2026-12-18). — [oxylabs/oxylabs-mcp](https://github.com/oxylabs/oxylabs-mcp) (107★, MIT)

### Inferences
- Free workflow for cross-border e-commerce: autocomplete (demand phrasing) → local `omkarcloud/amazon-scraper` for Best Sellers / Movers & Shakers / `bought_past_month` (run on a residential IP, low volume) → McAuley dataset for 1–3★ review mining by category (data ends Sep 2023, so it shows chronic pain points, not this quarter's).
- Fresh reviews at scale are the hard part: Amazon gates full review pages behind login, so free tools only return the "top reviews" on the product page. Budget a paid source (Bright Data free 5k requests, Apify, or Oxylabs) if recent review mining matters.
- Keepa at €49/mo is the best price/performance for historical BSR and price curves (i.e. proving a product is *rising*), which no free source provides.

### Gaps
- No evidence on how often the omkarcloud local scraper is blocked from cloud IPs.
- Dataset licence for Amazon Reviews 2023 was not confirmed (check the HF card; academic datasets often carry research-use expectations).
- Helium 10 MCP: nothing found. Rainforest API pricing not researched.
- Whether the PA-API endpoint was actually switched off on 15 May 2026 was not verified (third-party sources also cite 30 Apr 2026).

---

## 5. Etsy and Gumroad (digital products)

### Takeaway
Etsy's Open API v3 is free but access has tightened (new apps are "Seller Apps" for your own shop; new Personal Apps can no longer be created) and it exposes no per-listing sales, while scraping Etsy without a paid unblocker is not feasible (DataDome rejects datacenter IPs). Gumroad's official API covers only your own products; discovery data exists only through unofficial/Apify scrapers.

### Cited Findings
- Etsy rate limits are per API key, enforced as QPS and QPD with 429 + `retry-after`; commonly cited defaults 10 QPS / 10,000 per day, with 5 QPS / 5,000 per day reported for a pending app; Etsy says limits can change. — [Etsy rate limits doc](https://developer.etsy.com/documentation/essentials/rate-limits/); [etsy/open-api discussion #1387](https://github.com/etsy/open-api/discussions/1387)
- Etsy developer docs (via search summary): new apps are created as Seller Apps (for your own shop); creating new Personal Apps is no longer available (existing ones keep working); Commercial Access can only be requested by developers who already hold an approved Personal App. — [Etsy Open API v3 documentation](https://developer.etsy.com/documentation)
- Listing search supports `keywords` and `sort_on` parameters (e.g. `…/shops/{shop_id}/listings/active?keywords=ring&sort_on=score`), per a third-party connector guide; sources disagree on whether `findAllListingsActive` is `/v3/application/listings/active` or shop-scoped. — [withone.ai Etsy connector guide](https://www.withone.ai/knowledge/etsy/conn_mod_def%3A%3AGMUoZnnJasE%3A%3AEJppdac0TMCM4hDAtaz0lQ); [gordonturner/etsy-open-api-client](https://github.com/gordonturner/etsy-open-api-client)

| Repo | Stars | License | Last push | Run | Tools | Auth | Reality |
|---|---|---|---|---|---|---|---|
| [aserper/etsy-mcp](https://github.com/aserper/etsy-mcp) | 18 | MIT | 2026-12-09 | Docker `ghcr.io/aserper/etsy-mcp:latest` (stdio) | 37 tools on Open API v3 incl. `search_listings`, `get_listing`, `get_listings_by_shop`, reviews, shop data; OAuth2 PKCE | `ETSY_API_KEY` (keystring) + OAuth | Best open Etsy MCP with a buyer-side `search_listings`; depends on getting an API key approved. |
| [georgejeffers/etsy-mcp-server](https://github.com/georgejeffers/etsy-mcp-server) | 14 | MIT | 2026-12-22 | MCP | read own shop, create drafts | Etsy key | Seller-ops, not research. |
| [Bl0ck154/etsy-seller-mcp-hub](https://github.com/Bl0ck154/etsy-seller-mcp-hub) | 4 | MIT | 2026-12-01 | self-hosted | 79 tools, OAuth, inventory/order reports | Etsy key | Seller-ops. |
| [administrativetrick/etsy-mcp-server](https://github.com/administrativetrick/etsy-mcp-server) | 22 | MIT | 2025-12-12 **STALE** | MCP | search Etsy info | Etsy key | Presume outdated. |
| [2scraper/etsy-scraper](https://github.com/2scraper/etsy-scraper) | 10 | MIT | 2026-11-27 | Python | search/category/shop/listing → title, price, shop, rating, ad flag | needs paid Scraping Browser API | README measurements (2026-09-09): "Etsy is behind DataDome, and it refuses datacentre addresses outright"; Playwright via US residential → HTTP 403; only a paid 2Captcha Scraping Browser returned 200. |
| [GeminiGeorge22/etsy-sales-mcp](https://github.com/GeminiGeorge22/etsy-sales-mcp) | 3 | MIT | 2026-12-22 | stdio proxy to Apify hosted MCP | Etsy search rows + shop sales counters/velocity | Apify token; pay-per-event actors | **Wrapper** for the author's paid Apify actors. |
| [oxylabs/etsy-scraper](https://github.com/oxylabs/etsy-scraper) | 137 | none | 2026-12-11 | docs | — | paid Oxylabs | Marketing repo. |
| [iScale-Builders/iscale-etsy](https://github.com/iScale-Builders/iscale-etsy) | 23 | MIT | 2026-07-26 | Chrome extension (local-first) | batch scrape jobs, search-results capture in your own browser session | none | Runs in a real logged-in browser, so it sidesteps DataDome, but is not headless/Codex-drivable. |

- Etsy SEO SaaS prices: eRank free plan (5 keyword lookups/day), paid from about $5.99/month; EverBee free "Hobby" plan, paid about $19.99–29.99/month; Alura from about $11.99/month. — [ListifyAI alternatives](https://www.listifyai.net/alternatives); [Outfy Etsy SEO tools](https://www.outfy.com/blog/etsy-seo-tools/); [Alura vs EverBee](https://www.alura.io/vs/everbee)
- Bright Data's MCP lists Etsy among stores with structured product/search scrapers (inside the 5,000 free requests/month). — [brightdata/brightdata-mcp](https://github.com/brightdata/brightdata-mcp)
- Gumroad's official API (v2, `https://api.gumroad.com`) is described as managing products, sales and licences. — [Gumroad API overview (antiwork/gumroad docs)](https://www.mintlify.com/antiwork/gumroad/api/overview)
- Gumroad Discover data is obtained by third-party scrapers from "Gumroad's discover/search JSON API and product-page JSON"; pages are an Inertia.js app with data embedded in a `data-page` blob; results exclude direct-link-only products and ranking is non-deterministic. — [Apify memo23/gumroad-scraper](https://apify.com/memo23/gumroad-scraper.md); [Apify devilscrapes actor](https://apify.com/devilscrapes/gumroad-product-scraper.md)
- GitHub has no credible open-source Gumroad discover scraper: top results have 0–2 stars and most have no license (e.g. [vran-sen/gumroad-scraper](https://github.com/vran-sen/gumroad-scraper), 2★, last push 2025-11-27).

### Inferences
- **Etsy: free is only feasible via the official API** (if a key can still be obtained under the Seller App regime) and it yields listings, prices, tags, favourites/views-type engagement and shop-level counters — not per-listing sales. Sales estimates require eRank/EverBee/Alura (cheap) or a paid scraper actor.
- **Gumroad: free is feasible only at hobby scale** (hand-rolled fetch of Discover pages' embedded JSON, or the Apify free $5 credit). Public sales counts are shown only when the creator enables them, so sizing is inherently patchy.
- For the "digital products" direction, cheaper proxies for demand are Google/Pinterest/Etsy autocomplete + Trends + eRank's free 5 lookups/day, with Etsy API for competition counts.

### Gaps
- Could not confirm whether a new Seller App key may call public endpoints such as `findAllListingsActive`, nor exact listing field names (`num_favorers`, `views`) — developer.etsy.com was unreachable.
- No public Gumroad dataset found. Lemon Squeezy / Payhip / Creative Market signals were not researched (no open tools surfaced).
- Etsy ToS prohibits scraping; the API terms restrict commercial redistribution — legal review needed before storing Etsy data in a product.

---

## 6. Upwork / Fiverr and other freelance-demand signals (automation-services direction)

### Takeaway
Upwork killed RSS in August 2024, gates its GraphQL API behind an application, and launched an official free remote MCP in August 2026 that is built for hiring/job-seeking workflows on your own account rather than market-wide monitoring. Open-source Upwork tools all automate a logged-in browser (account-ban and ToS risk). For bulk, clean, free demand signals use Freelancer.com's official API, RemoteOK's public JSON, WWR/Remotive RSS and JobSpy.

### Cited Findings
- Upwork "stopped supporting RSS feeds after August 20, 2024". — [Upwork support: RSS deprecation](https://support.upwork.com/hc/en-us/articles/52052528243731-RSS-deprecation)
- Official Upwork MCP server announced 10 Aug 2026: hosted at `https://mcp.upwork.com/mcp` (no local install, OAuth), available "for every Upwork client and freelancer, at no additional cost", works with Claude, ChatGPT, Cursor and Codex (app + CLI); capabilities: search talent, post jobs, manage contracts, account answers. — [Upwork MCP page](https://www.upwork.com/ai/mcp); [Upwork press release](https://www.upwork.com/press/releases/upwork-talent-is-now-everywhere-ai-works)
- A vendor blog states Upwork's API & MCP terms prohibit using the official surface to enumerate or continuously monitor Upwork's content corpus, and that GraphQL API access is a selective partner application (secondary source). — [UpHunt: Upwork job scraper in 2026](https://uphunt.io/blog/upwork-job-scraper-2026); [Snipework: Upwork RSS is dead](https://snipework.com/blog/upwork-rss-feed-2026)

| Repo | Stars | License | Last push | Run | What | Auth | Reality |
|---|---|---|---|---|---|---|---|
| [vanooo/upwork-mcp](https://github.com/vanooo/upwork-mcp) | 73 | NOASSERTION | 2026-03-06 **STALE** | Python `uv run upwork-mcp --login` | MCP: search jobs, proposals, messages via Chrome DevTools Protocol on your real Chrome profile | your Upwork login (manual Cloudflare checkbox) | Uses your account; ban risk; stale. |
| [richardadonnell/Upwork-Job-Scraper](https://github.com/richardadonnell/Upwork-Job-Scraper) | 46 | GPL-3.0 | 2026-12-08 | Chrome/Firefox MV3 extension | polls a saved-search URL in a hidden tab, sends new jobs to a webhook | your logged-in browser | Most practical free feed: webhook → local file/DB that Codex reads. Not headless. |
| [roperi/UpworkScraper](https://github.com/roperi/UpworkScraper) | 71 | MIT | 2026-12-03 | Python + Selenium + SQLite | scrapes your "Best Matches" | login; visible browser for Turnstile/2FA | Personal feed only. |
| [furkankoykiran/upwork-mcp](https://github.com/furkankoykiran/upwork-mcp) | 2 | MIT | 2026-12-21 | MCP | official GraphQL API: job search, proposals | approved Upwork API key | Legit but needs API approval. |
| [janglewood/upwork-mcp-jobs-monitor](https://github.com/janglewood/upwork-mcp-jobs-monitor), [drharunyuksel/upwork-mcp-job-dashboard](https://github.com/drharunyuksel/upwork-mcp-job-dashboard) | 16 / 2 | MIT | 2026-09-08 / 2026-08-25 | skills/dashboards on top of the official Upwork MCP connector (the latter includes a Codex skill) | job postings matching a profile | Upwork account OAuth | Shows the official MCP can return job postings for a freelancer profile. |
| [asaniczka/Upwork-Job-Scraper](https://github.com/asaniczka/Upwork-Job-Scraper) | 34 | none | 2026-04-11 | — | "archiving of all Upwork jobs" | — | No license; unverified. |
| [KyuRish/mcp-server-for-fiverr-unofficial](https://github.com/KyuRish/mcp-server-for-fiverr-unofficial) | 18 | MIT | 2026-10-20 | `uvx fiverr-mcp-server` | search public gig listings, gig details/reviews, seller profiles | none | Built-in 2 s rate limit + fingerprint rotation; README: "web scraping may violate Fiverr's Terms of Service", personal use only. Only Fiverr tool found. |
| [speedyapply/JobSpy](https://github.com/speedyapply/JobSpy) | 5,128 | MIT | 2026-11-20 | `pip install -U python-jobspy` | LinkedIn, Indeed, ZipRecruiter, Glassdoor, SEEK, Naukri etc. → DataFrame | none | "Indeed is the best scraper currently with no rate limiting"; LinkedIn 429s on bursts; **no Upwork/Fiverr**. |
| [borgius/jobspy-mcp-server](https://github.com/borgius/jobspy-mcp-server) | 138 | none | 2026-03-13 **STALE** | Node + local JobSpy | MCP wrapper | none | No license; alt [chinpeerapat/jobspy-mcp-server](https://github.com/chinpeerapat/jobspy-mcp-server) (6★, MIT, 2026-08-20). |
| [freelancer/freelancer-sdk-python](https://github.com/freelancer/freelancer-sdk-python) | 88 | LGPL-3.0 | 2026-12-12 | Python SDK | official Freelancer.com API (projects search etc.) | OAuth token (free developer account) | Official and ToS-clean. |

- RemoteOK's `/api` JSON feed is public and keyless; terms (first element of the feed) require a follow link back and naming Remote OK as source. — [Apify actor description quoting the terms](https://apify.com/retrainmap/remoteok-jobs.md)
- We Work Remotely offers public RSS with attribution, but its API terms say scraping/storing data is prohibited (conflict); Remotive also has a public RSS feed. — [WWR RSS page](https://weworkremotely.com/remote-job-rss-feed); [WWR API terms](https://weworkremotely.com/api-terms-and-guidelines); [Remotive RSS](https://remotive.com/remote-jobs/rss-feed)

### Inferences
- **Systematic free monitoring of Upwork's whole marketplace is not realistically feasible within ToS.** Feasible free options: (1) the official MCP for ad-hoc queries on your own account (within terms, low volume); (2) the browser-extension → webhook pattern for a handful of saved searches (your own session; still contrary to Upwork's automation rules — keep volume human-like).
- For "what automation work are people paying for", Freelancer.com's official API is the cleanest bulk proxy (project titles, budgets, skills, bid counts), complemented by Fiverr gig search (supply-side price points) and Reddit (handled by another researcher).
- Paid supplement: Apify Upwork job actors (pay-per-result) if a market-wide sample is essential.

### Gaps
- Upwork's API & MCP terms were not read first-hand (only via vendor blogs); exact tool list of the official MCP not obtained.
- Freelancer.com API: whether project search works without OAuth and its rate limits were not confirmed.
- No maintained open-source Upwork scraper that works without a logged-in account was found.

---

## 7. Ad libraries and Shopify/DTC store intelligence

### Takeaway
Ad-library signals are the most accessible "who is spending money on this" data: Google's Ads Transparency Center and Meta's Ad Library both have maintained keyless open-source MCPs, and Meta's official API is free after identity verification (full non-political coverage only for EU-delivered ads). Shopify stores expose a public `/products.json` catalogue and, since 2026, a UCP MCP endpoint.

### Cited Findings

| Repo | Stars | License | Last push | Run | Tools | Auth | Reality |
|---|---|---|---|---|---|---|---|
| [block-town/google-ads-transparency-mcp](https://github.com/block-town/google-ads-transparency-mcp) | 16 | MIT | 2026-09-09 | `uvx google-ads-transparency-mcp` | `search_advertiser_by_domain`, `search_advertisers`, `get_ads`, `get_ad_detail`, `compare_advertisers`, `advertiser_summary`, `fetch_ad_creative`, `download_ad_creatives` | none ("No API key. No paid service. No browser required.") | Reverse-engineers Google's internal RPC endpoints; back-off built in; raises `AdsTransparencyBlocked` when the IP is blocked (blocks are per address). |
| [promisingcoder/MetaAdsCollector](https://github.com/promisingcoder/MetaAdsCollector) | 142 | MIT | 2026-12-15 | `pip install "meta-ads-collector[mcp]"`; CLI + Python + MCP | search ads by keyword/country/status, monitor, export CSV/JSON, media download, proxy profiles | none ("No Meta API key is required") | Scrapes the public Ad Library web app; "individual ads may lack spend, impressions, media, or audience details". Violates Meta's automated-access terms. |
| [Paularossi/AdDownloader](https://github.com/Paularossi/AdDownloader) | 37 | GPL-3.0 | 2026-07-06 | Python CLI | official Meta Ad Library API download + analytics | Meta access token (identity-verified) | ToS-clean; README: API covers political/issue ads and "ads of any type that were delivered to the European Union during the past year"; EU ads carry estimated impressions/reach. |
| [facebook-ad-library-scraper (minimaxir)](https://github.com/minimaxir/facebook-ad-library-scraper) | 146 | MIT | 2019-11-11 **STALE** | Python | official API | token | Obsolete. |
| [thedavidquan01/ad-library-mcp](https://github.com/thedavidquan01/ad-library-mcp) | 1 | none | 2026-05-25 | self-host (Fly.io) | Meta + Google + Instagram + TikTok + YouTube ad/content search, `analyze-creatives` | **ScrapeCreators key** (+ optional Gemini) | Wrapper. |
| [Ryze-AI-Adgent/meta-ad-library-mcp](https://github.com/Ryze-AI-Adgent/meta-ad-library-mcp) | 139 | MIT | 2026-12-03 | Claude skills | compare *captured* Ad Library creatives | — | Skills over exported data, not a collector. |
| [zhaoheng588-tech/shopify-scout](https://github.com/zhaoheng588-tech/shopify-scout) | 4 | MIT | 2026-08-16 | `pip install requests`; Python script | full catalogue via `/products.json` (250/page): prices, variants, compare-at, tags; keyword filter | none | Simple and dependency-light. |
| [hasnain-360/shopify-products-json-scraper](https://github.com/hasnain-360/shopify-products-json-scraper) | 0 | MIT | 2026-12-06 | one Python file, no deps | products → CSV | none | — |
| [HasData/shopify-mcp](https://github.com/HasData/shopify-mcp) | 5 | MIT | 2026-12-08 | `npx`/`uvx` → hosted | 2 tools: collections, products of any store | HasData key; 1,000 free credits/mo ≈ 100 calls | Wrapper. |

- Meta Ad Library API (`ads_archive`): `ad_type` defaults to `ALL`; "ads that did not reach any location in the EU will only return if they are about social issues, elections or politics"; such ads are kept 7 years. — [Meta ads_archive reference](https://developers.facebook.com/docs/graph-api/reference/ads_archive/); [Meta Ad Library tools](https://transparency.meta.com/researchtools/ad-library-tools)
- Access requires a one-time personal identity verification (government ID, country, typically 1–3 business days) on a personal account before the API returns data. — [Supermetrics connection guide](https://docs.supermetrics.com/docs/meta-ad-library-connection-guide)
- TikTok's ad library (Commercial Content Library) covers EU/EEA/Switzerland/UK; available scrapers are paid Apify actors. — [kamerozkan/tiktok-ad-library-scraper](https://github.com/kamerozkan/tiktok-ad-library-scraper); Creative Center Top Ads via [tiktok-discovery-api](https://github.com/techgokdeniz/tiktok-creative-center-api)
- Shopify removed the catalog/cart tools on `https://{shop}/api/mcp`; storefront catalog tools now live at `https://{store-domain}/api/ucp/mcp` (`search_catalog`, `lookup_catalog`, `get_product`), authenticated by an agent-profile URL in request metadata (no API key); Shopify also runs a Global Catalog. — [Shopify: migrate from Storefront MCP](https://shopify.dev/docs/apps/build/storefront-mcp/servers/storefront); [Storefront Catalog docs](https://shopify.dev/docs/agents/catalog/storefront-catalog); [Global Catalog](https://shopify.dev/docs/agents/catalog/global-catalog)

### Inferences
- An ad that has been running for months is one of the best free proxies for a profitable offer. A sensible free combo: Google Ads Transparency MCP (by competitor domain) + Meta Ad Library (official API for EU/UK-targeted DTC brands, keyless collector for US) + `/products.json` diffs over time (new SKUs, price moves, sold-out variants) for the same brands.
- `/products.json` gives catalogue and price, not sales; "best-selling" ordering (`/collections/all?sort_by=best-selling`) is the usual free rank proxy, but that needs HTML fetching.
- For US-only non-political Meta ads there is **no official API coverage** — it is scraper-or-paid (ScrapeCreators, Apify at roughly $0.3–4 per 1,000 ads per [Apify listings](https://apify.com/bovi/meta-ads-library-scraper.md)).

### Gaps
- Meta Ad Library API rate limits and whether UK-delivered ads are treated like EU ads were not confirmed (developers.facebook.com unreachable).
- `/products.json` rate limits/pagination ceiling and the share of stores that disable it were not sourced.
- No evidence on block rates of the Google Ads Transparency MCP from cloud IPs.

---

## 8. Aggregator MCPs (the "paid supplement" layer)

### Takeaway
Apify and Bright Data are the two aggregator MCPs worth wiring into Codex because both have recurring free allowances ($5 credit/month; 5,000 requests/month) and cover exactly the platforms where free scraping fails (TikTok, Amazon reviews, Etsy, Upwork). SerpApi (250 free searches/month) and DataForSEO ($50 PAYG) cover Google-side data; ScrapeCreators is the cheapest pay-as-you-go for social/ad libraries.

### Cited Findings

| Server | Repo (stars / license / push) | Connect from Codex | Free allowance | Paid | Relevant coverage |
|---|---|---|---|---|---|
| Apify MCP | [apify/apify-mcp-server](https://github.com/apify/apify-mcp-server) (22,229 / MIT / 2026-12-23); skills [apify/agent-skills](https://github.com/apify/agent-skills) (2,550 / none) | Remote `https://mcp.apify.com` (OAuth or `Authorization: Bearer <APIFY_TOKEN>`); local stdio `@apify/actors-mcp-server`; `?tools=<actor>` pins actors; official Codex plugin | Free plan: $5/month platform credit, no card — [apify.com/pricing](https://apify.com/pricing) | Starter $19/mo; actors priced per result (examples above) | Thousands of actors: TikTok, TikTok Shop, Amazon, Etsy, Gumroad, Upwork, Meta Ad Library, Google Trends |
| Bright Data MCP | [brightdata/brightdata-mcp](https://github.com/brightdata/brightdata-mcp) (2,813 / MIT / 2026-12-23) | Remote `https://mcp.brightdata.com/mcp?token=<TOKEN>` or `npx @brightdata/mcp` | "5,000 free requests per month", renews monthly, no card; requests stop when exhausted — [README](https://github.com/brightdata/brightdata-mcp); [pricing](https://brightdata.com/pricing/mcp-server) | pay-as-you-go beyond free tier | Web Unlocker + structured scrapers (`search_scrapers` → `get_scraper_details` → `run_scraper`) for Amazon, Walmart, eBay, Etsy, TikTok, Instagram, etc. |
| SerpApi MCP | [serpapi/serpapi-mcp](https://github.com/serpapi/serpapi-mcp) (199 / MIT / 2026-12-23) | `codex mcp add serpapi --url https://mcp.serpapi.com/mcp --bearer-token-env-var SERPAPI_API_KEY` | 250 searches/month, 50/hour — [serpapi.com/pricing](https://serpapi.com/pricing) | $25/mo per 1,000; $75/mo per 5,000 | Google Trends, Google autocomplete/PAA, Amazon search/autocomplete, eBay, YouTube |
| DataForSEO MCP | [dataforseo/mcp-server-typescript](https://github.com/dataforseo/mcp-server-typescript) (273 / Apache-2.0 / 2026-12-09) | `npx dataforseo-mcp-server@latest`; remote `https://mcp.dataforseo.com/v3/mcp` | none recurring found | PAYG, $50 minimum top-up — [pricing](https://dataforseo.com/pricing) | Keyword volume/CPC, Trends, SERP, Amazon/merchant |
| ScrapeCreators | [scrapecreators-cli](https://github.com/ScrapeCreators/scrapecreators-cli) (42 / none / 2026-12-22); [skills](https://github.com/ScrapeCreators/social-media-research-skills) (10,047 / MIT / 2026-12-11) | `scrapecreators agent add codex`; MCP `https://api.scrapecreators.com/mcp`; `npx skills add ScrapeCreators/social-media-research-skills` | 100 free credits (blog) vs "10,000 free API calls" (CLI README) — conflict | $47 / 25k credits, never expire — [blog](https://scrapecreators.com/blog/pay-as-you-go-social-media-scraping-api) | 180+ endpoints, 30+ platforms: TikTok (incl. Shop), Meta/Google/LinkedIn ad libraries |
| Oxylabs MCP | [oxylabs/oxylabs-mcp](https://github.com/oxylabs/oxylabs-mcp) (107 / MIT / 2026-12-17); [oxylabs/web-api-mcp](https://github.com/oxylabs/web-api-mcp) (131 / MIT / 2026-12-18) | `uvx`/remote | trial only | subscription | Amazon search/product; classic Web Scraper API closed to new customers |
| HasData MCPs | [HasData/google-trends-mcp](https://github.com/HasData/google-trends-mcp), [HasData/shopify-mcp](https://github.com/HasData/shopify-mcp) (5 / MIT / 2026-12-08) | `npx`/`uvx` launcher | 1,000 credits/month ≈ 100 calls | paid tiers | Google Trends, Shopify catalogues |

- Bright Data's free tier is account-wide and shared across team users. — [Bright Data MCP docs](https://docs.brightdata.com/mcp-server/overview)
- Apify's hosted MCP uses an OAuth scope granting account-wide API access (noted by a third-party actor README). — [gtfa README](https://github.com/meka-im/google-trends-for-agent)

### Inferences
- Wire Apify + Bright Data free tiers into Codex as "escalation" tools with an explicit budget rule (e.g. only when the free/local tool returns BLOCKED), so paid data stays a supplement. Together they give roughly 5,000 unlocker requests + $5 of actor runs per month at zero cost.
- All aggregator MCP *clients* are MIT/Apache, but the data service is proprietary — "open source" here means reusable glue, not reusable data access.

### Gaps
- Per-actor Apify prices change frequently; figures above are from store listings seen via search and may be stale.
- Whether Bright Data's free 5,000 requests cover structured "Web Scraper API" datasets or only Web Unlocker/SERP was not confirmed from the pricing page.

---

## 9. Per-platform recommendation and feasibility verdict

### Takeaway
A mostly-free Codex stack is realistic for Google Trends, keyword demand, Amazon list/autocomplete signals, ad libraries, Shopify catalogues and non-Upwork job boards; it is **not** realistically free for TikTok Shop sales, Etsy/Gumroad sales estimates, fresh Amazon reviews at scale, or market-wide Upwork monitoring — budget roughly $0–60/month of paid supplements for those.

### Cited Findings

| Platform | Best free pick | Fallback (free) | Paid supplement (rough price) | Verdict |
|---|---|---|---|---|
| Google Trends | [gtrends-mcp-full](https://github.com/mamrrez/gtrends-mcp-full) or [mcp-trendpulse](https://github.com/AKzar1el/mcp-trendpulse) via `uvx` (keyless) + RSS trending path | [trendspyg](https://github.com/flack0x/trendspyg) (Python + cache), [gtfa](https://github.com/meka-im/google-trends-for-agent) (`npx`, volume estimates); apply for [official alpha](https://developers.google.com/search/apis/trends) | SerpApi (250 free/mo, then $25/1k — [pricing](https://serpapi.com/pricing)); DataForSEO PAYG | Free feasible at low volume from a residential IP; expect 429s on cloud IPs |
| Keyword demand | [free-seo-mcp](https://github.com/JohnWayneeee/free-seo-mcp) (autocomplete + Trends + Bing) | [keyword-planner-mcp](https://github.com/GroMarketing/keyword-planner-mcp) once Google Ads Basic access is granted ([access levels](https://developers.google.com/google-ads/api/docs/access-levels)); Wikimedia pageviews | DataForSEO ($50 minimum — [pricing](https://dataforseo.com/pricing)) | Free feasible; exact Google volumes need Ads API approval |
| TikTok trends | Creative Center via [tiktok-discovery-api](https://github.com/techgokdeniz/tiktok-creative-center-api) + self-hosted [Evil0ctal v5](https://github.com/Evil0ctal/Douyin_TikTok_Download_API) for comments | [TikTok-Api](https://github.com/davidteather/TikTok-Api) with `ms_token` + proxy | ScrapeCreators ($47/25k credits — [blog](https://scrapecreators.com/blog/pay-as-you-go-social-media-scraping-api)); Apify free $5 | Free is fragile; fine for spot checks only |
| TikTok Shop | none dependable ([2scraper measurements](https://github.com/2scraper/tiktok-shop-scraper)) | [omkarcloud/tiktok-shop-scraper](https://github.com/omkarcloud/tiktok-shop-scraper) from a US IP (claim unverified) | EchoTik from $9.90/mo, Kalodata ≈ $46–59/mo ([comparison](https://smartscout.com/blog/tiktok-shop-analytics-tools)) | **Free not realistically feasible** |
| Amazon | [omkarcloud/amazon-scraper](https://github.com/omkarcloud/amazon-scraper) (local REST) + [autocomplete endpoint](https://gist.github.com/odrianoaliveira/090ac57a0502604f672c03e87782966e) + [Amazon Reviews 2023](https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023/blob/main/README.md?code=true) | Bright Data MCP free 5k/mo ([repo](https://github.com/brightdata/brightdata-mcp)); apiguru 3 calls/day ([repo](https://github.com/apiguru-app/amazon-scraper-v2)) | Keepa €49/mo ([pricing](https://revenuegeeks.com/keepa-pricing/)) | Free feasible for lists/search; official API gated by 10 sales/30 days ([docs](https://affiliate-program.amazon.com/creatorsapi/docs/)); fresh reviews + history need paid |
| Etsy | Official Open API v3 through [aserper/etsy-mcp](https://github.com/aserper/etsy-mcp) (if a key is obtainable) | eRank free plan, 5 lookups/day ([source](https://www.listifyai.net/alternatives)) | eRank ≈ $5.99/mo; EverBee ≈ $19.99–29.99/mo; Bright Data/Apify actors | Scraping **not feasible free** (DataDome — [2scraper](https://github.com/2scraper/etsy-scraper)); sales estimates are paid-only |
| Gumroad | none maintained | hand-rolled fetch of Discover embedded JSON | Apify Gumroad actors on the free $5 credit ([example](https://apify.com/memo23/gumroad-scraper.md)) | Free only at hobby scale; data incomplete |
| Upwork | Official [Upwork MCP](https://www.upwork.com/ai/mcp) (own account, ad hoc) | [browser extension → webhook](https://github.com/richardadonnell/Upwork-Job-Scraper) for a few saved searches | Apify Upwork actors (pay-per-result) | **Market-wide free monitoring not feasible within ToS** |
| Fiverr / other freelance | [Fiverr MCP](https://github.com/KyuRish/mcp-server-for-fiverr-unofficial) (`uvx`), [Freelancer.com SDK](https://github.com/freelancer/freelancer-sdk-python), [JobSpy](https://github.com/speedyapply/JobSpy) | RemoteOK JSON, WWR/Remotive RSS ([WWR](https://weworkremotely.com/remote-job-rss-feed)) | — | Free feasible |
| Ad libraries | [google-ads-transparency-mcp](https://github.com/block-town/google-ads-transparency-mcp) + official Meta Ad Library API via [AdDownloader](https://github.com/Paularossi/AdDownloader) | [MetaAdsCollector](https://github.com/promisingcoder/MetaAdsCollector) (keyless, ToS risk) | ScrapeCreators; Apify | Free feasible (US non-political Meta ads only via scraping) |
| Shopify / DTC | `/products.json` via [shopify-scout](https://github.com/zhaoheng588-tech/shopify-scout) | Shopify UCP MCP endpoint ([docs](https://shopify.dev/docs/agents/catalog/storefront-catalog)) | HasData (100 free calls/mo — [repo](https://github.com/HasData/shopify-mcp)) | Free feasible (catalogue/price only, no sales) |

### Inferences
- Mapping to the four business directions:
  - **Overseas tool websites (ads/subscription):** `free-seo-mcp` + a Trends MCP + Keyword Planner (CPC = ad-revenue proxy) + Google Ads Transparency (who already buys those keywords). Entirely free.
  - **Digital products (Etsy/Gumroad):** Etsy API MCP for competition counts + autocomplete/Trends for demand; accept that sales sizing needs eRank/EverBee (~$6–30/mo) or Apify credit.
  - **Automation services (Upwork):** official Upwork MCP for manual probes + Freelancer.com API and Fiverr MCP for bulk structure; Reddit (other researcher) remains the main free pain-point source.
  - **Cross-border e-commerce (TikTok/Amazon):** Amazon local scraper + autocomplete + McAuley reviews for free; Keepa (€49) and one TikTok Shop tool (EchoTik/Kalodata) are the two paid items most worth buying.
- Suggested Codex wiring order (least friction first): `uvx gtrends-mcp-full` → `free-seo-mcp` → `uvx google-ads-transparency-mcp` → `uvx fiverr-mcp-server` → local `amazon-scraper` REST (curl) → Apify + Bright Data remote MCPs as budget-capped escalation.
- Legal posture: only official APIs (Google Ads, Bing Webmaster, Etsy, Meta Ad Library, Freelancer, Upwork MCP, Wikimedia, RemoteOK with attribution) are ToS-clean. Everything labelled "unofficial/reverse-engineered" breaches the platform's terms to some degree; keep it to low-volume internal research, do not resell raw data, and avoid logged-in account automation (Upwork, Amazon, TikTok) on accounts you care about.

### Gaps
- Nothing here was executed; before committing, run each chosen tool's built-in health check (`gtrends-mcp-full doctor`, `gtfa doctor`, `pool_status`) from the actual Codex host to learn its real block rate.
- Official pages for Google, Etsy, TikTok, Meta and DataForSEO were unreachable from this session; numbers sourced via search summaries should be re-checked.
- Not researched (no reachable sources or out of time): Glimpse, Rainforest API, Helium 10 MCP, Lemon Squeezy/Payhip/Creative Market signals, Pinterest Trends (a remote MCP exists: [what-name/pinterest-mcp](https://github.com/what-name/pinterest-mcp), 13★, MIT, with `get_trending_keywords`), eBay Browse API.
