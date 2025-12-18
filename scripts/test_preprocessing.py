#!/usr/bin/env python3
"""Test SMILES preprocessing module."""

import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.data.preprocessing import (
    validate_smiles,
    canonicalize_smiles,
    remove_salts,
    neutralize_charges,
    standardize_smiles
)

print("=" * 60)
print("Testing SMILES Preprocessing Module")
print("=" * 60)

# Test cases
test_cases = [
    # (smiles, description)
    ("CCO", "Simple ethanol"),
    ("c1ccccc1", "Benzene (aromatic)"),
    ("CCO.[Na+]", "Ethanol with sodium salt"),
    ("CC(=O)O.[Na+]", "Acetic acid sodium salt"),
    ("[Na+].[Cl-]", "Sodium chloride (salt only)"),
    ("CC[N+](C)(C)C.[Cl-]", "Charged quaternary amine"),
    ("invalid_smiles", "Invalid SMILES"),
    ("", "Empty string"),
    ("CC.CCC.CCCC", "Multiple fragments"),
]

print("\n[1] Testing validate_smiles:")
for smiles, desc in test_cases:
    result = validate_smiles(smiles)
    status = "[OK]" if isinstance(result, bool) else "[FAIL]"
    print(f"  {status} {desc}: {smiles!r} -> {result}")

print("\n[2] Testing canonicalize_smiles:")
test_variants = [
    ("c1ccccc1", "C1=CC=CC=C1"),  # Different benzene representations
    ("OCC", "CCO"),  # Ethanol variants
]
for smi1, smi2 in test_variants:
    can1 = canonicalize_smiles(smi1)
    can2 = canonicalize_smiles(smi2)
    match = can1 == can2
    status = "[OK]" if match else "[FAIL]"
    print(f"  {status} {smi1!r} == {smi2!r}: {can1} == {can2}")

print("\n[3] Testing remove_salts:")
salt_tests = [
    ("CCO.[Na+]", "CCO"),
    ("CC(=O)O.[Na+]", None),  # Will become acetic acid
    ("CC.CCC.CCCC", "CCCC"),  # Keeps largest
]
for smiles, expected_start in salt_tests:
    result = remove_salts(smiles)
    print(f"  {smiles!r} -> {result}")

print("\n[4] Testing neutralize_charges:")
charge_tests = [
    ("CC[N+](C)(C)C", None),  # Quaternary amine
    ("CC(=O)[O-]", None),  # Carboxylate
]
for smiles, _ in charge_tests:
    result = neutralize_charges(smiles)
    print(f"  {smiles!r} -> {result}")

print("\n[5] Testing full standardize_smiles pipeline:")
for smiles, desc in test_cases:
    result, status = standardize_smiles(smiles)
    print(f"  {desc}: {smiles!r} -> {result} ({status})")

print("\n" + "=" * 60)
print("Preprocessing Module Test Complete!")
print("=" * 60)

