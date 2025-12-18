"""
Model definitions and training for molecular toxicity prediction.

This package contains:
- GCN model architecture (ToxGCN)
- Training pipeline (Trainer, MaskedBCELoss)
- Utilities (EarlyStopping, compute_class_weights, compute_metrics)
"""

from .gcn import ToxGCN
from .trainer import (
    Trainer,
    MaskedBCELoss,
    EarlyStopping,
    compute_class_weights,
    compute_metrics,
)

__all__ = [
    'ToxGCN',
    'Trainer',
    'MaskedBCELoss',
    'EarlyStopping',
    'compute_class_weights',
    'compute_metrics',
]
