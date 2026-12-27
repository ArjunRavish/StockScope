# StockScope - AI-Powered Stock Analysis Dashboard

A comprehensive stock analysis platform that combines real-time market data, technical indicators, sentiment analysis, and AI-generated investment summaries.

> **About this repository:** This is my portfolio copy of a private, ongoing Purdue Momentum team project, also called UpTick. I contributed in Spring 2026 and have since left the team. I copied the existing work here in November 2026, and the original commit history, dates, and authors are kept.

## My Contributions — Spring 2026

**Arjun Ravishankar | ML & Algorithms Analyst, Momentum at Purdue**

I worked on the regime model with Naisha and Tim as part of the ML & Algorithms team, looking at how relationships between stocks change across market conditions. My contributions included:

- Implementing a two-state Gaussian Hidden Markov Model on three years of VIX data to classify the market as low-volatility ("Sunny") or high-volatility ("Raining").
- Calculating separate lead–lag estimates for each regime.
- Adding the `MLPropagationEdge` SQLAlchemy model and the `hmmlearn` dependency to support this work.

This work came from an earlier version built with FastAPI, SQLAlchemy, and SQLite, and the project continued after my involvement. I later added the regime code to this copy in [`regime_model/`](regime_model/) and adapted it to run on the current lead–lag engine's data.

StockScope is a collaborative Purdue Momentum project. This portfolio copy is published with the team's permission and retains the original commit history and team attribution.

## Regime Model

The model labels each trading day by VIX level, then finds the lag from 1 to 5 days at which one stock's returns best line up with another's, separately for calm and volatile days.

On VIX data from March 2023 to March 2026, it labeled 558 days as Sunny (average VIX 15.2) and 216 as Raining (average VIX 21.9). It then estimated lags in each regime for the 102 stock pairs saved in `leadlag.db`.

To run it and its tests from the repository root:

```bash
pip install -r regime_model/requirements.txt pytest
python -m regime_model.run
python -m pytest regime_model/tests
```

**Limitations:** The saved prices cover about six months, so each lag rests on roughly 60 days per regime and should be read as exploratory. Regimes are labeled using the full VIX history, so they describe past conditions and are not trading signals.

## Project Structure

```
StockScope/
├── frontend/        # React dashboard
├── backend/         # Flask API server
├── nlp/             # News sentiment and summaries
├── regime_model/    # Market regimes and regime-specific lags
├── main.py          # Lead–lag engine
└── docs/            # Documentation
```

## Team Assignments

### Frontend Team (React.js)
- **Primary Files**: `frontend/src/`
- **Key Components**: Dashboard, Charts, Search, UI Components
- **Tech Stack**: React, TypeScript, Plotly.js, Axios

### Backend Team (Flask API)
- **Primary Files**: `backend/app/`
- **Key Components**: API Routes, Technical Indicators, Caching
- **Tech Stack**: Flask, pandas, yfinance, Alpha Vantage

### NLP Team (Machine Learning)
- **Primary Files**: `nlp/`
- **Key Components**: Sentiment Analysis, Text Summarization
- **Tech Stack**: Python, PyTorch, Transformers (FinBERT), Gemini

### ML & Algorithms Team (Lead–Lag Engine)
- **Primary Files**: `main.py`, `stats_engine.py`, `rules.py`, `db.py`, `seed_db.py`, `regime_model/`
- **Key Components**: Granger Causality Tests, Sector Pair Rules, Market Regime Detection
- **Tech Stack**: Python, pandas, statsmodels, hmmlearn, SQLAlchemy, PostgreSQL, SQLite
