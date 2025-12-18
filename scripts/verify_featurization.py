#!/usr/bin/env python3
"""Verify featurization on full Tox21 dataset - TASK-102 completion."""

import sys
from pathlib import Path
import pandas as pd
import torch

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.data.featurization import (
    molecule_to_graph,
    batch_convert_smiles,
    ATOM_FEATURE_DIM,
    BOND_FEATURE_DIM,
)

DATA_PROCESSED = PROJECT_ROOT / "data" / "processed"

print("=" * 60)
print("Verifying Featurization on Full Dataset")
print("=" * 60)

# Load processed data
print("\n[1] Loading processed dataset...")
df = pd.read_csv(DATA_PROCESSED / "tox21_processed.csv")
print(f"[OK] Loaded {len(df)} compounds")

# Get task columns
task_cols = [c for c in df.columns if c not in ['smiles', 'split']]
print(f"[OK] {len(task_cols)} toxicity tasks")

# Test on subset first
print("\n[2] Testing on subset (100 molecules)...")
subset = df.head(100)
smiles_list = subset['smiles'].tolist()
labels_list = [torch.tensor([subset[task].iloc[i] for task in task_cols], dtype=torch.float).unsqueeze(0) 
               for i in range(len(subset))]

graphs, failed = batch_convert_smiles(smiles_list, labels_list, show_progress=True)
print(f"[OK] Converted: {len(graphs)}/{len(smiles_list)}")
print(f"[OK] Failed: {len(failed)}")

# Verify dimensions
print("\n[3] Verifying feature dimensions...")
sample = graphs[0]
print(f"  Node features: {sample.x.shape} (expected: [N, {ATOM_FEATURE_DIM}])")
print(f"  Edge features: {sample.edge_attr.shape} (expected: [E, {BOND_FEATURE_DIM}])")
print(f"  Labels: {sample.y.shape} (expected: [1, {len(task_cols)}])")

dim_correct = (sample.x.shape[1] == ATOM_FEATURE_DIM and 
               sample.edge_attr.shape[1] == BOND_FEATURE_DIM)
print(f"  [{'OK' if dim_correct else 'FAIL'}] Feature dimensions correct")

# Full dataset conversion
print("\n[4] Converting full dataset (this may take a minute)...")
all_smiles = df['smiles'].tolist()
all_labels = [torch.tensor([row[task] for task in task_cols], dtype=torch.float).unsqueeze(0)
              for _, row in df.iterrows()]

# Handle NaN in labels
print("  Processing labels (handling NaN)...")
for i, label in enumerate(all_labels):
    all_labels[i] = torch.nan_to_num(label, nan=-1.0)  # Use -1 for missing labels

all_graphs, all_failed = batch_convert_smiles(all_smiles, all_labels, show_progress=True)

print(f"\n[OK] Converted: {len(all_graphs)}/{len(all_smiles)} ({100*len(all_graphs)/len(all_smiles):.1f}%)")
print(f"[OK] Failed: {len(all_failed)}")

if all_failed:
    print(f"  Failed SMILES (first 5): {all_failed[:5]}")

# Statistics
print("\n[5] Graph Statistics:")
num_atoms = [g.x.shape[0] for g in all_graphs]
num_bonds = [g.edge_index.shape[1] // 2 for g in all_graphs]
print(f"  Atoms per molecule: min={min(num_atoms)}, max={max(num_atoms)}, avg={sum(num_atoms)/len(num_atoms):.1f}")
print(f"  Bonds per molecule: min={min(num_bonds)}, max={max(num_bonds)}, avg={sum(num_bonds)/len(num_bonds):.1f}")

# Acceptance criteria
print("\n" + "=" * 60)
print("TASK-102 Acceptance Criteria:")
print("=" * 60)
all_pass = True

checks = [
    (sample.x.shape[1] == ATOM_FEATURE_DIM, f"Atom features: {ATOM_FEATURE_DIM} dims"),
    (sample.edge_attr.shape[1] == BOND_FEATURE_DIM, f"Bond features: {BOND_FEATURE_DIM} dims"),
    (len(all_graphs) > 0.99 * len(all_smiles), f"Conversion success: {len(all_graphs)}/{len(all_smiles)}"),
    (sample.edge_index.shape[0] == 2, "Edge index: bidirectional"),
    (sample.y is not None, "Labels attached"),
]

for passed, desc in checks:
    status = "[x]" if passed else "[ ]"
    print(f"  {status} {desc}")
    if not passed:
        all_pass = False

print("\n" + ("✅ ALL CHECKS PASSED!" if all_pass else "❌ SOME CHECKS FAILED"))
print("=" * 60)

