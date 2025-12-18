# The Pocket Toxicologist

A full-stack molecular toxicity prediction application using Graph Neural Networks (GNNs).

[![Tests](https://img.shields.io/badge/tests-102%20passed-brightgreen)]()
[![Python](https://img.shields.io/badge/python-3.10+-blue)]()
[![License](https://img.shields.io/badge/license-MIT-green)]()

## Overview

**The Pocket Toxicologist** is a professional application that combines chemistry domain knowledge with modern AI/ML techniques. Enter a SMILES string or use the demo mode to see instant toxicity predictions with explainable AI insights.

### Key Features

- 🧪 **SMILES Input**: Enter molecular structures as SMILES strings
- 🤖 **AI-Powered Predictions**: Graph Convolutional Networks (GCNs) trained on Tox21 dataset
- 📊 **Multi-Task Classification**: Predicts 12 different toxicity endpoints simultaneously
- 🔍 **Explainable AI**: Atom-level importance scores showing which parts contribute to toxicity
- 🚀 **Production-Ready**: FastAPI backend (~9ms latency) with React frontend
- 🎬 **Interactive Demo**: Built-in demo mode with guided tour of features

## Architecture

```
Frontend (React + Ketcher) → Backend (FastAPI) → AI Engine (PyTorch Geometric + RDKit)
```

### Technology Stack

- **Frontend**: React.js, TypeScript, Ketcher, Vite
- **Backend**: FastAPI (Python)
- **AI Engine**: PyTorch Geometric, RDKit
- **Data**: Tox21 Challenge Dataset (~8,000 compounds)

## Project Structure

```
├── src/                    # Source code
│   ├── data/              # Data processing
│   ├── models/            # GCN model
│   ├── api/               # FastAPI backend
│   └── explainability/    # GNNExplainer
├── frontend/              # React application
├── data/                  # Data files (not in git)
├── notebooks/             # Jupyter notebooks
├── tests/                 # Test files
└── docs/                  # Documentation
```

## Getting Started

### Prerequisites

- **WSL2 with Ubuntu-22.04** (recommended) or Windows 11 / Linux / macOS
- Python 3.10+
- Node.js 18+ (for frontend)
- CUDA-capable GPU (8GB+ recommended)
- NVIDIA drivers with WSL2 support (if using WSL2)

### Installation

**⚠️ IMPORTANT**: This project **requires** a Python virtual environment (venv) to avoid conflicts with system libraries.

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd "01-Molecular Toxicity Predictor"
   ```

2. **Set up Python virtual environment (REQUIRED)**
   
   **WSL2 (Recommended)**:
   ```bash
   wsl -d Ubuntu-22.04
   cd ~/projects/pocket-toxicologist
   python3 -m venv pocket-toxicologist-venv
   source pocket-toxicologist-venv/bin/activate
   ```
   
   **Windows**:
   ```bash
   python -m venv pocket-toxicologist-venv
   pocket-toxicologist-venv\Scripts\activate
   ```
   
   **Note**: Custom venv name `pocket-toxicologist-venv` is used to avoid conflicts with other projects.
   
   **Note**: Always activate the venv before working on this project. See [Project Requirements](docs/PROJECT_REQUIREMENTS.md) for details.

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up frontend** (when available)
   ```bash
   cd frontend
   npm install
   ```

### Quick Start

**1. Start the Backend API** (port 8020):
```bash
uvicorn src.api.main:app --host 0.0.0.0 --port 8020 --reload
```

**2. Start the Frontend** (port 3020):
```bash
cd frontend
npm run dev
```

**3. Open in browser**: http://localhost:3020

### API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check and model status |
| `/tasks` | GET | List of 12 Tox21 toxicity endpoints |
| `/predict` | POST | Predict toxicity for a SMILES string |
| `/explain` | POST | Get atom-level importance scores |

**Example prediction**:
```bash
curl -X POST http://localhost:8020/predict \
  -H "Content-Type: application/json" \
  -d '{"smiles": "CCO"}'
```

## Model Performance

| Metric | Value |
|--------|-------|
| **Validation AUC** | 73.5% |
| **Test AUC** | 69.0% |
| **Parameters** | 79,116 |
| **Inference Latency** | ~9ms |
| **Model Size** | 0.3 MB |

## Project Status

✅ **MVP Complete** - Last Updated: 15-Dec-2024

| Component | Status | Details |
|-----------|--------|---------|
| Data Pipeline | ✅ Complete | 7,609 compounds, 12 tasks |
| GCN Model | ✅ Complete | 3-layer GCN, 73.5% val AUC |
| FastAPI Backend | ✅ Complete | 4 endpoints, ~9ms latency |
| React Frontend | ✅ Complete | Dark theme, demo mode |
| GNNExplainer | ✅ Complete | Atom-level attributions |
| Test Suite | ✅ Complete | 102 tests passing |

## Documentation

- [API Documentation](docs/API.md) - Endpoint reference
- [Backlog System](backlog/README.md) - Task tracking
- [Port Configuration](docs/PORT_CONFIGURATION.md) - Port usage guide

## License

MIT License - See [LICENSE](LICENSE) for details.

## Acknowledgments

- **Tox21 Challenge Dataset** (NIH/NCATS)
- **PyTorch Geometric** team
- **RDKit** community

---

**Version**: 1.0.0 | **Tests**: 102 passed | **Coverage**: Core modules

