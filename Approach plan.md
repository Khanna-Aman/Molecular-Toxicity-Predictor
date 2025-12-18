# The Pocket Toxicologist - Detailed Implementation Approach

## Project Overview

**The Pocket Toxicologist** is a full-stack molecular toxicity prediction application that combines chemistry domain knowledge with modern AI/ML techniques. The system allows users to draw molecules using a chemical sketcher and receive instant toxicity predictions with explainable AI insights.

### Key Objectives
- Build a production-ready full-stack application
- Implement Graph Neural Networks (GNNs) for molecular property prediction
- Create an intuitive web interface for chemists and researchers
- Provide explainable AI insights highlighting toxic substructures
- Prepare for Kaggle competition participation
- Maintain comprehensive documentation for GitHub publication

---

## System Architecture

### Technology Stack (100% Open Source)

#### Frontend: "The Lab Bench"
- **React.js** (v18+) - Modern UI framework
- **Ketcher** - Open-source chemical structure editor (used by pharmaceutical companies)
- **TypeScript** - Type-safe JavaScript
- **Vite** - Fast build tool and dev server
- **Tailwind CSS** - Utility-first CSS framework (optional, for modern UI)

#### Backend: "The Brain"
- **FastAPI** (Python 3.10+) - Modern, fast web framework
- **Uvicorn** - ASGI server for FastAPI
- **Pydantic** - Data validation
- **Python-multipart** - File upload support

#### AI Engine: "The Logic"
- **PyTorch** (2.0+) - Deep learning framework
- **PyTorch Geometric** - Graph neural network library
- **RDKit** - Chemical informatics toolkit
- **NumPy, Pandas** - Data manipulation

#### Data Processing
- **DeepChem** - Chemistry-focused ML library (for Tox21 dataset access)
- **scikit-learn** - Additional ML utilities

#### Development & Deployment
- **Git** - Version control
- **Docker** (optional) - Containerization
- **Poetry** or **pip + requirements.txt** - Dependency management
- **pytest** - Testing framework
- **Black, flake8** - Code formatting and linting

---

## Hardware Considerations (Windows 11, 8GB GPU, 16GB RAM)

### GPU Setup
- **CUDA Toolkit** (11.8 or 12.1) - For PyTorch GPU support
- **cuDNN** - Deep neural network library
- Verify GPU compatibility: `nvidia-smi` command
- PyTorch with CUDA: Install from official PyTorch website

### Memory Management
- **Batch Size**: Start with 32-64, adjust based on GPU memory
- **Gradient Accumulation**: Use for effective larger batch sizes
- **Mixed Precision Training**: Use `torch.cuda.amp` for memory efficiency
- **DataLoader Workers**: Limit to 2-4 on Windows to avoid memory issues
- **Model Checkpointing**: Save models frequently to avoid re-training

### Windows-Specific Considerations
- Use **WSL2** (Windows Subsystem for Linux) for better compatibility (optional)
- Or use native Windows Python (recommended for simplicity)
- Path separators: Use `pathlib` for cross-platform compatibility
- Process management: Use `multiprocessing` carefully on Windows

---

## Dataset: Tox21 Challenge

### Dataset Details
- **Source**: NIH Tox21 Data Challenge
- **Size**: ~8,000 compounds
- **Tasks**: 12 toxicity endpoints (multi-label classification)
- **Format**: SMILES strings with binary labels
- **Access**: Available via DeepChem or direct download from NIH

### Data Characteristics
- **Class Imbalance**: Common in toxicity datasets (most compounds are non-toxic)
- **Multi-label**: Each compound can have multiple toxicity labels
- **Evaluation Metric**: ROC-AUC per task (standard for Tox21)

### Data Access Methods
1. **DeepChem** (Recommended):
   ```python
   from deepchem.molnet import load_tox21
   tasks, datasets, transformers = load_tox21()
   ```

2. **Direct Download**: From NIH Tox21 website
3. **Kaggle**: Some competitions may provide similar datasets

---

## Implementation Phases

### Phase 1: Environment Setup & Data Engineering (Week 1)

#### Day 1-2: Environment Setup
**Objectives:**
- Set up Python environment
- Install all dependencies
- Verify GPU access
- Initialize Git repository

**Tasks:**
1. Install Python 3.10+ (via python.org or Anaconda)
2. Create virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   ```
3. Install PyTorch with CUDA support:
   ```bash
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
   ```
4. Install core dependencies:
   ```bash
   pip install torch-geometric rdkit-pypi fastapi uvicorn pandas numpy scikit-learn
   ```
5. Verify GPU:
   ```python
   import torch
   print(torch.cuda.is_available())
   print(torch.cuda.get_device_name(0))
   ```
6. Initialize Git repository with `.gitignore`
7. Create project structure

**Project Structure:**
```
pocket-toxicologist/
├── data/
│   ├── raw/
│   ├── processed/
│   └── models/
├── src/
│   ├── data/
│   │   ├── __init__.py
│   │   ├── dataset.py
│   │   ├── featurization.py
│   │   └── preprocessing.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── gcn.py
│   │   └── trainer.py
│   ├── api/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   └── endpoints.py
│   └── explainability/
│       ├── __init__.py
│       └── explainer.py
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
├── notebooks/
│   └── exploration.ipynb
├── tests/
├── docs/
├── .gitignore
├── README.md
├── requirements.txt
└── docker-compose.yml (optional)
```

#### Day 3-5: Data Preprocessing & Featurization
**Objectives:**
- Download and clean Tox21 dataset
- Convert SMILES to graph representations
- Create efficient data loaders

**Key Implementation:**
1. **SMILES Standardization**:
   - Remove salts using RDKit
   - Canonicalize SMILES
   - Handle invalid SMILES
   - Remove duplicates

2. **Graph Featurization**:
   - **Node Features** (Atom-level):
     - Atomic number (one-hot or embedding)
     - Degree (number of connections)
     - Formal charge
     - Hybridization
     - Aromaticity
     - Chirality
     - Total hydrogen count
   
   - **Edge Features** (Bond-level):
     - Bond type (single, double, triple, aromatic)
     - Conjugation
     - Ring membership
   
   - **Graph Structure**:
     - Edge index (connectivity matrix)
     - Node features matrix
     - Edge features matrix (optional)

3. **Data Splitting**:
   - Train: 70%
   - Validation: 15%
   - Test: 15%
   - Use stratified splitting to maintain class distribution

**Deliverable:** `src/data/featurization.py` with `molecule_to_graph()` function

#### Day 6-7: Dataset & DataLoader Creation
**Objectives:**
- Create PyTorch Dataset class
- Implement efficient DataLoader
- Save processed data for quick loading

**Implementation:**
- Custom `Dataset` class inheriting from `torch.utils.data.Dataset`
- Use `torch_geometric.data.Data` objects
- Implement `collate_fn` for batching graphs
- Save processed graphs as `.pt` files
- Create data loading pipeline

**Deliverable:** `src/data/dataset.py` and processed data files

---

### Phase 2: Model Development (Week 2)

#### Day 8-10: GCN Architecture Design
**Objectives:**
- Implement Graph Convolutional Network
- Design appropriate architecture for molecular graphs
- Ensure model fits in 8GB GPU memory

**Architecture Design:**
```
Input: Graph (nodes, edges)
  ↓
GCN Layer 1 (hidden_dim=64) + ReLU + BatchNorm + Dropout(0.1)
  ↓
GCN Layer 2 (hidden_dim=128) + ReLU + BatchNorm + Dropout(0.2)
  ↓
GCN Layer 3 (hidden_dim=256) + ReLU + BatchNorm + Dropout(0.3)
  ↓
Global Mean Pooling (graph-level representation)
  ↓
Linear Layer 1 (256 → 128) + ReLU + Dropout(0.4)
  ↓
Linear Layer 2 (128 → 12)  # 12 toxicity tasks
  ↓
Output: Logits for 12 tasks
```

**Key Design Decisions:**
- Use `GCNConv` from PyTorch Geometric
- Add batch normalization for stability
- Use dropout for regularization
- Global pooling (mean, max, or sum) for graph-level prediction
- Multi-label binary classification head

**Memory Optimization:**
- Use gradient checkpointing if needed
- Limit hidden dimensions
- Use mixed precision training (`torch.cuda.amp`)

**Deliverable:** `src/models/gcn.py` with model class

#### Day 11-13: Training Pipeline
**Objectives:**
- Implement training loop
- Add validation monitoring
- Implement early stopping
- Save model checkpoints

**Training Configuration:**
- **Loss Function**: `BCEWithLogitsLoss` (multi-label classification)
- **Optimizer**: AdamW with learning rate 0.001
- **Learning Rate Scheduler**: ReduceLROnPlateau
- **Batch Size**: 32-64 (adjust based on GPU memory)
- **Epochs**: 100-200 (with early stopping)
- **Early Stopping**: Patience of 10-15 epochs
- **Metrics**: ROC-AUC per task, mean ROC-AUC

**Training Features:**
- Mixed precision training (FP16)
- Gradient clipping (max_norm=1.0)
- Model checkpointing (save best model)
- Training history logging
- TensorBoard integration (optional)

**Deliverable:** `src/models/trainer.py` with training script

#### Day 14: Model Evaluation & Baseline
**Objectives:**
- Evaluate model on test set
- Calculate metrics for all 12 tasks
- Compare with baseline (random, simple ML models)
- Document performance

**Evaluation Metrics:**
- ROC-AUC for each of 12 tasks
- Mean ROC-AUC across tasks
- Precision-Recall curves
- Confusion matrices (thresholded predictions)

**Baseline Comparisons:**
- Random classifier
- Simple ML models (Random Forest, XGBoost on molecular fingerprints)
- Literature benchmarks (if available)

**Deliverable:** Evaluation script and performance report

---

### Phase 3: Backend API Development (Week 3)

#### Day 15-17: FastAPI Setup & Core Endpoints
**Objectives:**
- Set up FastAPI application
- Create prediction endpoint
- Implement model loading
- Add input validation

**API Endpoints:**
1. **POST /predict**
   - Input: `{"smiles": "CCO"}` (ethanol)
   - Output: 
     ```json
     {
       "smiles": "CCO",
       "predictions": {
         "NR-AR": 0.05,
         "NR-AR-LBD": 0.03,
         ...
       },
       "overall_toxicity_score": 0.12,
       "is_toxic": false
     }
     ```

2. **GET /health**
   - Health check endpoint

3. **GET /model/info**
   - Model metadata (version, training date, performance)

**Implementation:**
- Load model on startup (singleton pattern)
- Input validation with Pydantic models
- Error handling for invalid SMILES
- Async/await for non-blocking I/O

**Deliverable:** `src/api/main.py` with FastAPI app

#### Day 18-19: Model Integration
**Objectives:**
- Integrate trained model with API
- Optimize inference speed
- Add caching for repeated predictions

**Optimization:**
- Model in evaluation mode
- Batch predictions if possible
- Use GPU for inference
- Cache common molecules (optional)

**Deliverable:** Working prediction API

#### Day 20-21: Explainability Integration
**Objectives:**
- Implement GNNExplainer
- Return atom/bond importance scores
- Visualize toxic substructures

**Explainability Features:**
1. **GNNExplainer Integration**:
   - Use PyTorch Geometric's `GNNExplainer`
   - Generate node and edge masks
   - Identify important substructures

2. **Enhanced Endpoint: POST /predict/explain**
   - Returns prediction + explanation
   - Highlights toxic atoms/bonds
   - Provides substructure analysis

3. **Output Format**:
   ```json
   {
     "prediction": {...},
     "explanation": {
       "important_atoms": [0, 3, 5],
       "important_bonds": [[0, 1], [3, 4]],
       "toxic_substructure_smiles": "C=O",
       "attention_weights": {...}
     }
   }
   ```

**Deliverable:** `src/explainability/explainer.py` and enhanced API

---

### Phase 4: Frontend Development (Week 4)

#### Day 22-24: React Setup & Ketcher Integration
**Objectives:**
- Initialize React application
- Integrate Ketcher chemical sketcher
- Create basic UI layout

**Ketcher Integration:**
- Install: `npm install ketcher-react` or use Ketcher standalone
- Create molecule editor component
- Handle molecule drawing events
- Extract SMILES from Ketcher

**UI Components:**
- Molecule editor (Ketcher)
- Prediction results display
- Toxicity score visualization
- Explanation visualization (highlighted atoms)

**Deliverable:** Basic React app with Ketcher

#### Day 25-27: API Integration & Results Display
**Objectives:**
- Connect frontend to FastAPI backend
- Display prediction results
- Visualize explainability results

**Features:**
- Fetch predictions from API
- Display toxicity scores for all 12 tasks
- Visualize atom/bond importance
- Show overall toxicity assessment
- Loading states and error handling

**Deliverable:** Functional frontend-backend integration

#### Day 28-30: Polish & Documentation
**Objectives:**
- Improve UI/UX
- Add error handling
- Write comprehensive documentation
- Prepare for GitHub publication

**Documentation Requirements:**
1. **README.md**:
   - Project overview (dual audience: chemists & data scientists)
   - Installation instructions
   - Usage guide
   - Architecture overview
   - Performance metrics
   - Contributing guidelines
   - License

2. **API Documentation**:
   - OpenAPI/Swagger docs (auto-generated by FastAPI)
   - Endpoint descriptions
   - Example requests/responses

3. **Code Documentation**:
   - Docstrings for all functions/classes
   - Inline comments for complex logic
   - Type hints throughout

4. **Additional Docs** (in `docs/`):
   - Data processing pipeline
   - Model architecture details
   - Training procedure
   - Deployment guide
   - Kaggle competition guide

**Deliverable:** Polished application with comprehensive docs

---

## Kaggle Competition Preparation

### Competition Strategy

#### 1. Data Preparation
- Ensure data format matches competition requirements
- Handle test set predictions properly
- Follow competition data usage rules

#### 2. Model Optimization
- **Ensemble Methods**: Combine multiple models
  - Train multiple GCNs with different seeds
  - Use different architectures (GCN, GAT, GraphSAGE)
  - Average predictions
- **Hyperparameter Tuning**:
  - Use Optuna or similar for automated tuning
  - Focus on learning rate, hidden dimensions, dropout
- **Cross-Validation**:
  - Implement k-fold CV (k=5)
  - Use stratified splits
  - Monitor overfitting

#### 3. Feature Engineering
- **Molecular Descriptors**: Add RDKit descriptors as additional features
- **Fingerprints**: Combine with ECFP/Morgan fingerprints
- **Graph Augmentation**: Use data augmentation (graph isomorphism)

#### 4. Submission Format
- Ensure predictions match competition format exactly
- Handle multi-label predictions correctly
- Submit probabilities (not binary predictions)

#### 5. Code Requirements
- Make code reproducible (set random seeds)
- Document all preprocessing steps
- Include model weights or training script
- Follow Kaggle notebook/kernel requirements

---

## Testing Strategy

### Unit Tests
- Data preprocessing functions
- Graph featurization
- Model forward pass
- API endpoints

### Integration Tests
- End-to-end prediction pipeline
- Frontend-backend communication
- Model loading and inference

### Performance Tests
- Inference latency
- Throughput (predictions per second)
- Memory usage

---

## Deployment Considerations

### Local Development
- Run FastAPI with Uvicorn: `uvicorn src.api.main:app --reload`
- Run React dev server: `npm run dev`
- Use environment variables for configuration

### Production Deployment (Future)
- **Backend**: Deploy FastAPI to cloud (AWS, GCP, Azure) or use Railway/Render
- **Frontend**: Deploy React to Vercel, Netlify, or GitHub Pages
- **Model Serving**: Consider TorchServe or ONNX for optimized inference
- **Docker**: Containerize application for easy deployment

---

## Performance Targets

### Model Performance
- **Baseline**: Mean ROC-AUC > 0.65
- **Target**: Mean ROC-AUC > 0.75
- **Stretch**: Mean ROC-AUC > 0.80

### System Performance
- **Inference Time**: < 100ms per molecule (on GPU)
- **API Response Time**: < 200ms (including network)
- **Frontend Load Time**: < 2 seconds

---

## Risk Mitigation

### Technical Risks
1. **GPU Memory Issues**:
   - Mitigation: Use gradient accumulation, smaller batches, mixed precision
   
2. **Ketcher Integration Complexity**:
   - Mitigation: Use Ketcher standalone version, extensive documentation review
   
3. **Windows Compatibility**:
   - Mitigation: Test early, use pathlib, consider WSL2 if needed

### Data Risks
1. **Dataset Availability**:
   - Mitigation: Download early, have backup sources
   
2. **Data Quality**:
   - Mitigation: Extensive data validation, handle edge cases

### Timeline Risks
1. **Scope Creep**:
   - Mitigation: Stick to MVP, defer nice-to-have features
   
2. **Integration Issues**:
   - Mitigation: Test integration early, use mock data

---

## Success Criteria

### Technical Success
- ✅ Model trains successfully on Tox21 dataset
- ✅ API serves predictions with < 200ms latency
- ✅ Frontend displays molecules and predictions correctly
- ✅ Explainability features work and provide insights

### Documentation Success
- ✅ README is clear for both technical and non-technical audiences
- ✅ Code is well-documented with docstrings
- ✅ API documentation is complete
- ✅ Deployment guide is available

### Competition Success
- ✅ Code runs reproducibly
- ✅ Submissions follow competition format
- ✅ Performance is competitive (top 50% at minimum)

---

## Next Steps After MVP

### Potential Enhancements
1. **Additional Datasets**: Expand to other toxicity datasets
2. **Advanced Models**: Try GAT, GraphSAGE, Transformer-based GNNs
3. **Active Learning**: Implement for model improvement
4. **Database**: Store prediction history
5. **User Accounts**: Multi-user support
6. **Batch Processing**: Upload multiple molecules
7. **Export Features**: Download predictions as CSV/JSON

---

## Resources & References

### Documentation
- [PyTorch Geometric Documentation](https://pytorch-geometric.readthedocs.io/)
- [RDKit Documentation](https://www.rdkit.org/docs/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Ketcher Documentation](https://lifescience.opensource.epam.com/ketcher/)
- [DeepChem Documentation](https://deepchem.readthedocs.io/)

### Papers
- Kipf & Welling (2017): "Semi-Supervised Classification with Graph Convolutional Networks"
- Tox21 Challenge papers and benchmarks
- GNN explainability papers (GNNExplainer)

### Datasets
- Tox21: https://tripod.nih.gov/tox21/
- MoleculeNet: https://moleculenet.org/

---

## Conclusion

This approach provides a comprehensive, step-by-step plan to build The Pocket Toxicologist from scratch. The plan is designed to be:
- **Realistic**: Accounts for hardware constraints
- **Modular**: Each phase can be completed independently
- **Documented**: Emphasizes documentation throughout
- **Competition-Ready**: Prepares for Kaggle submission
- **Open Source**: Uses only open-source technologies

Follow this plan systematically, and you'll have a production-ready application that showcases both chemistry and data science expertise.

