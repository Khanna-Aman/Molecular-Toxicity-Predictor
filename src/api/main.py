"""
FastAPI Backend for The Pocket Toxicologist.

Usage:
    uvicorn src.api.main:app --host 0.0.0.0 --port 8020 --reload

Endpoints:
    GET  /health    - Health check
    POST /predict   - Toxicity prediction from SMILES
    GET  /tasks     - List available Tox21 tasks
"""

import os
import time
from pathlib import Path
from typing import List, Optional, Dict
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# Lazy import predictor to avoid loading model at import time
predictor = None


# ============ Pydantic Schemas ============

class PredictRequest(BaseModel):
    """Request body for /predict endpoint."""
    smiles: str = Field(..., description="SMILES string of the molecule")
    
    class Config:
        json_schema_extra = {
            "example": {"smiles": "CCO"}  # Ethanol
        }


class TaskPrediction(BaseModel):
    """Prediction for a single Tox21 task."""
    task: str
    probability: float
    is_toxic: bool = Field(description="True if probability > 0.5")


class PredictResponse(BaseModel):
    """Response from /predict endpoint."""
    smiles: str
    is_valid: bool
    predictions: Optional[List[TaskPrediction]] = None
    error: Optional[str] = None
    latency_ms: float


class HealthResponse(BaseModel):
    """Response from /health endpoint."""
    status: str
    model_loaded: bool
    device: str


class TasksResponse(BaseModel):
    """Response from /tasks endpoint."""
    tasks: List[str]
    count: int


class ExplainRequest(BaseModel):
    """Request body for /explain endpoint."""
    smiles: str = Field(..., description="SMILES string of the molecule")
    task: str = Field(default="NR-AR", description="Tox21 task name to explain")

    class Config:
        json_schema_extra = {
            "example": {"smiles": "CCO", "task": "NR-AR"}
        }


class AtomImportance(BaseModel):
    """Importance score for a single atom."""
    index: int
    symbol: str
    importance: float


class ExplainResponse(BaseModel):
    """Response from /explain endpoint."""
    smiles: str
    task: str
    is_valid: bool
    prediction: Optional[float] = None
    atom_importance: Optional[List[float]] = None
    atom_symbols: Optional[List[str]] = None
    top_atoms: Optional[List[AtomImportance]] = None
    error: Optional[str] = None
    latency_ms: float


# ============ App Initialization ============

# Lazy import explainer to avoid loading model at import time
explainer = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load model on startup."""
    global predictor, explainer
    from src.inference import ToxPredictor
    from src.explainability.gnn_explainer import ToxExplainer

    model_path = Path("data/models/best_model.pt")
    if model_path.exists():
        predictor = ToxPredictor(model_path)
        explainer = ToxExplainer(model_path)
        print("✓ Model and explainer loaded successfully")
    else:
        print(f"⚠️ Model not found at {model_path}")

    yield  # App is running

    # Cleanup
    predictor = None
    explainer = None


app = FastAPI(
    title="The Pocket Toxicologist",
    description="Molecular toxicity prediction using Graph Neural Networks",
    version="1.0.0",
    lifespan=lifespan
)

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3020", "http://127.0.0.1:3020"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============ Endpoints ============

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    global predictor
    return HealthResponse(
        status="healthy" if predictor else "degraded",
        model_loaded=predictor is not None,
        device=str(predictor.device) if predictor else "N/A"
    )


@app.get("/tasks", response_model=TasksResponse)
async def list_tasks():
    """List available Tox21 tasks."""
    from src.inference.predictor import TOX21_TASKS
    return TasksResponse(tasks=TOX21_TASKS, count=len(TOX21_TASKS))


@app.post("/predict", response_model=PredictResponse)
async def predict(request: PredictRequest):
    """
    Predict toxicity from SMILES string.
    
    Returns predictions for all 12 Tox21 endpoints:
    - NR-AR, NR-AR-LBD, NR-AhR, NR-Aromatase
    - NR-ER, NR-ER-LBD, NR-PPAR-gamma, SR-ARE
    - SR-ATAD5, SR-HSE, SR-MMP, SR-p53
    """
    global predictor
    
    if predictor is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    start_time = time.perf_counter()
    
    # Run prediction
    result = predictor.predict(request.smiles)
    
    latency_ms = (time.perf_counter() - start_time) * 1000
    
    if not result.is_valid:
        return PredictResponse(
            smiles=request.smiles,
            is_valid=False,
            error=result.error,
            latency_ms=latency_ms
        )
    
    # Convert predictions to list format
    predictions = [
        TaskPrediction(
            task=task,
            probability=round(prob, 4),
            is_toxic=prob > 0.5
        )
        for task, prob in result.predictions.items()
    ]
    
    # Sort by probability descending
    predictions.sort(key=lambda x: x.probability, reverse=True)
    
    return PredictResponse(
        smiles=request.smiles,
        is_valid=True,
        predictions=predictions,
        latency_ms=round(latency_ms, 2)
    )


@app.post("/explain", response_model=ExplainResponse)
async def explain(request: ExplainRequest):
    """
    Generate atom-level explanation for toxicity prediction.

    Returns importance scores for each atom, showing which parts
    of the molecule contribute most to the predicted toxicity.
    """
    global explainer

    if explainer is None:
        raise HTTPException(status_code=503, detail="Explainer not loaded")

    start_time = time.perf_counter()

    # Run explanation
    result = explainer.explain(request.smiles, task=request.task)

    latency_ms = (time.perf_counter() - start_time) * 1000

    if not result.is_valid:
        return ExplainResponse(
            smiles=request.smiles,
            task=request.task,
            is_valid=False,
            error=result.error,
            latency_ms=latency_ms
        )

    # Get top 5 most important atoms
    top_atoms = [
        AtomImportance(index=a['index'], symbol=a['symbol'], importance=a['importance'])
        for a in result.get_top_atoms(5)
    ]

    return ExplainResponse(
        smiles=request.smiles,
        task=result.task,
        is_valid=True,
        prediction=result.prediction,
        atom_importance=result.atom_importance,
        atom_symbols=result.atom_symbols,
        top_atoms=top_atoms,
        latency_ms=round(latency_ms, 2)
    )
