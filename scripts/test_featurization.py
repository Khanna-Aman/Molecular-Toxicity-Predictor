#!/usr/bin/env python3
"""Test Graph Featurization Module - TASK-102"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.data.featurization import (
    get_atom_features,
    get_bond_features,
    molecule_to_graph,
    ATOM_TYPES,
    BOND_TYPES,
)
from rdkit import Chem
import torch

print("=" * 60)
print("Testing Graph Featurization Module")
print("=" * 60)

# Test molecules
test_molecules = [
    ("CCO", "Ethanol - simple aliphatic"),
    ("c1ccccc1", "Benzene - aromatic ring"),
    ("CC(=O)O", "Acetic acid - carbonyl"),
    ("C1CCCCC1", "Cyclohexane - ring"),
    ("CC(C)C", "Isobutane - branched"),
    ("C", "Methane - single atom"),
    ("C#N", "Hydrogen cyanide - triple bond"),
]

print("\n[1] Testing atom features:")
mol = Chem.MolFromSmiles("CCO")
atom = mol.GetAtomWithIdx(0)  # Carbon
features = get_atom_features(atom)
print(f"  Carbon atom features: {len(features)} dimensions")
print(f"  Feature vector (first 20): {features[:20]}...")

# Feature dimension breakdown
atom_feat_dims = {
    "Atom type": 15,
    "Degree": 7,
    "Charge": 1,
    "Hybridization": 5,
    "Aromatic": 1,
    "Hydrogens": 5,
    "In ring": 1,
    "Chirality": 4,
}
expected_dim = sum(atom_feat_dims.values())
print(f"\n  Expected atom feature dim: {expected_dim}")
print(f"  Actual atom feature dim: {len(features)}")
print(f"  [{'OK' if len(features) == expected_dim else 'FAIL'}] Atom features dimension correct")

print("\n[2] Testing bond features:")
mol = Chem.MolFromSmiles("C=C")  # Ethene
bond = mol.GetBondWithIdx(0)
features = get_bond_features(bond)
print(f"  Double bond features: {len(features)} dimensions")
print(f"  Feature vector: {features}")

bond_feat_dims = {
    "Bond type": 4,
    "Conjugated": 1,
    "In ring": 1,
    "Stereo": 4,
}
expected_dim = sum(bond_feat_dims.values())
print(f"\n  Expected bond feature dim: {expected_dim}")
print(f"  Actual bond feature dim: {len(features)}")
print(f"  [{'OK' if len(features) == expected_dim else 'FAIL'}] Bond features dimension correct")

print("\n[3] Testing molecule_to_graph:")
for smiles, desc in test_molecules:
    data = molecule_to_graph(smiles)
    if data is not None:
        n_atoms = data.x.shape[0]
        n_bonds = data.edge_index.shape[1] // 2  # Each bond counted twice
        print(f"  [OK] {smiles:10} ({desc})")
        print(f"       Atoms: {n_atoms}, Bonds: {n_bonds}")
        print(f"       x: {data.x.shape}, edge_index: {data.edge_index.shape}, edge_attr: {data.edge_attr.shape}")
    else:
        print(f"  [FAIL] {smiles} - Failed to convert")

print("\n[4] Testing with labels:")
label = torch.tensor([[1, 0, 1]], dtype=torch.float)
data = molecule_to_graph("CCO", y=label)
print(f"  Labels attached: {data.y.shape}")
print(f"  [{'OK' if data.y is not None else 'FAIL'}] Labels correctly attached")

print("\n[5] Testing edge index correctness:")
# For CCO (ethanol): C-C-O, should have 2 bonds = 4 edges (bidirectional)
data = molecule_to_graph("CCO")
print(f"  CCO edge_index:\n  {data.edge_index}")
expected_edges = 4  # 2 bonds * 2 directions
actual_edges = data.edge_index.shape[1]
print(f"  Expected edges: {expected_edges}, Actual: {actual_edges}")
print(f"  [{'OK' if actual_edges == expected_edges else 'FAIL'}] Edge count correct")

print("\n[6] Verifying SMILES preserved:")
data = molecule_to_graph("c1ccccc1")
print(f"  SMILES stored: {data.smiles}")
print(f"  [{'OK' if data.smiles == 'c1ccccc1' else 'FAIL'}] SMILES preserved")

print("\n" + "=" * 60)
print("Featurization Module Test Complete!")
print("=" * 60)

