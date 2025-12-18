#!/usr/bin/env python3
"""Explore Tox21 dataset structure and create summary report."""

import pandas as pd
import numpy as np
from pathlib import Path
from rdkit import Chem
from rdkit.Chem import Descriptors

# Paths
DATA_RAW = Path(__file__).parent.parent / "data" / "raw"
OUTPUT_DIR = Path(__file__).parent.parent / "data"

print("=" * 70)
print("Tox21 Dataset Exploration")
print("=" * 70)

# Load data
print("\n[1] Loading dataset...")
df = pd.read_csv(DATA_RAW / "tox21_raw.csv")
tasks = [col for col in df.columns if col not in ['smiles', 'split']]

print(f"[OK] Loaded {len(df)} compounds")
print(f"[OK] Columns: {list(df.columns)}")

# Basic stats
print(f"\n[2] Dataset Overview:")
print(f"     Total compounds: {len(df)}")
print(f"     Unique SMILES: {df['smiles'].nunique()}")
print(f"     Number of tasks: {len(tasks)}")

# Split distribution
print(f"\n[3] Split Distribution:")
print(df['split'].value_counts().to_string())

# Task statistics
print(f"\n[4] Task Statistics:")
print("-" * 70)
print(f"{'Task':<20} {'Total':<8} {'Pos':<8} {'Neg':<8} {'Miss':<8} {'Pos%':<8} {'Imbalance':<10}")
print("-" * 70)

task_stats = []
for task in tasks:
    total = df[task].notna().sum()
    positive = (df[task] == 1).sum()
    negative = (df[task] == 0).sum()
    missing = df[task].isna().sum()
    pos_pct = 100 * positive / total if total > 0 else 0
    imbalance = negative / positive if positive > 0 else float('inf')
    
    task_stats.append({
        'task': task,
        'total': total,
        'positive': positive,
        'negative': negative,
        'missing': missing,
        'pos_pct': pos_pct,
        'imbalance_ratio': imbalance
    })
    print(f"{task:<20} {total:<8} {positive:<8} {negative:<8} {missing:<8} {pos_pct:>5.1f}%   {imbalance:.1f}:1")

print("-" * 70)

# SMILES validation
print(f"\n[5] SMILES Validation:")
valid_count = 0
invalid_smiles = []
mol_weights = []

for idx, smiles in enumerate(df['smiles']):
    mol = Chem.MolFromSmiles(smiles)
    if mol is not None:
        valid_count += 1
        mol_weights.append(Descriptors.MolWt(mol))
    else:
        invalid_smiles.append((idx, smiles))

print(f"[OK] Valid SMILES: {valid_count}/{len(df)} ({100*valid_count/len(df):.1f}%)")
print(f"[WARNING] Invalid SMILES: {len(invalid_smiles)}")
if invalid_smiles[:5]:
    print(f"     Examples: {invalid_smiles[:5]}")

# Molecular weight distribution
if mol_weights:
    print(f"\n[6] Molecular Weight Statistics:")
    print(f"     Min: {min(mol_weights):.1f}")
    print(f"     Max: {max(mol_weights):.1f}")
    print(f"     Mean: {np.mean(mol_weights):.1f}")
    print(f"     Median: {np.median(mol_weights):.1f}")

# Multi-label statistics
print(f"\n[7] Multi-label Statistics:")
label_cols = [col for col in df.columns if col not in ['smiles', 'split']]
label_sums = df[label_cols].sum(axis=1)
print(f"     Compounds with 0 positive labels: {(label_sums == 0).sum()}")
print(f"     Compounds with 1+ positive labels: {(label_sums >= 1).sum()}")
print(f"     Compounds with 2+ positive labels: {(label_sums >= 2).sum()}")
print(f"     Compounds with 5+ positive labels: {(label_sums >= 5).sum()}")
print(f"     Max positive labels per compound: {label_sums.max()}")

# Save exploration summary
summary_path = OUTPUT_DIR / "tox21_summary.txt"
with open(summary_path, 'w') as f:
    f.write("Tox21 Dataset Summary\n")
    f.write("=" * 50 + "\n\n")
    f.write(f"Total compounds: {len(df)}\n")
    f.write(f"Valid SMILES: {valid_count}\n")
    f.write(f"Number of tasks: {len(tasks)}\n")
    f.write(f"Train/Valid/Test: {(df['split']=='train').sum()}/{(df['split']=='valid').sum()}/{(df['split']=='test').sum()}\n\n")
    f.write("Tasks:\n")
    for stat in task_stats:
        f.write(f"  {stat['task']}: {stat['positive']}/{stat['total']} pos ({stat['pos_pct']:.1f}%), imbalance {stat['imbalance_ratio']:.1f}:1\n")

print(f"\n[OK] Summary saved to: {summary_path}")
print("\n" + "=" * 70)
print("Exploration Complete!")
print("=" * 70)

