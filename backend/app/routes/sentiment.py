from flask import Blueprint, jsonify
from ..summary_data import fetch_news_sentiment

sentiment_bp = Blueprint("sentiment", __name__)


@sentiment_bp.route("/sentiment/<ticker>", methods=["GET"])
def get_sentiment(ticker):
    """FinBERT sentiment averaged over the ticker's recent headlines."""
    ticker = ticker.upper()
    if len(ticker) < 1 or len(ticker) > 5:
        return jsonify({"status": "error", "message": "Ticker must be 1-5 characters long."}), 400
    if not ticker.isalpha():
        return jsonify({"status": "error", "message": "Ticker must contain letters only."}), 400

    result = fetch_news_sentiment(ticker)
    if "error" in result:
        return jsonify({"status": "error", "message": result["error"]}), 503

    return jsonify({
        "status": "success",
        "data": [{
            "ticker": ticker,
            "sentiment": result["sentiment"],
            "confidence": result["confidence"],
            "aggregate_scores": result["weights"],
            "description": result["description"],
            "lastUpdated": result["lastUpdated"],
        }],
    }), 200
