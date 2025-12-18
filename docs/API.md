# API Documentation

The Pocket Toxicologist API provides endpoints for molecular toxicity prediction using Graph Neural Networks.

**Base URL**: `http://localhost:8020`

## Endpoints

### GET /health

Health check endpoint to verify API and model status.

**Response**:
```json
{
  "status": "healthy",
  "model_loaded": true,
  "device": "cuda"
}
```

---

### GET /tasks

Returns the list of 12 Tox21 toxicity endpoints.

**Response**:
```json
{
  "tasks": [
    "NR-AR", "NR-AR-LBD", "NR-AhR", "NR-Aromatase",
    "NR-ER", "NR-ER-LBD", "NR-PPAR-gamma", "SR-ARE",
    "SR-ATAD5", "SR-HSE", "SR-MMP", "SR-p53"
  ],
  "count": 12
}
```

**Task Descriptions**:
| Task | Full Name | Category |
|------|-----------|----------|
| NR-AR | Androgen Receptor | Nuclear Receptor |
| NR-AR-LBD | AR Ligand Binding Domain | Nuclear Receptor |
| NR-AhR | Aryl Hydrocarbon Receptor | Nuclear Receptor |
| NR-Aromatase | Aromatase | Nuclear Receptor |
| NR-ER | Estrogen Receptor | Nuclear Receptor |
| NR-ER-LBD | ER Ligand Binding Domain | Nuclear Receptor |
| NR-PPAR-gamma | PPAR-gamma | Nuclear Receptor |
| SR-ARE | Antioxidant Response Element | Stress Response |
| SR-ATAD5 | ATAD5 | Stress Response |
| SR-HSE | Heat Shock Element | Stress Response |
| SR-MMP | Mitochondrial Membrane Potential | Stress Response |
| SR-p53 | p53 Tumor Suppressor | Stress Response |

---

### POST /predict

Predict toxicity for a molecule given its SMILES string.

**Request Body**:
```json
{
  "smiles": "CCO"
}
```

**Response** (valid SMILES):
```json
{
  "smiles": "CCO",
  "is_valid": true,
  "predictions": [
    {"task": "NR-AR", "probability": 0.0168, "is_toxic": false},
    {"task": "NR-AhR", "probability": 0.0234, "is_toxic": false},
    ...
  ],
  "latency_ms": 8.52
}
```

**Response** (invalid SMILES):
```json
{
  "smiles": "invalid",
  "is_valid": false,
  "predictions": null,
  "error": "Invalid SMILES: 'invalid' could not be parsed",
  "latency_ms": 0.12
}
```

---

### POST /explain

Get atom-level importance scores for a toxicity prediction.

**Request Body**:
```json
{
  "smiles": "CCO",
  "task": "NR-AR"
}
```

**Response**:
```json
{
  "smiles": "CCO",
  "task": "NR-AR",
  "is_valid": true,
  "prediction": 0.0168,
  "atom_importance": [0.3354, 0.3712, 0.2935],
  "atom_symbols": ["C", "C", "O"],
  "top_atoms": [
    {"index": 1, "symbol": "C", "importance": 0.3712},
    {"index": 0, "symbol": "C", "importance": 0.3354},
    {"index": 2, "symbol": "O", "importance": 0.2935}
  ],
  "latency_ms": 15.23
}
```

**Fields**:
- `atom_importance`: Normalized importance scores (sum to 1.0)
- `atom_symbols`: Element symbols in molecule order
- `top_atoms`: Top 5 most important atoms, sorted by importance

---

## Error Handling

All endpoints return appropriate HTTP status codes:

| Code | Description |
|------|-------------|
| 200 | Success |
| 422 | Validation error (missing/invalid fields) |
| 503 | Model not loaded |

Invalid SMILES strings return `200` with `is_valid: false` rather than an error code.

---

## Example Usage

### Python
```python
import requests

response = requests.post(
    "http://localhost:8020/predict",
    json={"smiles": "c1ccccc1"}  # Benzene
)
data = response.json()
print(f"Toxic endpoints: {[p['task'] for p in data['predictions'] if p['is_toxic']]}")
```

### cURL
```bash
curl -X POST http://localhost:8020/predict \
  -H "Content-Type: application/json" \
  -d '{"smiles": "CC(=O)O"}'
```

### JavaScript
```javascript
const response = await fetch('http://localhost:8020/predict', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ smiles: 'CCO' })
});
const data = await response.json();
```

