# StockScope

[![CI](https://github.com/ArjunRavish/StockScope/actions/workflows/ci.yml/badge.svg)](https://github.com/ArjunRavish/StockScope/actions/workflows/ci.yml)

A stock analysis dashboard with price charts, technical indicators and news sentiment, plus an engine that looks for stocks whose moves tend to come before another stock's.

![Charts page showing Apple with its moving averages](docs/charts.png)

*Apple with 12- and 26-day moving averages, using the prices saved in `leadlag.db` (November 2025 to March 2026).*

> **About this repository:** This is my portfolio copy of a private, ongoing Purdue Momentum team project, also called UpTick. I contributed in Spring 2026 and have since left the team. I copied the existing work here in November 2026, and the original commit history, dates, and authors are kept. This copy has since gained the regime model, bug fixes, automated tests and new documentation.

## My contributions, Spring 2026

**Arjun Ravishankar | ML & Algorithms Analyst, Momentum at Purdue**

I worked on the regime model with Naisha and Tim as part of the ML & Algorithms team, looking at how relationships between stocks change across market conditions. My contributions included:

- Implementing a two-state Gaussian Hidden Markov Model on three years of VIX data to classify the market as low-volatility ("Sunny") or high-volatility ("Raining").
- Calculating separate lead–lag estimates for each regime.
- Adding the `MLPropagationEdge` SQLAlchemy model and the `hmmlearn` dependency to support this work.

This work came from an earlier version built with FastAPI, SQLAlchemy, and SQLite, and the project continued after my involvement. I later added the regime code to this copy in [`regime_model/`](regime_model/) and adapted it to run on the current lead–lag engine's data.

StockScope is a collaborative Purdue Momentum project. This portfolio copy is published with the team's permission and retains the original commit history and team attribution.

## Regime model

The model labels each trading day by VIX level, then finds the lag from 1 to 5 days at which one stock's returns best line up with another's, separately for calm and volatile days.

On VIX data from March 2023 to March 2026, it labeled 558 days as Sunny (average VIX 15.2) and 216 as Raining (average VIX 21.9). It then estimated lags in each regime for the 102 stock pairs saved in `leadlag.db`.

To run it and its tests from the repository root:

```bash
pip install -r regime_model/requirements.txt pytest
python -m regime_model.run
python -m pytest regime_model/tests
```

**Limitations:** The saved prices cover about six months, so each lag rests on roughly 60 days per regime and should be read as exploratory. Regimes are labeled using the full VIX history, so they describe past conditions and are not trading signals.

## How it works

```mermaid
flowchart LR
    AV[Alpha Vantage<br>daily prices] --> API[Flask API]
    YN[Yahoo Finance<br>headlines] --> FB[FinBERT<br>sentiment] --> API
    FB --> GM[Gemini<br>written summary] --> API
    API --> UI[React dashboard]
    YP[Yahoo Finance<br>S&P 500 prices] --> PG[(PostgreSQL)] --> LL[Lead–lag engine<br>Granger tests]
    LL --> SNAP[(leadlag.db<br>saved snapshot)] --> RM[Regime model<br>HMM on VIX]
```

| Folder | What it does | Built with |
|---|---|---|
| `frontend/` | Dashboard, charts and ticker pages | React, TypeScript, Recharts |
| `backend/` | API, indicators (MACD, RSI, Bollinger Bands), caching | Flask, pandas |
| `nlp/` | Headline sentiment and written summaries | FinBERT, PyTorch, Gemini |
| `main.py`, `stats_engine.py`, `rules.py`, `db.py`, `seed_db.py` | Lead–lag engine | statsmodels, PostgreSQL |
| `regime_model/` | Market regimes and lags for each regime | hmmlearn, SQLAlchemy |

The lead–lag engine and regime model run from the command line. The dashboard does not show their results.

## Run it

**Dashboard.** You need Python 3.11 or later, Node 20 or later, and a free [Alpha Vantage key](https://www.alphavantage.co/support/#api-key). A Gemini key is optional and turns on the written summaries.

```bash
pip install -r backend/requirements.txt -r nlp/requirements.txt
printf 'ALPHA_VANTAGE_API_KEY=your_key\nGEMINI_API_KEY=your_key\n' > backend/.env
python backend/app.py                       # http://localhost:5000

cd frontend && npm ci && npm start          # in a second terminal, http://localhost:3000
```

**Lead–lag engine.** `docker compose up -d` starts PostgreSQL. Then run `pip install -r requirements.txt`, `python seed_db.py` and `python main.py`.

**Tests.** `cd backend && python -m pytest` for the API, and the command above for the regime model. Both run on every push, along with the frontend build.

More detail: [setup guide](docs/QUICKSTART.md) · [API reference](docs/api.md) · [the team's planning notes](docs/team-notes/)

## Limits

- The engine tests up to 2,500 stock pairs, takes the best of five lags for each, and keeps those with p ≤ 0.01. That many tests could produce about as many matches by chance as the 102 it saved, so they are leads to check, not findings.
- Company fundamentals in the API are sample values for three tickers.
- When a data source is unavailable, the dashboard shows sample data labeled "Using demo data".
- The free Alpha Vantage plan has a low daily request limit.

## Team

Built by the Purdue Momentum frontend, backend, NLP, and ML & Algorithms teams. The [commit history](https://github.com/ArjunRavish/StockScope/commits/main) shows who wrote what.
