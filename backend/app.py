from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List
from datetime import datetime
import json
import os
from backend.model import integrity_model

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="AI-Powered Interview Integrity Shield API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simple in-memory storage for prototype
# In production, use a real database (PostgreSQL, MongoDB, etc.)
DATA_FILE = "session_data.json"

class BehavioralData(BaseModel):
    candidate_id: str
    timestamp: str
    tabSwitches: int
    copyPasteEvents: int
    windowBlurs: int
    overlaysDetected: int

def load_data():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

@app.post("/api/analyze")
async def analyze_behavior(data: BehavioralData):
    """
    Receive behavioral features, calculate risk score, and store log.
    """
    req_dict = data.dict()
    
    # Predict risk score
    risk_score = integrity_model.predict_risk(req_dict)
    
    # Create log entry
    log_entry = {
        **req_dict,
        "risk_score": round(risk_score, 2),
        "received_at": datetime.now().isoformat()
    }
    
    # Store data
    all_data = load_data()
    all_data.append(log_entry)
    save_data(all_data)
    
    return {
        "status": "success",
        "risk_score": round(risk_score, 2),
        "candidate_id": data.candidate_id
    }

@app.get("/api/dashboard/data")
async def get_dashboard_data():
    """
    Returns all logged sessions for the HR Dashboard.
    """
    return load_data()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.1", port=8000)
