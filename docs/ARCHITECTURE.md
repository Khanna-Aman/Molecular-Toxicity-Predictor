# System Architecture

This document describes the high-level architecture of The Pocket Toxicologist.

---

## System Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           USER INTERFACE                                 │
│  ┌─────────────────────────────────────────────────────────────────┐    │
│  │                    React + TypeScript + Vite                     │    │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐   │    │
│  │  │ SMILES Input │  │ Prediction   │  │ Demo Mode            │   │    │
│  │  │ (Fira Code)  │  │ Cards        │  │ (Guided Tour)        │   │    │
│  │  └──────────────┘  └──────────────┘  └──────────────────────┘   │    │
│  └─────────────────────────────────────────────────────────────────┘    │
│                                  │                                       │
│                                  ▼ HTTP (port 3020 → 8020)              │
├─────────────────────────────────────────────────────────────────────────┤
│                              REST API                                    │
│  ┌─────────────────────────────────────────────────────────────────┐    │
│  │                    FastAPI + Pydantic                            │    │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────────┐    │    │
│  │  │ /health  │  │ /tasks   │  │ /predict │  │ /explain     │    │    │
│  │  │ GET      │  │ GET      │  │ POST     │  │ POST         │    │    │
│  │  └──────────┘  └──────────┘  └──────────┘  └──────────────┘    │    │
│  └─────────────────────────────────────────────────────────────────┘    │
│                                  │                                       │
│                                  ▼                                       │
├─────────────────────────────────────────────────────────────────────────┤
│                           ML PIPELINE                                    │
│  ┌─────────────────────────────────────────────────────────────────┐    │
│  │                                                                  │    │
│  │  ┌──────────────┐    ┌──────────────┐    ┌──────────────────┐   │    │
│  │  │ ToxPredictor │───▶│ ToxGCN Model │───▶│ ToxExplainer     │   │    │
│  │  │ (inference)  │    │ (PyTorch)    │    │ (attribution)    │   │    │
│  │  └──────────────┘    └──────────────┘    └──────────────────┘   │    │
│  │         │                   │                    │               │    │
│  │         ▼                   ▼                    ▼               │    │
│  │  ┌──────────────────────────────────────────────────────────┐   │    │
│  │  │              RDKit + PyTorch Geometric                    │   │    │
│  │  │  SMILES → Mol → Graph → Tensor → Prediction → Explain    │   │    │
│  │  └──────────────────────────────────────────────────────────┘   │    │
│  └─────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Component Details

### Frontend (`frontend/`)

| Component | File | Responsibility |
|-----------|------|----------------|
| App | `src/App.tsx` | Main application, state management |
| Styles | `src/App.css` | Scientific dark theme |
| Config | `vite.config.ts` | Build config, API proxy |

**Data Flow:**
```
User Input → API Call → Display Results
     │                        │
     └── Demo Mode ───────────┘
```

### Backend (`src/api/`)

| Component | File | Responsibility |
|-----------|------|----------------|
| Main | `main.py` | FastAPI app, endpoints, CORS |
| Schemas | `main.py` | Pydantic request/response models |

**Endpoints:**
```
GET  /health  → {"status": "healthy", "model_loaded": true}
GET  /tasks   → ["NR-AR", "NR-AhR", ...]
POST /predict → {"smiles": "...", "predictions": {...}}
POST /explain → {"atom_importance": [...], "top_atoms": [...]}
```

### Inference (`src/inference/`)

| Component | File | Responsibility |
|-----------|------|----------------|
| ToxPredictor | `predictor.py` | SMILES validation, model inference |

**Pipeline:**
```
SMILES → Validate → Featurize → Model → Probabilities
```

### Model (`src/models/`)

| Component | File | Responsibility |
|-----------|------|----------------|
| ToxGCN | `gcn.py` | 3-layer GCN architecture |
| Trainer | `trainer.py` | Training loop, loss, metrics |

**Architecture:**
```
Input (39-dim) → GCN(64) → GCN(128) → GCN(256) → Pool → MLP → Output (12)
```

### Explainability (`src/explainability/`)

| Component | File | Responsibility |
|-----------|------|----------------|
| ToxExplainer | `gnn_explainer.py` | Gradient-based attribution |

**Method:**
```
Forward pass → Backward pass → Gradient magnitude → Normalize
```

### Data Pipeline (`src/data/`)

| Component | File | Responsibility |
|-----------|------|----------------|
| Preprocessing | `preprocessing.py` | SMILES canonicalization |
| Featurization | `featurization.py` | Graph conversion |
| Dataset | `dataset.py` | PyG InMemoryDataset |

---

## Data Flow

### Prediction Request

```
1. Frontend: User enters SMILES "CCO"
2. Frontend: POST /predict {"smiles": "CCO"}
3. Backend: Validate request with Pydantic
4. Inference: ToxPredictor.predict("CCO")
   a. Validate SMILES with RDKit
   b. Convert to PyG graph
   c. Run through ToxGCN
   d. Return 12 probabilities
5. Backend: Format response
6. Frontend: Display prediction cards
```

### Explanation Request

```
1. Frontend: User clicks "Explain" for NR-AR
2. Frontend: POST /explain {"smiles": "CCO", "task": "NR-AR"}
3. Backend: ToxExplainer.explain("CCO", "NR-AR")
   a. Forward pass with gradient tracking
   b. Backward pass from task output
   c. Compute gradient magnitude per atom
   d. Normalize to sum to 1.0
4. Backend: Return atom importance scores
5. Frontend: Display highlighted atoms
```

---

## File Structure

```
pocket-toxicologist/
├── src/
│   ├── api/
│   │   └── main.py           # FastAPI application
│   ├── data/
│   │   ├── preprocessing.py  # SMILES cleaning
│   │   ├── featurization.py  # Graph conversion
│   │   └── dataset.py        # PyG dataset
│   ├── models/
│   │   ├── gcn.py            # ToxGCN model
│   │   └── trainer.py        # Training pipeline
│   ├── inference/
│   │   └── predictor.py      # Prediction interface
│   └── explainability/
│       └── gnn_explainer.py  # Attribution
├── frontend/
│   ├── src/
│   │   ├── App.tsx           # React app
│   │   └── App.css           # Styles
│   └── vite.config.ts        # Build config
├── data/
│   ├── raw/                  # Original Tox21
│   ├── processed/            # Cleaned data
│   └── models/               # Trained weights
├── tests/                    # 102 tests
├── docs/                     # Documentation
└── backlog/                  # Task tracking
```

---

## Security Considerations

| Concern | Mitigation |
|---------|------------|
| Input validation | Pydantic schemas, RDKit validation |
| CORS | Restricted to localhost in dev |
| Rate limiting | Not implemented (future work) |
| Authentication | Not implemented (future work) |

---

## Performance Characteristics

| Metric | Value | Notes |
|--------|-------|-------|
| Prediction latency | ~9ms | Single molecule |
| Explanation latency | ~15ms | Single task |
| Model load time | ~500ms | One-time startup |
| Memory usage | ~200MB | Model + PyTorch |

