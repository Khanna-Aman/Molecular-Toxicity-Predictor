#!/usr/bin/env python3
"""Check missing labels in processed data."""

import pandas as pd
from pathlib import Path

DATA_RAW = Path(__file__).parent.parent / "data" / "raw"
DATA_PROC = Path(__file__).parent.parent / "data" / "processed"

print("RAW DATA:")
df = pd.read_csv(DATA_RAW / "tox21_train.csv")
task_cols = [c for c in df.columns if c not in ["smiles", "split"]]
print(f"  Total samples: {len(df)}")
print(f"  Total missing cells: {df[task_cols].isna().sum().sum()}")

print("\nPROCESSED DATA:")
df2 = pd.read_csv(DATA_PROC / "tox21_train.csv")
task_cols2 = [c for c in df2.columns if c not in ["smiles", "split"]]
print(f"  Total samples: {len(df2)}")
print(f"  Total missing cells: {df2[task_cols2].isna().sum().sum()}")

# Sample of first row to see actual values
print("\nSample raw labels (first 3 rows, first 3 tasks):")
print(df[task_cols[:3]].head(3))

