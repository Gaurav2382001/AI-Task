"""
FastAPI interface for the Campaign Budget Allocation Agent.

Exposes:
    GET  /health
    POST /recommend

This API loads the agent once at startup and provides
real-time budget allocation recommendations.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any
from fastapi.middleware.cors import CORSMiddleware

import logging
import uvicorn

from src.agent import BudgetAllocatorAgent


# -----------------------------------------------------------------------------
# APP INITIALIZATION
# -----------------------------------------------------------------------------
app = FastAPI(title="Campaign Budget Allocator API")
logging.getLogger("uvicorn.access").disabled = True


# Allow CORS (safe for dev; restrict in production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# -----------------------------------------------------------------------------
# REQUEST MODEL
# -----------------------------------------------------------------------------
class RecommendRequest(BaseModel):
    """
    Schema for POST /recommend
    """
    budget: float
    mode: Optional[str] = "diminishing"
    channel_min: Optional[Dict[str, float]] = None
    channel_max: Optional[Dict[str, float]] = None


# -----------------------------------------------------------------------------
# GLOBAL AGENT (loaded once)
# -----------------------------------------------------------------------------
AGENT = BudgetAllocatorAgent()
DEFAULT_CSV = "data/cleaned_marketing_history.csv"

try:
    AGENT.fit_from_csv(DEFAULT_CSV)
    AGENT.enrich_with_benchmarks()
    print("Agent loaded with dataset:", DEFAULT_CSV)
except Exception as e:
    print(f"Warning: Agent failed to load at startup: {e}")


# -----------------------------------------------------------------------------
# ROUTES
# -----------------------------------------------------------------------------
@app.get("/health")
async def health():
    """Check API status."""
    return {"status": "ok"}


@app.post("/recommend")
async def recommend(req: RecommendRequest) -> Dict[str, Any]:
    """
    Run budget allocation optimization.

    Automatically:
    - Ensures agent is fitted
    - Applies default channel constraints
    - Fixes missing keys in channel_min/max
    """
    try:
        # Ensure agent is fitted before processing
        if not AGENT.fitted:
            AGENT.fit_from_csv(DEFAULT_CSV)
            AGENT.enrich_with_benchmarks()

        # Retrieve channel list from agent’s metrics
        channels = AGENT.metrics["channel"].unique().tolist()

        # Safe defaults for constraints
        channel_min = req.channel_min or {c: 0.0 for c in channels}
        channel_max = req.channel_max or {c: req.budget for c in channels}

        # Ensure keys exist for all channels (important if partial dict passed)
        for c in channels:
            channel_min.setdefault(c, 0.0)
            channel_max.setdefault(c, req.budget)

        # Perform allocation
        result = AGENT.recommend(
            budget_total=req.budget,
            mode=req.mode,
            channel_min=channel_min,
            channel_max=channel_max
        )

        return result

    except Exception as e:
        logging.error(f"API ERROR: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# -----------------------------------------------------------------------------
# ENTRY POINT
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    uvicorn.run("src.api:app", host="0.0.0.0", port=8000, reload=False)
