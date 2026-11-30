# H1 News API — SDKs, MCP server & examples

[H1 News API](https://heliusone.com/newsapi) is real-time financial news from 135+ sources — every article tagged with its tickers, scored for sentiment, categorized, and pushed over a WebSocket the moment it is ingested. This repo holds everything a developer needs on the client side. The service itself runs hosted at `https://api.heliusone.com`; the interactive reference is at [api.heliusone.com/docs](https://api.heliusone.com/docs).

Get a key: [heliusone.com/newsapi](https://heliusone.com/newsapi) — Basic $19.99/mo, Pro $49.99/mo, 5-day free trial on both. Status: [heliusone.com/newsapi/status](https://heliusone.com/newsapi/status).

| | |
|---|---|
| [`sdk/python`](sdk/python) | **`h1news`** — sync + async clients, a `stream()` that reconnects and backfills gaps, typed errors, LangChain tools and a LlamaIndex ToolSpec |
| [`sdk/typescript`](sdk/typescript) | **`@heliusone/h1news`** — Node 18+ and browsers; `stream()` server-side, `streamWithToken()` in the browser |
| [`sdk/mcp`](sdk/mcp) | **`h1news-mcp`** — 16 tools for Claude Desktop, Claude Code, Cursor and any MCP client |
| [`examples/`](examples) | Halt sniper, macro release watcher, sentiment dashboard (Streamlit), daily digest email, a resilient WebSocket client, a Postman collection |
| [`examples/integrations`](examples/integrations) | n8n workflow, Make and Zapier recipes, an Alpaca paper-trading strategy, an OpenBB provider extension |
| [Guides](https://heliusone.com/newsapi/guides) | Runnable walkthroughs: WebSocket streaming in Python, FDA approvals, trading halts, international markets, AI agents |

## Quick start

```bash
pip install h1news
```

```python
from h1news import H1News
news = H1News("sk_...")
for a in news.news("NVDA", sentiment="negative", date="today")["results"]:
    print(a["published_at"], a["source"], a["title"])
```

```bash
curl -H 'X-API-Key: sk_...' 'https://api.heliusone.com/v1/news/halts?date=today'
```

The US economic calendar — BLS, BEA, Census, jobless claims and FOMC — with the previous value, the actual once published, and a Fed nowcast where one exists:

```python
for e in news.economic_calendar(days=7, importance="high")["results"]:
    v = e["values"] or {}
    print(e["date"], e["time_et"], e["title"], v.get("previous"), v.get("forecast"), v.get("actual"))
```

## Use cases

| Use case | Endpoints | Start from |
|---|---|---|
| **Halt alerts** — know the moment a name stops trading, and why | `stream` with `categories=halts`, `news` for context | [`examples/halt_sniper.py`](examples/halt_sniper.py) |
| **Macro release desk** — the week's CPI / jobs / GDP / FOMC calendar, then the surprise vs nowcast as each number lands | `economic_calendar`, `news` with `category=macro` | [`examples/macro_release_watcher.py`](examples/macro_release_watcher.py) |
| **News-driven trading bots** — react to headlines on the names you hold | `stream`, `news` with `sentiment=` | [`examples/integrations/alpaca_news_strategy.py`](examples/integrations/alpaca_news_strategy.py) |
| **Sentiment dashboards** — daily tone and attention per ticker or the whole market | `sentiment`, `top_mentioned` | [`examples/sentiment_dashboard.py`](examples/sentiment_dashboard.py) |
| **Daily briefings** — an end-of-day recap in your inbox | `sundown_digest`, `news` | [`examples/daily_digest_email.py`](examples/daily_digest_email.py) |
| **Earnings prep** — who reports next, and what is being said about them | `earnings_calendar`, `news/earnings` | [`sdk/python`](sdk/python) |
| **Event-driven research** — 8-Ks, Form 4s, FDA and SEC actions as structured news | `filings`, `category("regulatory")` | [`sdk/python`](sdk/python) |
| **AI agents and assistants** — give a model live market news and the data calendar as tools | MCP server, LangChain, LlamaIndex | [`sdk/mcp`](sdk/mcp) |
| **No-code alerts** — ticker news to Slack without writing code | REST polling | [`examples/integrations`](examples/integrations) (n8n, Make, Zapier) |
| **Research terminals** — H1 News inside OpenBB | OpenBB provider extension | [`examples/integrations/openbb_h1news`](examples/integrations/openbb_h1news) |

## Contributing

Issues and pull requests are welcome here — the SDKs, server and examples are MIT licensed. Questions about the API itself (sources, plans, data quality) go to [support@heliusone.com](mailto:support@heliusone.com). Releases are cut by tag; see [`sdk/RELEASING.md`](sdk/RELEASING.md).
