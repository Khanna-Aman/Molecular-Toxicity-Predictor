# Project Approach

This document describes the methodology, development philosophy, and key decisions made during The Pocket Toxicologist project.

---

## Development Philosophy

### 1. Ship Over Perfection

> *"A deployed model with 0.72 AUC is infinitely more valuable than a notebook-bound model with 0.76 AUC."* — Gemini 3 (LLM Consultation #006)

The project prioritized building a **working end-to-end system** over achieving perfect model performance. This allowed us to:
- Surface integration issues early
- Get user feedback faster
- Maintain momentum and motivation

### 2. Multi-LLM Consultation

> *"The best expert is the one who seeks ideas from others"*

Complex decisions were made by consulting multiple AI advisors:
1. **Augment** (primary development assistant)
2. **Claude 4.5** (via Vertex AI)
3. **Gemini 3 Pro** (via google-genai SDK)

This prevented tunnel vision and combined diverse problem-solving approaches.

### 3. Wisdom Over Intelligence

Key decisions followed the pattern:
1. Document own assessment first (prevent anchoring bias)
2. Consult external perspectives
3. Evaluate all options critically
4. Make the best decision, not necessarily the popular one

---

## Project Phases

### Phase 1: Data Engineering (Days 1-2)
**Goal**: Build robust data pipeline

1. Downloaded Tox21 dataset (7,823 compounds)
2. Implemented SMILES preprocessing (canonicalization, salt removal)
3. Built graph featurization (39-dim atoms, 10-dim bonds)
4. Created PyG InMemoryDataset with caching

**Key Decision**: Used scaffold split to prevent data leakage (molecules with similar structures should be in the same split).

### Phase 2: Model Development (Days 2-3)
**Goal**: Train functional GNN model

1. Designed 3-layer GCN architecture
2. Implemented MaskedBCELoss for multi-label missing data
3. Added class weighting for imbalanced data
4. Trained with mixed precision (FP16)

**Key Decision**: Stopped training at 73.5% val AUC instead of pushing for 75%+. The MVP was more important.

### Phase 3: Backend API (Day 4)
**Goal**: Production-ready API

1. Built FastAPI backend with Pydantic schemas
2. Implemented inference module with SMILES validation
3. Added CORS for frontend integration
4. Achieved ~9ms latency (22x better than 200ms target)

**Key Decision**: Used port 8020 (not 8000) to avoid conflicts with other projects.

### Phase 4: Frontend (Days 4-5)
**Goal**: Professional user interface

1. Built React + TypeScript + Vite frontend
2. Implemented scientific dark theme
3. Added prediction cards with toxicity indicators
4. Created in-app Demo Mode

**Key Decision**: Implemented in-app Demo Mode instead of WebDriver automation (per LLM Consultation #009-010).

### Phase 5: Explainability & Testing (Day 6)
**Goal**: Complete the remaining requirements

1. Implemented gradient-based atom attribution
2. Created 102 tests (unit, API, integration)
3. Updated documentation

**Key Decision**: Used gradient-based attribution instead of full GNNExplainer for speed and reliability.

---

## Key Technical Decisions

### 1. Graph Neural Network over Fingerprints

| Option | Pros | Cons |
|--------|------|------|
| **GNN (chosen)** | Learns representations, interpretable | More complex |
| Fingerprints | Simple, fast | Fixed features, less interpretable |

**Rationale**: GNNs enable atom-level explainability, which is the "killer feature" for this project.

### 2. Gradient Attribution over GNNExplainer

| Option | Pros | Cons |
|--------|------|------|
| **Gradient (chosen)** | Fast (~15ms), reliable | Less sophisticated |
| GNNExplainer | More accurate | Slow (~500ms), complex setup |

**Rationale**: Speed was critical for interactive use. Gradient method is "good enough" for MVP.

### 3. In-App Demo over WebDriver

| Option | Pros | Cons |
|--------|------|------|
| **In-App Demo (chosen)** | Works everywhere, elegant | More code in frontend |
| WebDriver | Real browser automation | Flaky, viewport issues |

**Rationale**: LLM consultations #009-010 recommended against WebDriver due to reliability issues.

### 4. React + Vite over Next.js

| Option | Pros | Cons |
|--------|------|------|
| **React + Vite (chosen)** | Fast dev, simple | No SSR |
| Next.js | SSR, more features | Overkill for this project |

**Rationale**: This is a single-page application with no SEO needs. Vite provides faster development.

---

## Quality Assurance

### Testing Strategy
```
Unit Tests (55)
    └── Data pipeline: preprocessing, featurization
    └── Model: forward pass, probabilities

API Tests (20)
    └── Endpoints: /health, /tasks, /predict, /explain
    └── Edge cases: invalid SMILES, missing fields

Integration Tests (12)
    └── End-to-end prediction flow
    └── Model loading
    └── API with real model

Explainability Tests (15)
    └── ToxExplainer class
    └── /explain endpoint
```

### Code Quality
- Type hints throughout Python code
- Pydantic schemas for API validation
- Docstrings for all public functions
- Consistent naming conventions

---

## Timeline Summary

| Day | Focus | Outcome |
|-----|-------|---------|
| 1 | Environment setup | WSL2 + CUDA working |
| 2 | Data pipeline | 7,609 processed compounds |
| 3 | Model training | 73.5% val AUC |
| 4 | Backend + Frontend | End-to-end MVP |
| 5 | UI polish + Demo | Professional interface |
| 6 | Testing + Docs | 102 tests, complete docs |

**Total Development Time**: ~6 days (part-time)

