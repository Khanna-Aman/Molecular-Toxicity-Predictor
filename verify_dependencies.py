#!/usr/bin/env python3
"""
Verify all core dependencies are installed and working.
"""
import sys

print("=" * 60)
print("Core Dependencies Verification")
print("=" * 60)

errors = []
success = []

# Test PyTorch Geometric
try:
    import torch_geometric
    from torch_geometric.data import Data
    success.append(f"✅ PyTorch Geometric: {torch_geometric.__version__}")
except Exception as e:
    errors.append(f"❌ PyTorch Geometric: {e}")

# Test RDKit
try:
    from rdkit import Chem
    mol = Chem.MolFromSmiles("CCO")
    if mol is not None:
        success.append("✅ RDKit: Working (created molecule from SMILES)")
    else:
        errors.append("❌ RDKit: Failed to create molecule")
except Exception as e:
    errors.append(f"❌ RDKit: {e}")

# Test FastAPI
try:
    import fastapi
    success.append(f"✅ FastAPI: {fastapi.__version__}")
except Exception as e:
    errors.append(f"❌ FastAPI: {e}")

# Test Uvicorn
try:
    import uvicorn
    success.append(f"✅ Uvicorn: {uvicorn.__version__}")
except Exception as e:
    errors.append(f"❌ Uvicorn: {e}")

# Test Pandas
try:
    import pandas as pd
    success.append(f"✅ Pandas: {pd.__version__}")
except Exception as e:
    errors.append(f"❌ Pandas: {e}")

# Test NumPy
try:
    import numpy as np
    success.append(f"✅ NumPy: {np.__version__}")
except Exception as e:
    errors.append(f"❌ NumPy: {e}")

# Test Scikit-learn
try:
    import sklearn
    success.append(f"✅ Scikit-learn: {sklearn.__version__}")
except Exception as e:
    errors.append(f"❌ Scikit-learn: {e}")

# Test DeepChem
try:
    import deepchem
    success.append(f"✅ DeepChem: {deepchem.__version__}")
except Exception as e:
    errors.append(f"❌ DeepChem: {e}")

# Test Matplotlib
try:
    import matplotlib
    success.append(f"✅ Matplotlib: {matplotlib.__version__}")
except Exception as e:
    errors.append(f"❌ Matplotlib: {e}")

# Test Seaborn
try:
    import seaborn
    success.append(f"✅ Seaborn: {seaborn.__version__}")
except Exception as e:
    errors.append(f"❌ Seaborn: {e}")

# Test Pydantic
try:
    import pydantic
    success.append(f"✅ Pydantic: {pydantic.__version__}")
except Exception as e:
    errors.append(f"❌ Pydantic: {e}")

print("\n" + "\n".join(success))

if errors:
    print("\n" + "=" * 60)
    print("Errors:")
    print("=" * 60)
    print("\n".join(errors))
    sys.exit(1)
else:
    print("\n" + "=" * 60)
    print("🎉 All dependencies verified successfully!")
    print("=" * 60)
    sys.exit(0)


