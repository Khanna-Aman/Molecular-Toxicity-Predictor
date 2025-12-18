# Development Process

This document describes the development workflow, tools, and practices used in The Pocket Toxicologist project.

---

## Workflow Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    Development Cycle                         │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  1. PLAN         2. IMPLEMENT      3. TEST       4. DOCUMENT │
│  ┌──────┐        ┌──────────┐      ┌──────┐     ┌──────────┐ │
│  │Backlog│ ───▶  │  Code    │ ───▶ │pytest│ ───▶│  Docs    │ │
│  │ Task │        │  + LLM   │      │ 102  │     │  Update  │ │
│  └──────┘        │ Consult  │      │tests │     └──────────┘ │
│                  └──────────┘      └──────┘                  │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## Task Management

### Backlog System

Tasks are tracked in `backlog/` using markdown files:

```
backlog/
├── pending/      # Tasks not yet started
├── active/       # Tasks in progress
├── completed/    # Finished tasks
├── templates/    # Task templates
└── README.md     # System documentation
```

### Task File Format

```markdown
# TASK-XXX: Task Name

## Status
- **Current**: Pending | Active | Complete
- **Created**: DD-Mon-YYYY
- **Completed**: DD-Mon-YYYY

## Objective
What this task accomplishes.

## Acceptance Criteria
- [ ] Criterion 1
- [ ] Criterion 2

## Activity Log
- Date: What was done
```

### Task Lifecycle

```
pending/ ──▶ active/ ──▶ completed/
   │            │             │
   │ Start      │ Complete    │
   └────────────┴─────────────┘
```

---

## LLM Consultation Framework

### When to Consult

Use multi-LLM consultation for:
- Architecture decisions
- Complex debugging
- Trade-off analysis
- Unfamiliar domain problems

**Don't consult for**:
- Simple implementation tasks
- Well-documented patterns
- Personal preference choices

### Consultation Process

```
1. Write Your Assessment First
   └── Prevents anchoring bias
   └── Documents your reasoning

2. Consult Claude 4.5
   └── Technical depth
   └── Architecture advice

3. Consult Gemini 3 Pro
   └── Alternative perspectives
   └── Practical recommendations

4. Synthesize & Decide
   └── Evaluate all options
   └── Make informed choice
```

### Running Consultations

```powershell
# Full 3-way consultation
python scripts/ask_llm.py 00X_topic --with-my-assessment

# Single LLM
python scripts/ask_llm.py 00X_topic --claude-only
python scripts/ask_llm.py 00X_topic --gemini-only
```

### Consultation Logs

Saved to `llm_consultations/`:
```
00X_01_augment_DD_Mon_YYYY_HH-MM.md
00X_02_claude45_DD_Mon_YYYY_HH-MM.md
00X_03_gemini3_DD_Mon_YYYY_HH-MM.md
```

---

## Development Environment

### Setup Commands

```powershell
# Backend (PowerShell)
cd "C:\_VK_Code\9999-Aman-Projects\01-Molecular Toxicity Predictor"
python -m uvicorn src.api.main:app --host 127.0.0.1 --port 8020 --reload

# Frontend (separate terminal)
cd frontend
npm run dev

# Tests
python -m pytest tests/ -v
```

### Port Configuration

| Service | Port | Notes |
|---------|------|-------|
| Frontend | 3020 | Vite dev server |
| Backend | 8020 | FastAPI/Uvicorn |
| API Docs | 8020/docs | Swagger UI |

> **Important**: Avoid ports 3000-3010 and 8000-8010 (conflict with other apps)

---

## Testing Practices

### Test Structure

```
tests/
├── conftest.py              # Shared fixtures
├── test_data/
│   ├── test_preprocessing.py
│   └── test_featurization.py
├── test_models/
│   └── test_gcn.py
├── test_api/
│   ├── conftest.py          # API fixtures
│   └── test_endpoints.py
├── test_explainability/
│   └── test_gnn_explainer.py
└── test_integration/
    └── test_prediction_flow.py
```

### Running Tests

```powershell
# All tests
pytest tests/ -v

# Specific module
pytest tests/test_api/ -v

# With coverage
pytest tests/ --cov=src --cov-report=html
```

### Test Categories

| Category | Count | Purpose |
|----------|-------|---------|
| Unit | 55 | Individual functions |
| API | 20 | HTTP endpoints |
| Integration | 12 | End-to-end flows |
| Explainability | 15 | Attribution module |

---

## Code Quality

### Python Style

- Type hints for all function signatures
- Docstrings for public functions
- PEP 8 naming conventions
- Maximum line length: 100 characters

### Documentation

- README.md: Project overview
- docs/: Technical documentation
- Code: Inline comments for complex logic

### Git Workflow

```
main
  │
  ├── feature/xxx  (feature branches)
  │
  └── fix/xxx      (bug fixes)
```

---

## Key Files

| File | Purpose |
|------|---------|
| `src/api/main.py` | FastAPI application |
| `src/models/gcn.py` | ToxGCN model |
| `src/inference/predictor.py` | Prediction interface |
| `src/explainability/gnn_explainer.py` | Attribution |
| `frontend/src/App.tsx` | React application |
| `tests/conftest.py` | Test fixtures |

---

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| Port in use | Use 8020/3020, not 8000/3000 |
| Model not found | Check `data/models/best_model.pt` exists |
| Import errors | Activate virtual environment |
| CUDA errors | Use CPU with `device='cpu'` |

### Debug Commands

```powershell
# Check model
python -c "from src.inference import ToxPredictor; p = ToxPredictor('data/models/best_model.pt'); print(p.predict('CCO'))"

# Check API
curl http://localhost:8020/health

# Check tests
pytest tests/ -v --tb=short
```

