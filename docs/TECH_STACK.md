# Technology Stack

The Pocket Toxicologist uses a modern, production-ready technology stack designed for molecular toxicity prediction.

---

## Architecture Overview

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   React + Vite  │────▶│    FastAPI      │────▶│   ToxGCN Model  │
│   (Port 3020)   │     │   (Port 8020)   │     │   (PyTorch)     │
└─────────────────┘     └─────────────────┘     └─────────────────┘
        │                       │                       │
        ▼                       ▼                       ▼
   TypeScript              Pydantic              PyG + RDKit
```

---

## Frontend

| Technology | Version | Purpose |
|------------|---------|---------|
| **React** | 18.x | UI framework |
| **TypeScript** | 5.x | Type safety |
| **Vite** | 5.x | Build tool & dev server |
| **CSS** | Custom | Scientific dark theme |

### Key Features
- Scientific dark theme (slate-based palette)
- Fira Code monospace for SMILES input
- Responsive prediction cards with toxicity indicators
- Built-in Demo Mode with guided tour

### Configuration
- Development port: **3020** (avoids conflicts with other apps)
- API proxy configured in `vite.config.ts`

---

## Backend

| Technology | Version | Purpose |
|------------|---------|---------|
| **FastAPI** | 0.100+ | REST API framework |
| **Pydantic** | 2.x | Request/response validation |
| **Uvicorn** | 0.23+ | ASGI server |
| **Python** | 3.10+ | Runtime |

### Endpoints
| Endpoint | Method | Latency | Description |
|----------|--------|---------|-------------|
| `/health` | GET | <1ms | Health check |
| `/tasks` | GET | <1ms | List 12 Tox21 tasks |
| `/predict` | POST | ~9ms | Toxicity prediction |
| `/explain` | POST | ~15ms | Atom-level attribution |

---

## Machine Learning

| Technology | Version | Purpose |
|------------|---------|---------|
| **PyTorch** | 2.9+ | Deep learning framework |
| **PyTorch Geometric** | 2.5+ | Graph neural networks |
| **RDKit** | 2024.03+ | Cheminformatics |

### Model: ToxGCN

```
Input: SMILES string
   │
   ▼
┌─────────────────────────────────────┐
│  RDKit: SMILES → Molecular Graph    │
│  - 39-dim atom features             │
│  - 10-dim bond features             │
└─────────────────────────────────────┘
   │
   ▼
┌─────────────────────────────────────┐
│  GCN Layer 1: 39 → 64 channels      │
│  GCN Layer 2: 64 → 128 channels     │
│  GCN Layer 3: 128 → 256 channels    │
│  (BatchNorm + ReLU + Dropout)       │
└─────────────────────────────────────┘
   │
   ▼
┌─────────────────────────────────────┐
│  Global Mean Pooling                │
│  Graph → Single vector (256-dim)    │
└─────────────────────────────────────┘
   │
   ▼
┌─────────────────────────────────────┐
│  MLP Head: 256 → 128 → 12           │
│  Output: 12 toxicity probabilities  │
└─────────────────────────────────────┘
```

### Model Specifications
| Metric | Value |
|--------|-------|
| Parameters | 79,116 |
| Model size | 0.3 MB |
| Validation AUC | 73.5% |
| Test AUC | 69.0% |
| Inference time | ~9ms |

---

## Data Pipeline

| Component | Technology | Description |
|-----------|------------|-------------|
| **Dataset** | Tox21 | 7,823 compounds, 12 endpoints |
| **Preprocessing** | RDKit | Canonicalization, salt removal |
| **Featurization** | Custom | 39-dim atoms, 10-dim bonds |
| **Caching** | PyG | InMemoryDataset with `.pt` files |

### Atom Features (39 dimensions)
- Atom type (one-hot, 11 elements)
- Degree (one-hot, 0-10)
- Formal charge (one-hot)
- Hybridization (one-hot)
- Aromaticity (binary)
- Ring membership (binary)
- Hydrogen count
- Chirality

### Bond Features (10 dimensions)
- Bond type (single, double, triple, aromatic)
- Conjugation (binary)
- Ring membership (binary)
- Stereo configuration

---

## Testing

| Technology | Purpose |
|------------|---------|
| **pytest** | Test framework |
| **FastAPI TestClient** | API testing |
| **pytest-asyncio** | Async test support |

### Test Coverage
- Unit tests: 55 (data pipeline, model)
- API tests: 20 (endpoints)
- Explainability tests: 15
- Integration tests: 12
- **Total: 102 tests**

---

## Development Environment

| Tool | Purpose |
|------|---------|
| **WSL2** | Linux environment on Windows |
| **Ubuntu 22.04** | Operating system |
| **CUDA 12.8** | GPU acceleration |
| **VS Code** | IDE with Augment extension |

### Hardware Used
- GPU: NVIDIA RTX 5090 Laptop (sm_120 Blackwell)
- CUDA Memory: 8GB+
- Training: Mixed precision (FP16)

---

## Port Configuration

| Service | Port Range | Active Port |
|---------|------------|-------------|
| Frontend | 3020-3029 | **3020** |
| Backend | 8020-8029 | **8020** |

> **Note**: Ports 3000-3010 and 8000-8010 are avoided to prevent conflicts with other applications.

