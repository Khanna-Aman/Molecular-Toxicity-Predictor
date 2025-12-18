# Project Structure

This document outlines the recommended directory structure for The Pocket Toxicologist project.

```
pocket-toxicologist/
│
├── data/                          # Data directory (not in git)
│   ├── raw/                       # Raw datasets
│   │   └── tox21/                 # Tox21 dataset files
│   ├── processed/                 # Processed data
│   │   ├── graphs/                # Processed graph files (.pt)
│   │   ├── train.pt
│   │   ├── val.pt
│   │   └── test.pt
│   └── models/                    # Trained model checkpoints
│       ├── best_model.pth
│       └── checkpoints/           # Training checkpoints
│
├── src/                           # Source code
│   ├── data/                      # Data processing modules
│   │   ├── __init__.py
│   │   ├── dataset.py             # PyTorch Dataset class
│   │   ├── featurization.py       # SMILES to graph conversion
│   │   └── preprocessing.py       # Data cleaning and standardization
│   │
│   ├── models/                    # Model definitions and training
│   │   ├── __init__.py
│   │   ├── gcn.py                 # GCN model architecture
│   │   └── trainer.py             # Training script
│   │
│   ├── api/                       # FastAPI backend
│   │   ├── __init__.py
│   │   ├── main.py                # FastAPI app and routes
│   │   ├── endpoints.py           # API endpoint definitions
│   │   └── schemas.py             # Pydantic models for validation
│   │
│   └── explainability/            # Explainability module
│       ├── __init__.py
│       └── explainer.py           # GNNExplainer integration
│
├── frontend/                      # React frontend
│   ├── src/
│   │   ├── components/            # React components
│   │   │   ├── MoleculeEditor.tsx
│   │   │   ├── PredictionResults.tsx
│   │   │   └── ExplanationView.tsx
│   │   ├── services/              # API service functions
│   │   │   └── api.ts
│   │   ├── types/                 # TypeScript type definitions
│   │   │   └── index.ts
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── public/
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
│
├── notebooks/                     # Jupyter notebooks for exploration
│   ├── data_exploration.ipynb
│   ├── model_analysis.ipynb
│   └── visualization.ipynb
│
├── tests/                         # Test files
│   ├── test_data/
│   ├── test_models/
│   ├── test_api/
│   └── test_integration/
│
├── docs/                          # Additional documentation
│   ├── data_pipeline.md
│   ├── model_architecture.md
│   ├── training_procedure.md
│   ├── deployment_guide.md
│   └── kaggle_guide.md
│
├── scripts/                       # Utility scripts
│   ├── download_data.py
│   ├── process_data.py
│   └── train_model.py
│
├── .gitignore                     # Git ignore rules
├── .env.example                   # Environment variables template
├── README.md                      # Main project documentation
├── CONTRIBUTING.md                # Contribution guidelines
├── LICENSE                        # License file (MIT recommended)
├── requirements.txt               # Python dependencies
├── pyproject.toml                 # Alternative: Poetry configuration
├── Approach plan.md               # This detailed approach plan
├── TASK_LIST.md                  # Task tracking list
├── PROJECT_STRUCTURE.md          # This file
│
└── docker-compose.yml             # Docker configuration (optional)
```

## Directory Descriptions

### `/data`
- Contains all data files (should be in `.gitignore`)
- Raw data from sources
- Processed data ready for training
- Trained model checkpoints

### `/src`
- Main source code organized by functionality
- Follows Python package structure
- Each module has clear responsibilities

### `/frontend`
- React application with TypeScript
- Component-based architecture
- Separate API service layer

### `/notebooks`
- Jupyter notebooks for exploration and analysis
- Useful for data analysis and visualization
- Can be converted to documentation

### `/tests`
- Unit tests, integration tests, and performance tests
- Organized by module being tested

### `/docs`
- Additional documentation beyond README
- Detailed guides for specific topics
- Useful for contributors and users

### `/scripts`
- Standalone utility scripts
- Data download, processing, training scripts
- Can be run independently

## File Naming Conventions

- **Python files**: `snake_case.py`
- **React components**: `PascalCase.tsx`
- **TypeScript types**: `camelCase.ts`
- **Config files**: `lowercase` (e.g., `package.json`, `requirements.txt`)
- **Documentation**: `Pascal Case.md` or `snake_case.md`

## Important Files

### `.gitignore`
Should include:
- `data/` (except maybe example data)
- `__pycache__/`
- `*.pyc`
- `.venv/`, `venv/`
- `node_modules/`
- `.env`
- `*.pth`, `*.pt` (large model files)
- `.ipynb_checkpoints/`
- IDE files (`.vscode/`, `.idea/`)

### `requirements.txt`
Should include pinned versions for reproducibility:
```
torch==2.1.0
torch-geometric==2.4.0
rdkit-pypi==2023.3.1
fastapi==0.104.1
uvicorn==0.24.0
...
```

### `README.md`
Should include:
- Project overview
- Installation instructions
- Quick start guide
- Architecture overview
- Performance metrics
- Contributing guidelines
- License information

## Setup Commands

### Backend Setup
```bash
# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Run API
uvicorn src.api.main:app --reload
```

### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

## Notes

- Keep data files out of version control (use `.gitignore`)
- Use relative imports within the `src/` package
- Maintain consistent code style (Black for Python, Prettier for TypeScript)
- Document all public functions and classes
- Keep configuration in environment variables or config files

