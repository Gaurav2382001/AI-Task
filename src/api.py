# src/api.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any
from fastapi.middleware.cors import CORSMiddleware
from src.agent import BudgetAllocatorAgent
import uvicorn
import logging

app = FastAPI(title="Campaign Budget Allocator API")
logging.getLogger("uvicorn.access").disabled = True

# Allow CORS for dev/demo
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request schema
class RecommendRequest(BaseModel):
    budget: float
    mode: Optional[str] = "diminishing"
    channel_min: Optional[Dict[str, float]] = None
    channel_max: Optional[Dict[str, float]] = None

# Global agent
AGENT = BudgetAllocatorAgent()
DEFAULT_CSV = "data/cleaned_marketing_history.csv"

# Load agent once
try:
    AGENT.fit_from_csv(DEFAULT_CSV)
    AGENT.enrich_with_benchmarks()
    print("Agent loaded with data:", DEFAULT_CSV)
except Exception as e:
    print("Warning: Agent failed to load at startup:", e)

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/recommend")
async def recommend(req: RecommendRequest):
    try:
        # Ensure agent is fitted
        if not AGENT.fitted:
            AGENT.fit_from_csv(DEFAULT_CSV)
            AGENT.enrich_with_benchmarks()

        # AUTO-FILL DEFAULTS for channel_min/max
        channels = AGENT.metrics["channel"].unique().tolist()

        channel_min = req.channel_min or {c: 0 for c in channels}
        channel_max = req.channel_max or {c: req.budget for c in channels}

        # Fix missing keys if user passed partial dict
        for c in channels:
            if c not in channel_min:
                channel_min[c] = 0
            if c not in channel_max:
                channel_max[c] = req.budget

        # Run optimization
        result = AGENT.recommend(
            req.budget,
            mode=req.mode,
            channel_min=channel_min,
            channel_max=channel_max
        )

        return result

    except Exception as e:
        print("API ERROR:", str(e))
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run("src.api:app", host="0.0.0.0", port=8000, reload=False)
