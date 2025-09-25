"""
Paprastas GTO AI Web API - vienas failas, lengvai perkeltinas į web.
"""

from simple_gto_ai import SimpleGTOAI
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, List
import uvicorn

# Inicializuoti AI
ai = SimpleGTOAI()

# FastAPI aplikacija
app = FastAPI(
    title="GTO AI Poker Solver",
    description="AI-powered GTO poker solver that learns from your hand history",
    version="1.0.0"
)

# Pydantic modeliai
class EquityRequest(BaseModel):
    hero: str
    villain: str
    board: str = ""

class EquityResponse(BaseModel):
    equity: float
    confidence: float
    recommendation: str
    pattern_used: str
    data_points: int
    calculation_method: str

class InsightsResponse(BaseModel):
    total_hands: int
    patterns_learned: int
    action_distribution: Dict[str, int]
    top_patterns: List[tuple]

@app.get("/")
async def root():
    """Pagrindinis puslapis."""
    return {
        "message": "GTO AI Poker Solver",
        "version": "1.0.0",
        "endpoints": {
            "equity": "POST /equity - Calculate hand equity",
            "insights": "GET /insights - Get AI learning insights",
            "health": "GET /health - Health check"
        }
    }

@app.get("/health")
async def health_check():
    """Sveikatos patikrinimas."""
    return {"status": "healthy", "ai_ready": len(ai.patterns) > 0}

@app.post("/equity", response_model=EquityResponse)
async def calculate_equity(request: EquityRequest):
    """Apskaičiuoti hand equity."""
    try:
        result = ai.calculate_equity(request.hero, request.villain, request.board)
        
        return EquityResponse(
            equity=result['equity'],
            confidence=result['confidence'],
            recommendation=result['recommendation'],
            pattern_used=result['pattern_used'],
            data_points=result['data_points'],
            calculation_method=result.get('calculation_method', 'unknown')
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/insights", response_model=InsightsResponse)
async def get_insights():
    """Gauti AI mokymosi duomenis."""
    try:
        insights = ai.get_insights()
        
        return InsightsResponse(
            total_hands=insights['learning_data']['total_hands'],
            patterns_learned=insights['patterns_count'],
            action_distribution=insights['action_distribution'],
            top_patterns=insights['top_patterns'][:10]  # Top 10 patterns
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/reload")
async def reload_data():
    """Perkrauti duomenis iš Winamax handų."""
    try:
        history_path = r"C:\Users\P-Mac\AppData\Roaming\winamax\documents\accounts\CursedByAces\history"
        hands_loaded = ai.load_winamax_hands(history_path)
        
        if hands_loaded > 0:
            ai.learn_from_hands()
            return {
                "message": f"Successfully loaded {hands_loaded} hands and learned from them",
                "hands_loaded": hands_loaded,
                "patterns_learned": len(ai.patterns)
            }
        else:
            return {"message": "No new hands found to load"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    print("Starting GTO AI Web API...")
    print("API Documentation: http://localhost:8000/docs")
    print("Health Check: http://localhost:8000/health")
    print("Equity Calculator: POST http://localhost:8000/equity")
    
    uvicorn.run(
        "web_gto_api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
