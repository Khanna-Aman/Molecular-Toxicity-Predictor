#!/usr/bin/env python3
"""Download Tox21 dataset using DeepChem and save to data/raw/."""

import os
import pandas as pd
import numpy as np
from pathlib import Path

# Get project root
PROJECT_ROOT = Path(__file__).parent.parent
DATA_RAW = PROJECT_ROOT / "data" / "raw"
DATA_RAW.mkdir(parents=True, exist_ok=True)

print("=" * 60)
print("Downloading Tox21 Dataset")
print("=" * 60)

# Import and load using DeepChem
print("\n[1] Loading Tox21 via DeepChem...")
from deepchem.molnet import load_tox21

tasks, datasets, transformers = load_tox21(featurizer='Raw', splitter='scaffold')

train_dataset, valid_dataset, test_dataset = datasets

print(f"\n[OK] Dataset loaded successfully!")
print(f"     Tasks: {len(tasks)}")
print(f"     Train samples: {len(train_dataset)}")
print(f"     Valid samples: {len(valid_dataset)}")
print(f"     Test samples: {len(test_dataset)}")

# Print task names
print(f"\n[2] Toxicity Tasks ({len(tasks)}):")
for i, task in enumerate(tasks, 1):
    print(f"     {i:2d}. {task}")

# Convert to DataFrames for easier handling
def dataset_to_df(dataset, split_name):
    """Convert DeepChem dataset to pandas DataFrame."""
    df = pd.DataFrame({
        'smiles': dataset.ids,
        'split': split_name
    })
    # Add task labels
    for i, task in enumerate(tasks):
        df[task] = dataset.y[:, i]
    return df

print(f"\n[3] Converting to DataFrames...")
df_train = dataset_to_df(train_dataset, 'train')
df_valid = dataset_to_df(valid_dataset, 'valid')
df_test = dataset_to_df(test_dataset, 'test')

# Combine all splits
df_all = pd.concat([df_train, df_valid, df_test], ignore_index=True)

print(f"[OK] Combined DataFrame: {len(df_all)} total samples")

# Save raw data
print(f"\n[4] Saving raw data to {DATA_RAW}...")

# Save combined CSV
csv_path = DATA_RAW / "tox21_raw.csv"
df_all.to_csv(csv_path, index=False)
print(f"[OK] Saved: {csv_path}")

# Save individual splits
for split_name, df_split in [('train', df_train), ('valid', df_valid), ('test', df_test)]:
    split_path = DATA_RAW / f"tox21_{split_name}.csv"
    df_split.to_csv(split_path, index=False)
    print(f"[OK] Saved: {split_path}")

# Save task list
tasks_path = DATA_RAW / "tox21_tasks.txt"
with open(tasks_path, 'w') as f:
    for task in tasks:
        f.write(f"{task}\n")
print(f"[OK] Saved: {tasks_path}")

# Print summary statistics
print(f"\n[5] Dataset Summary:")
print(f"     Total compounds: {len(df_all)}")
print(f"     Unique SMILES: {df_all['smiles'].nunique()}")
print(f"     Train/Valid/Test: {len(df_train)}/{len(df_valid)}/{len(df_test)}")

# Class distribution
print(f"\n[6] Class Distribution (positive/total, % positive):")
for task in tasks:
    total = df_all[task].notna().sum()
    positive = (df_all[task] == 1).sum()
    pct = 100 * positive / total if total > 0 else 0
    print(f"     {task}: {positive}/{total} ({pct:.1f}%)")

# Missing values
print(f"\n[7] Missing Values per Task:")
for task in tasks:
    missing = df_all[task].isna().sum()
    pct = 100 * missing / len(df_all)
    print(f"     {task}: {missing} ({pct:.1f}%)")

print("\n" + "=" * 60)
print("Download Complete!")
print("=" * 60)

