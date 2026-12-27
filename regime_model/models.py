"""Database model for regime-specific lead-lag relationships."""

from sqlalchemy import Column, DateTime, Float, Integer, String
from sqlalchemy.orm import declarative_base
from sqlalchemy.sql import func

Base = declarative_base()


class MLPropagationEdge(Base):
    __tablename__ = "ml_propagation_edges"

    id = Column(Integer, primary_key=True, index=True)
    lead_ticker = Column(String, index=True, nullable=False)
    lag_ticker = Column(String, index=True, nullable=False)
    sunny_lag_time = Column(Integer, nullable=True)
    raining_lag_time = Column(Integer, nullable=True)
    confidence_score = Column(Float, default=0.0)
    relationship_strength = Column(String, default="Unknown")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
