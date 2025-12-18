"""
Generate infographics for the Pocket Toxicologist project using Gemini.
"""

import os
import json
from pathlib import Path

# Infographic definitions
INFOGRAPHICS = [
    {
        "id": "01_project_overview",
        "title": "The Pocket Toxicologist",
        "prompt": """Create a professional infographic titled "The Pocket Toxicologist - AI-Powered Molecular Toxicity Prediction"

CONTENT:
- Tagline: "Predict chemical toxicity in milliseconds using Graph Neural Networks"
- Key Features:
  • SMILES molecular input
  • 12 toxicity endpoint predictions
  • Real-time inference (~9ms)
  • 73.5% validation accuracy
- Visual: Molecule structure → AI Brain → Safety Report

STYLE: Modern tech infographic, dark blue/purple gradient background, clean white text, molecular structure icons, neural network visualization. 16:9 aspect ratio."""
    },
    {
        "id": "02_system_architecture",
        "title": "System Architecture",
        "prompt": """Create a professional infographic titled "System Architecture - The Pocket Toxicologist"

CONTENT:
- Three-tier architecture diagram:
  1. FRONTEND (React + TypeScript)
     - SMILES input form
     - Interactive results display
     - Demo mode with guided tour
  2. BACKEND (FastAPI + Python)
     - /predict endpoint
     - /explain endpoint (XAI)
     - Model inference engine
  3. ML MODEL (PyTorch GCN)
     - Graph Convolutional Network
     - Trained on Tox21 dataset
     - 12 toxicity classifiers

STYLE: Clean architecture diagram, boxes connected with arrows, tech logos, dark theme with blue/purple accents. 16:9 aspect ratio."""
    },
    {
        "id": "03_ml_pipeline",
        "title": "ML Pipeline",
        "prompt": """Create a professional infographic titled "Machine Learning Pipeline"

CONTENT - Show the flow:
1. INPUT: SMILES String "CCO" (Ethanol)
2. PARSING: RDKit molecular parsing
3. GRAPH: Convert to molecular graph (atoms=nodes, bonds=edges)
4. FEATURES: Node features (atomic number, degree, charge, etc.)
5. GCN: 3-layer Graph Convolutional Network
6. OUTPUT: 12 toxicity probability scores

Include metrics:
- Training: 7,831 molecules
- Validation AUC: 73.5%
- Inference: ~9ms

STYLE: Horizontal flow diagram, icons for each step, gradient background, modern tech aesthetic. 16:9 aspect ratio."""
    },
    {
        "id": "04_tox21_dataset",
        "title": "Tox21 Dataset",
        "prompt": """Create a professional infographic titled "Tox21 Dataset - 12 Toxicity Endpoints"

CONTENT:
The 12 toxicity assays:
1. NR-AR (Androgen Receptor)
2. NR-AR-LBD (AR Ligand Binding)
3. NR-AhR (Aryl Hydrocarbon Receptor)
4. NR-Aromatase
5. NR-ER (Estrogen Receptor)
6. NR-ER-LBD (ER Ligand Binding)
7. NR-PPAR-gamma
8. SR-ARE (Antioxidant Response)
9. SR-ATAD5 (Genotoxicity)
10. SR-HSE (Heat Shock)
11. SR-MMP (Mitochondrial)
12. SR-p53 (Tumor Suppressor)

Dataset Stats:
- 8,014 total molecules
- 80/10/10 train/val/test split
- Binary classification per endpoint

STYLE: Grid layout with icons for each endpoint, color-coded by category (NR vs SR), scientific aesthetic. 16:9 aspect ratio."""
    },
    {
        "id": "05_prediction_flow",
        "title": "Prediction Flow",
        "prompt": """Create a professional infographic titled "How Predictions Work"

CONTENT - User journey:
1. USER enters SMILES: "c1ccccc1" (Benzene)
2. FRONTEND sends POST request to /predict
3. BACKEND validates SMILES with RDKit
4. MODEL converts to graph, runs GCN inference
5. RESULTS: 12 toxicity probabilities returned
6. DISPLAY: Color-coded cards (green=safe, red=toxic)

Show example result:
- Benzene: HIGH RISK
- 8/12 endpoints flagged toxic
- Latency: 8.5ms

STYLE: Vertical flow with user icon at top, server in middle, results at bottom. Dark theme, neon accents. 16:9 aspect ratio."""
    },
    {
        "id": "06_gcn_explained",
        "title": "Graph Neural Networks",
        "prompt": """Create a professional infographic titled "How Graph Neural Networks Understand Molecules"

CONTENT:
1. MOLECULES AS GRAPHS
   - Atoms = Nodes
   - Bonds = Edges
   - Show benzene ring as graph

2. MESSAGE PASSING
   - Each node aggregates neighbor information
   - 3 layers of convolution
   - Learn structural patterns

3. GRAPH POOLING
   - Combine all node features
   - Create single graph embedding
   - 128-dimensional vector

4. CLASSIFICATION
   - Dense layers for each endpoint
   - Sigmoid activation
   - Probability output

STYLE: Educational diagram, molecule-to-graph transformation visual, neural network layers, scientific but accessible. 16:9 aspect ratio."""
    },
    {
        "id": "07_tech_stack",
        "title": "Technology Stack",
        "prompt": """Create a professional infographic titled "Technology Stack"

CONTENT - Organized by layer:

FRONTEND:
- React 19
- TypeScript
- Vite
- Recharts

BACKEND:
- Python 3.11
- FastAPI
- Uvicorn
- Pydantic

ML/DATA:
- PyTorch
- PyTorch Geometric
- RDKit
- NumPy

DEVOPS:
- Git
- VS Code
- Pytest

STYLE: Tech logo grid, organized by category, dark background with colorful logos, modern developer aesthetic. 16:9 aspect ratio."""
    }
]

def main():
    """Generate infographic prompts and save them."""
    output_dir = Path("assets/infographics")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    prompts_file = output_dir / "infographic_prompts.json"
    
    # Save prompts for reference
    with open(prompts_file, 'w', encoding='utf-8') as f:
        json.dump(INFOGRAPHICS, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Saved {len(INFOGRAPHICS)} infographic prompts to {prompts_file}")
    print("\nTo generate images, use these prompts with:")
    print("  - Gemini Image Generation API")
    print("  - DALL-E 3")
    print("  - Midjourney")
    print("  - Or any AI image generator")
    
    # Print prompts for easy copy
    print("\n" + "="*60)
    for info in INFOGRAPHICS:
        print(f"\n📊 {info['title']} ({info['id']})")
        print("-" * 40)
        print(info['prompt'][:200] + "...")

if __name__ == "__main__":
    main()

