"""
Run the GTO Analysis API server.
"""

import uvicorn
from gto_analysis.api import app

if __name__ == "__main__":
    print("Starting GTO Analysis API server...")
    print("API Documentation: http://localhost:8000/docs")
    print("Health Check: http://localhost:8000/health")
    print("Equity Endpoint: POST http://localhost:8000/equity")
    
    uvicorn.run(
        "gto_analysis.api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
