# Future Improvements

This document outlines potential enhancements for The Pocket Toxicologist.

---

## Priority 1: Model Performance

### 1.1 Extended Training
**Current**: 73.5% val AUC after early stopping
**Target**: 78-80% val AUC

**Actions:**
- Run 100+ epochs with proper learning rate scheduling
- Implement per-task early stopping
- Use ensemble of 5 models with different seeds

### 1.2 Architecture Improvements
**Options:**
| Architecture | Expected Gain | Complexity |
|--------------|---------------|------------|
| GAT (attention) | +2-3% AUC | Medium |
| GIN (isomorphism) | +1-2% AUC | Low |
| Pre-trained embeddings | +3-5% AUC | High |

**Recommendation**: Try Graph Attention Networks (GAT) first—attention weights also serve as explanations.

### 1.3 Feature Engineering
- Add RDKit molecular descriptors (MW, LogP, TPSA)
- Include Morgan fingerprints as auxiliary input
- Experiment with 3D conformer features

---

## Priority 2: User Experience

### 2.1 Ketcher Integration
**What**: Add chemical structure drawing interface
**Why**: Users can draw molecules instead of typing SMILES
**How**: Embed Ketcher (open-source by EPAM)

### 2.2 2D Molecule Visualization
**What**: Render molecules with atom importance highlighting
**Why**: Visual explanations are more intuitive
**How**: Use RDKit's SVG generation with atom coloring

### 2.3 Batch Prediction
**What**: Upload CSV of SMILES for bulk prediction
**Why**: Real-world use case for drug discovery pipelines
**How**: Add `/predict/batch` endpoint + file upload UI

### 2.4 Prediction History
**What**: Track recent predictions for comparison
**Why**: Users often compare similar molecules
**How**: localStorage or backend database

---

## Priority 3: Production Readiness

### 3.1 Containerization
```dockerfile
# Example Dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8020
CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8020"]
```

### 3.2 CI/CD Pipeline
```yaml
# GitHub Actions workflow
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Run tests
        run: pytest tests/ -v
```

### 3.3 Monitoring
- Add Prometheus metrics endpoint
- Track prediction latency, request count, error rate
- Set up Grafana dashboard

### 3.4 Rate Limiting
- Implement request rate limiting
- Add API key authentication for production
- Cache frequent predictions

---

## Priority 4: Scientific Extensions

### 4.1 Additional Datasets
| Dataset | Compounds | Endpoints | Purpose |
|---------|-----------|-----------|---------|
| SIDER | 1,427 | 27 | Drug side effects |
| ClinTox | 1,478 | 2 | Clinical toxicity |
| BBBP | 2,039 | 1 | Blood-brain barrier |
| MUV | 93,087 | 17 | Virtual screening |

### 4.2 Uncertainty Quantification
**What**: Provide confidence intervals for predictions
**Why**: Scientists need to know when to trust predictions
**How**: Monte Carlo dropout or ensemble variance

### 4.3 Similar Molecule Search
**What**: Find similar compounds in training data
**Why**: Explain predictions by analogy
**How**: Nearest neighbor search in embedding space

### 4.4 ADMET Profile
**What**: Predict Absorption, Distribution, Metabolism, Excretion, Toxicity
**Why**: Full drug-likeness assessment
**How**: Multi-task learning with additional datasets

---

## Priority 5: Documentation & Community

### 5.1 Interactive Tutorial
- Jupyter notebook walkthrough
- Google Colab version for easy access
- Video tutorial for non-technical users

### 5.2 API Client Libraries
```python
# Python client
from pocket_tox import ToxClient
client = ToxClient("http://localhost:8020")
result = client.predict("CCO")
```

### 5.3 Kaggle Competition Submission
- Format predictions for Tox21 challenge
- Document reproducibility steps
- Submit to leaderboard

### 5.4 Academic Publication
- Write up methodology as technical report
- Compare with published baselines
- Open-source model weights

---

## Implementation Roadmap

| Phase | Focus | Timeline |
|-------|-------|----------|
| **Phase 2.1** | Extended training, GAT | 1 week |
| **Phase 2.2** | Ketcher, 2D visualization | 1 week |
| **Phase 2.3** | Docker, CI/CD | 2-3 days |
| **Phase 3.0** | Additional datasets, ADMET | 2 weeks |

---

## Quick Wins (< 1 day each)

1. ☐ Add loading spinner during prediction
2. ☐ Show prediction confidence (model uncertainty)
3. ☐ Copy SMILES to clipboard button
4. ☐ Export predictions as JSON/CSV
5. ☐ Dark/light theme toggle
6. ☐ Mobile-responsive improvements
7. ☐ Keyboard shortcuts (Enter to predict)
8. ☐ Input validation with helpful error messages

---

## Not Recommended

| Feature | Why Not |
|---------|---------|
| Complex GNN (10+ layers) | Diminishing returns, slower |
| Real-time training | Out of scope for web app |
| Custom tokenizer | RDKit canonicalization is sufficient |
| GraphQL API | REST is simpler, sufficient for this use case |

