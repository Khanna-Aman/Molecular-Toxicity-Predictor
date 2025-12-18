#!/usr/bin/env python3
"""
Process Tox21 dataset: standardize SMILES, remove invalid entries, save cleaned data.
"""

import sys
from pathlib import Path
import pandas as pd
from collections import Counter
from tqdm import tqdm

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.data.preprocessing import standardize_smiles

# Paths
DATA_RAW = PROJECT_ROOT / "data" / "raw"
DATA_PROCESSED = PROJECT_ROOT / "data" / "processed"
DATA_PROCESSED.mkdir(parents=True, exist_ok=True)

print("=" * 70)
print("Processing Tox21 Dataset")
print("=" * 70)

# Load raw data
print("\n[1] Loading raw dataset...")
df = pd.read_csv(DATA_RAW / "tox21_raw.csv")
print(f"[OK] Loaded {len(df)} compounds")

# Get task columns
task_cols = [col for col in df.columns if col not in ['smiles', 'split']]

# Process SMILES
print(f"\n[2] Standardizing SMILES strings...")
processed_smiles = []
statuses = []

for smiles in tqdm(df['smiles'], desc="Processing"):
    std_smiles, status = standardize_smiles(smiles)
    processed_smiles.append(std_smiles)
    statuses.append(status)

df['smiles_original'] = df['smiles']
df['smiles'] = processed_smiles
df['preprocess_status'] = statuses

# Statistics
status_counts = Counter(statuses)
print(f"\n[3] Preprocessing Statistics:")
for status, count in sorted(status_counts.items(), key=lambda x: -x[1]):
    pct = 100 * count / len(df)
    print(f"     {status}: {count} ({pct:.1f}%)")

# Filter valid entries
print(f"\n[4] Filtering dataset...")
df_valid = df[df['smiles'].notna()].copy()
df_invalid = df[df['smiles'].isna()].copy()

print(f"[OK] Valid compounds: {len(df_valid)}")
print(f"[OK] Invalid/removed: {len(df_invalid)}")

# Check for duplicates after standardization
print(f"\n[5] Checking for duplicates...")
duplicates = df_valid['smiles'].duplicated().sum()
print(f"[OK] Duplicate SMILES after standardization: {duplicates}")

if duplicates > 0:
    # Keep first occurrence, aggregate labels if needed
    print(f"     Removing duplicates (keeping first)...")
    df_valid = df_valid.drop_duplicates(subset='smiles', keep='first')
    print(f"[OK] After dedup: {len(df_valid)} compounds")

# Final dataset
print(f"\n[6] Final Dataset Summary:")
print(f"     Original: {len(df)}")
print(f"     Processed: {len(df_valid)}")
print(f"     Removed: {len(df) - len(df_valid)}")

# Split statistics
print(f"\n[7] Split Distribution:")
print(df_valid['split'].value_counts().to_string())

# Save processed data
print(f"\n[8] Saving processed data...")

# Main processed file (without original smiles column for cleanliness)
output_cols = ['smiles', 'split'] + task_cols
df_output = df_valid[output_cols]
output_path = DATA_PROCESSED / "tox21_processed.csv"
df_output.to_csv(output_path, index=False)
print(f"[OK] Saved: {output_path}")

# Save by splits
for split_name in ['train', 'valid', 'test']:
    df_split = df_output[df_output['split'] == split_name]
    split_path = DATA_PROCESSED / f"tox21_{split_name}.csv"
    df_split.to_csv(split_path, index=False)
    print(f"[OK] Saved: {split_path} ({len(df_split)} samples)")

# Save invalid entries for analysis
if len(df_invalid) > 0:
    invalid_path = DATA_PROCESSED / "tox21_invalid.csv"
    df_invalid.to_csv(invalid_path, index=False)
    print(f"[OK] Saved invalid: {invalid_path}")

# Save preprocessing report
report_path = DATA_PROCESSED / "preprocessing_report.txt"
with open(report_path, 'w') as f:
    f.write("Tox21 Preprocessing Report\n")
    f.write("=" * 50 + "\n\n")
    f.write(f"Original compounds: {len(df)}\n")
    f.write(f"Valid after processing: {len(df_valid)}\n")
    f.write(f"Invalid/removed: {len(df_invalid)}\n")
    f.write(f"Duplicates removed: {duplicates}\n\n")
    f.write("Status breakdown:\n")
    for status, count in sorted(status_counts.items(), key=lambda x: -x[1]):
        f.write(f"  {status}: {count}\n")
print(f"[OK] Saved report: {report_path}")

print("\n" + "=" * 70)
print("Processing Complete!")
print("=" * 70)

