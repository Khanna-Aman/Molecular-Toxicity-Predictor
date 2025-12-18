#!/usr/bin/env python3
"""Verify WSL2 environment setup for The Pocket Toxicologist."""

import sys

print("=" * 60)
print("The Pocket Toxicologist - Environment Verification")
print("=" * 60)
print(f"\nPython: {sys.version}")

# Test PyTorch
try:
    import torch
    print(f"\n[OK] PyTorch: {torch.__version__}")
    print(f"[OK] CUDA available: {torch.cuda.is_available()}")
    if torch.cuda.is_available():
        print(f"[OK] CUDA version: {torch.version.cuda}")
        print(f"[OK] GPU: {torch.cuda.get_device_name(0)}")
        arch_list = torch.cuda.get_arch_list()
        print(f"[OK] Supported architectures: {', '.join(arch_list[-5:])}")
        if "sm_120" in arch_list:
            print("[OK] RTX 5090 (sm_120) is SUPPORTED!")
        else:
            print("[WARNING] sm_120 not in arch list - may have issues")
except Exception as e:
    print(f"[ERROR] PyTorch: {e}")

# Test PyTorch Geometric
try:
    import torch_geometric
    print(f"\n[OK] PyTorch Geometric: {torch_geometric.__version__}")
except Exception as e:
    print(f"\n[ERROR] PyTorch Geometric: {e}")

# Test RDKit
try:
    from rdkit import Chem
    mol = Chem.MolFromSmiles("CCO")
    print(f"[OK] RDKit: Ethanol has {mol.GetNumAtoms()} atoms")
except Exception as e:
    print(f"[ERROR] RDKit: {e}")

# Test FastAPI
try:
    import fastapi
    print(f"[OK] FastAPI: {fastapi.__version__}")
except Exception as e:
    print(f"[ERROR] FastAPI: {e}")

# Test basic tensor ops on GPU
try:
    if torch.cuda.is_available():
        x = torch.randn(100, 100).cuda()
        y = torch.matmul(x, x)
        print(f"\n[OK] GPU tensor operation successful!")
        print(f"[OK] Result shape: {y.shape}, device: {y.device}")
except Exception as e:
    print(f"\n[ERROR] GPU tensor operation: {e}")

print("\n" + "=" * 60)
print("Verification Complete!")
print("=" * 60)

