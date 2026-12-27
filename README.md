# StockScope - AI-Powered Stock Analysis Dashboard

A comprehensive stock analysis platform that combines real-time market data, technical indicators, sentiment analysis, and AI-generated investment summaries.

> **About this repository:** This is my portfolio copy of a private, ongoing Purdue Momentum team project, also called UpTick. I contributed in Spring 2026 and have since left the team. I copied the existing work here in November 2026, and the original commit history, dates, and authors are kept.

## My Contributions — Spring 2026

**Arjun Ravishankar | ML & Algorithms Analyst, Momentum at Purdue**

I worked on the regime model with Naisha and Tim as part of the ML & Algorithms team, looking at how relationships between stocks change across market conditions. My contributions included:

- Implementing a two-state Gaussian Hidden Markov Model on three years of VIX data to classify the market as low-volatility ("Sunny") or high-volatility ("Raining").
- Calculating separate lead–lag estimates for each regime.
- Adding the `MLPropagationEdge` SQLAlchemy model and the `hmmlearn` dependency to support this work.

This work was done in an earlier development version built with FastAPI, SQLAlchemy, and SQLite. The project continued after my involvement, so the code here is a different version and does not include the regime model.

StockScope is a collaborative Purdue Momentum project. This portfolio copy is published with the team's permission and retains the original commit history and team attribution.

## Project Structure

```
StockScope/
├── frontend/          # React.js dashboard
├── backend/          # Flask API server
├── nlp/             # Natural Language Processing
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
- **Primary Files**: `main.py`, `stats_engine.py`, `rules.py`, `db.py`, `seed_db.py`
- **Key Components**: Granger Causality Tests, Sector Pair Rules, S&P 500 Price Loading
- **Tech Stack**: Python, pandas, statsmodels, PostgreSQL
