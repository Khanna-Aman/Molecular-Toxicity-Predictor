#!/usr/bin/env python3
"""Test Tox21 Dataset and DataLoader - TASK-103"""

import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

print("=" * 60)
print("Testing Tox21 Dataset and DataLoader")
print("=" * 60)

# Test 1: Create dataset
print("\n[1] Creating Tox21Dataset (train split)...")
start = time.time()

from src.data.dataset import Tox21Dataset, get_dataloaders

DATA_ROOT = PROJECT_ROOT / "data"

# First run will process, subsequent runs load from cache
train_dataset = Tox21Dataset(root=str(DATA_ROOT), split='train')
elapsed = time.time() - start
print(f"[OK] Train dataset created in {elapsed:.2f}s")
print(f"     Samples: {len(train_dataset)}")
print(f"     Node features: {train_dataset.num_node_features}")
print(f"     Edge features: {train_dataset.num_edge_features}")
print(f"     Tasks: {train_dataset.num_tasks}")

# Test 2: Access single sample
print("\n[2] Accessing single sample...")
sample = train_dataset[0]
print(f"  x (atoms): {sample.x.shape}")
print(f"  edge_index: {sample.edge_index.shape}")
print(f"  edge_attr: {sample.edge_attr.shape}")
print(f"  y (labels): {sample.y.shape}")
print(f"  SMILES: {sample.smiles}")
print(f"  Labels: {sample.y}")

# Test 3: Check label values are valid (0, 1, or -1 for missing)
print("\n[3] Checking label validity...")
valid_labels = True
label_values = set()
for i in range(min(100, len(train_dataset))):
    labels = train_dataset[i].y.flatten().tolist()
    label_values.update(labels)

valid_label_set = {0.0, 1.0, -1.0}
invalid = label_values - valid_label_set
print(f"  Label values found: {sorted(label_values)}")
print(f"  Invalid values: {invalid if invalid else 'None'}")
valid_labels = len(invalid) == 0
print(f"  [{'OK' if valid_labels else 'FAIL'}] All labels are valid (0, 1, or -1)")

# Test 4: Create all splits
print("\n[4] Creating all dataset splits...")
start = time.time()
val_dataset = Tox21Dataset(root=str(DATA_ROOT), split='valid')
test_dataset = Tox21Dataset(root=str(DATA_ROOT), split='test')
elapsed = time.time() - start
print(f"[OK] Created in {elapsed:.2f}s")
print(f"  Train: {len(train_dataset)} samples")
print(f"  Valid: {len(val_dataset)} samples")
print(f"  Test:  {len(test_dataset)} samples")
print(f"  Total: {len(train_dataset) + len(val_dataset) + len(test_dataset)}")

# Test 5: Test DataLoader
print("\n[5] Testing DataLoader with batching...")
from torch_geometric.loader import DataLoader

train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True)
batch = next(iter(train_loader))
print(f"  Batch type: {type(batch)}")
print(f"  Batch.x: {batch.x.shape}")
print(f"  Batch.edge_index: {batch.edge_index.shape}")
print(f"  Batch.y: {batch.y.shape}")
print(f"  Batch.batch: {batch.batch.shape} (maps nodes to graphs)")
print(f"  Unique graphs in batch: {batch.batch.max().item() + 1}")

# Test 6: Test get_dataloaders utility
print("\n[6] Testing get_dataloaders utility...")
train_loader, val_loader, test_loader = get_dataloaders(str(DATA_ROOT), batch_size=64)
print(f"  Train batches: {len(train_loader)}")
print(f"  Valid batches: {len(val_loader)}")
print(f"  Test batches: {len(test_loader)}")

# Test 7: Load time from cache
print("\n[7] Testing cache load time...")
start = time.time()
cached_dataset = Tox21Dataset(root=str(DATA_ROOT), split='train')
elapsed = time.time() - start
print(f"  [OK] Cached load time: {elapsed:.2f}s (target: < 5s)")
load_fast = elapsed < 5.0

# Summary
print("\n" + "=" * 60)
print("TASK-103 Acceptance Criteria:")
print("=" * 60)

checks = [
    (len(train_dataset) > 0, f"Dataset loads: {len(train_dataset)} samples"),
    (sample.x.shape[1] == 39, f"Node features: {sample.x.shape[1]} dims"),
    (sample.y.shape[1] == 12, f"Labels: {sample.y.shape[1]} tasks"),
    (valid_labels, "Label values are valid (0, 1, or -1)"),
    (batch.batch.max().item() + 1 == 32, f"Batching works: {batch.batch.max().item() + 1} graphs/batch"),
    (load_fast, f"Cache load time: {elapsed:.2f}s"),
]

all_pass = True
for passed, desc in checks:
    status = "[x]" if passed else "[ ]"
    print(f"  {status} {desc}")
    if not passed:
        all_pass = False

print("\n" + ("✅ ALL CHECKS PASSED!" if all_pass else "❌ SOME CHECKS FAILED"))
print("=" * 60)

