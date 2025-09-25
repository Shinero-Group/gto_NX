"""
Run the AI-Powered GTO Analysis API server.
"""

import uvicorn
from gto_analysis.advanced_api import app

if __name__ == "__main__":
    print("Starting AI-Powered GTO Analysis API server...")
    print("API Documentation: http://localhost:8000/docs")
    print("Health Check: http://localhost:8000/health")
    print("Equity Endpoint: POST http://localhost:8000/equity")
    print("Training Endpoint: POST http://localhost:8000/train")
    print("Insights Endpoint: GET http://localhost:8000/insights")
    
    uvicorn.run(
        "gto_analysis.advanced_api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
