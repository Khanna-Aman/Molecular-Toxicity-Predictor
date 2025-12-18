#!/usr/bin/env python3
import pandas as pd
df = pd.read_csv("data/raw/tox21_raw.csv")
cols = [c for c in df.columns if c not in ["smiles", "split"]]
print("Missing per task (raw):")
for c in cols:
    print(f"  {c}: {df[c].isna().sum()}")
print(f"\nTotal missing: {df[cols].isna().sum().sum()}")

