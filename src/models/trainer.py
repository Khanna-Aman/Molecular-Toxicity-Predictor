"""
Training Pipeline for The Pocket Toxicologist.

Features:
- Masked BCE loss for multi-label classification with missing values
- AdamW optimizer with OneCycleLR scheduler
- Early stopping with model checkpointing
- Mixed precision training (FP16)
- Per-task metrics: ROC-AUC, MCC (Matthews Correlation Coefficient)
"""

import os
import json
import time
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from datetime import datetime

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.cuda.amp import GradScaler, autocast
from torch_geometric.loader import DataLoader
from sklearn.metrics import roc_auc_score, matthews_corrcoef
import numpy as np
from tqdm import tqdm


class MaskedBCELoss(nn.Module):
    """
    Binary Cross-Entropy Loss with masking for missing labels.
    
    In Tox21, missing labels are marked as -1. This loss function
    masks them out during computation.
    """
    
    def __init__(self, pos_weight: Optional[torch.Tensor] = None):
        """
        Args:
            pos_weight: Optional weight tensor for positive samples (shape: [num_tasks])
        """
        super().__init__()
        self.pos_weight = pos_weight
    
    def forward(self, logits: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
        """
        Compute masked BCE loss.
        
        Args:
            logits: Model predictions [batch_size, num_tasks]
            targets: Ground truth labels [batch_size, num_tasks]
                     -1 indicates missing label
        
        Returns:
            Masked BCE loss (scalar)
        """
        # Create mask: 1 for valid labels, 0 for missing (-1)
        mask = (targets != -1).float()
        
        # Replace -1 with 0 for loss computation (won't affect result due to mask)
        targets_clean = targets.clone()
        targets_clean[targets == -1] = 0
        
        # Compute BCE loss per element
        if self.pos_weight is not None:
            pos_weight = self.pos_weight.to(logits.device)
            loss = F.binary_cross_entropy_with_logits(
                logits, targets_clean, reduction='none', pos_weight=pos_weight
            )
        else:
            loss = F.binary_cross_entropy_with_logits(
                logits, targets_clean, reduction='none'
            )
        
        # Apply mask and compute mean over valid entries
        masked_loss = loss * mask
        
        # Avoid division by zero
        num_valid = mask.sum()
        if num_valid > 0:
            return masked_loss.sum() / num_valid
        else:
            return torch.tensor(0.0, device=logits.device)


class EarlyStopping:
    """Early stopping handler with model checkpointing."""
    
    def __init__(
        self,
        patience: int = 15,
        min_delta: float = 1e-4,
        mode: str = 'max',
        checkpoint_path: Optional[str] = None,
    ):
        """
        Args:
            patience: Number of epochs to wait after last improvement
            min_delta: Minimum change to qualify as improvement
            mode: 'min' for loss, 'max' for metrics like AUC
            checkpoint_path: Path to save best model
        """
        self.patience = patience
        self.min_delta = min_delta
        self.mode = mode
        self.checkpoint_path = checkpoint_path
        
        self.best_score = None
        self.counter = 0
        self.should_stop = False
        self.best_epoch = 0
    
    def __call__(self, score: float, epoch: int, model: nn.Module) -> bool:
        """
        Check if training should stop.
        
        Args:
            score: Current validation metric
            epoch: Current epoch number
            model: Model to potentially checkpoint
            
        Returns:
            True if should stop training
        """
        if self.best_score is None:
            self.best_score = score
            self._save_checkpoint(model, epoch)
            return False
        
        improved = False
        if self.mode == 'max':
            improved = score > self.best_score + self.min_delta
        else:
            improved = score < self.best_score - self.min_delta
        
        if improved:
            self.best_score = score
            self.counter = 0
            self.best_epoch = epoch
            self._save_checkpoint(model, epoch)
        else:
            self.counter += 1
            if self.counter >= self.patience:
                self.should_stop = True
        
        return self.should_stop
    
    def _save_checkpoint(self, model: nn.Module, epoch: int):
        """Save model checkpoint."""
        if self.checkpoint_path:
            torch.save({
                'epoch': epoch,
                'model_state_dict': model.state_dict(),
                'best_score': self.best_score,
            }, self.checkpoint_path)


def compute_class_weights(train_loader: DataLoader, num_tasks: int = 12) -> torch.Tensor:
    """
    Compute positive class weights for imbalanced data.

    Weight = num_negatives / num_positives for each task.

    Args:
        train_loader: Training DataLoader
        num_tasks: Number of classification tasks

    Returns:
        Tensor of shape [num_tasks] with positive class weights
    """
    pos_counts = torch.zeros(num_tasks)
    neg_counts = torch.zeros(num_tasks)

    for batch in train_loader:
        labels = batch.y.squeeze()  # [batch_size, num_tasks]
        if labels.dim() == 1:
            labels = labels.unsqueeze(0)

        for task_idx in range(num_tasks):
            task_labels = labels[:, task_idx]
            mask = task_labels != -1
            valid_labels = task_labels[mask]
            pos_counts[task_idx] += (valid_labels == 1).sum().item()
            neg_counts[task_idx] += (valid_labels == 0).sum().item()

    # Avoid division by zero
    pos_counts = torch.clamp(pos_counts, min=1)
    weights = neg_counts / pos_counts

    # Cap extreme weights
    weights = torch.clamp(weights, min=1.0, max=50.0)

    return weights


def compute_metrics(
    preds: np.ndarray,
    targets: np.ndarray,
    threshold: float = 0.5
) -> Dict[str, float]:
    """
    Compute per-task metrics: ROC-AUC and MCC.

    Args:
        preds: Predicted probabilities [N, num_tasks]
        targets: Ground truth labels [N, num_tasks]
        threshold: Decision threshold for MCC

    Returns:
        Dictionary with mean_auc, mean_mcc, and per-task metrics
    """
    num_tasks = preds.shape[1]
    aucs = []
    mccs = []
    per_task = {}

    task_names = [
        'NR-AR', 'NR-AR-LBD', 'NR-AhR', 'NR-Aromatase', 'NR-ER', 'NR-ER-LBD',
        'NR-PPAR-gamma', 'SR-ARE', 'SR-ATAD5', 'SR-HSE', 'SR-MMP', 'SR-p53'
    ]

    for i in range(num_tasks):
        mask = targets[:, i] != -1
        if mask.sum() < 10:  # Skip if too few samples
            continue

        y_true = targets[mask, i]
        y_pred = preds[mask, i]

        # Skip if only one class present
        if len(np.unique(y_true)) < 2:
            continue

        # ROC-AUC
        try:
            auc = roc_auc_score(y_true, y_pred)
            aucs.append(auc)
            per_task[f'{task_names[i]}_auc'] = auc
        except ValueError:
            pass

        # MCC (Matthews Correlation Coefficient)
        y_pred_binary = (y_pred >= threshold).astype(int)
        try:
            mcc = matthews_corrcoef(y_true, y_pred_binary)
            mccs.append(mcc)
            per_task[f'{task_names[i]}_mcc'] = mcc
        except ValueError:
            pass

    return {
        'mean_auc': np.mean(aucs) if aucs else 0.0,
        'mean_mcc': np.mean(mccs) if mccs else 0.0,
        'num_valid_tasks': len(aucs),
        **per_task
    }


class Trainer:
    """
    Main training class for ToxGCN model.

    Features:
        - Mixed precision training (FP16)
        - Gradient clipping
        - Learning rate scheduling
        - Early stopping with checkpointing
        - Training history logging
    """

    def __init__(
        self,
        model: nn.Module,
        train_loader: DataLoader,
        val_loader: DataLoader,
        device: torch.device,
        output_dir: str = 'data/models',
        learning_rate: float = 1e-3,
        weight_decay: float = 1e-4,
        num_epochs: int = 100,
        patience: int = 15,
        use_class_weights: bool = True,
        use_amp: bool = True,
        gradient_clip: float = 1.0,
    ):
        self.model = model.to(device)
        self.train_loader = train_loader
        self.val_loader = val_loader
        self.device = device
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.num_epochs = num_epochs
        self.use_amp = use_amp and device.type == 'cuda'
        self.gradient_clip = gradient_clip

        # Compute class weights for imbalanced data
        if use_class_weights:
            print("Computing class weights...")
            pos_weight = compute_class_weights(train_loader, model.num_tasks)
            print(f"Class weights range: [{pos_weight.min():.2f}, {pos_weight.max():.2f}]")
        else:
            pos_weight = None

        self.criterion = MaskedBCELoss(pos_weight=pos_weight)

        # Optimizer
        self.optimizer = torch.optim.AdamW(
            model.parameters(),
            lr=learning_rate,
            weight_decay=weight_decay,
        )

        # Learning rate scheduler
        self.scheduler = torch.optim.lr_scheduler.OneCycleLR(
            self.optimizer,
            max_lr=learning_rate,
            epochs=num_epochs,
            steps_per_epoch=len(train_loader),
            pct_start=0.1,
            anneal_strategy='cos',
        )

        # Early stopping
        checkpoint_path = str(self.output_dir / 'best_model.pt')
        self.early_stopping = EarlyStopping(
            patience=patience,
            mode='max',  # Maximize AUC
            checkpoint_path=checkpoint_path,
        )

        # Mixed precision scaler
        self.scaler = GradScaler() if self.use_amp else None

        # Training history
        self.history = {
            'train_loss': [],
            'val_loss': [],
            'val_auc': [],
            'val_mcc': [],
            'lr': [],
            'epoch_times': [],
        }

    def train_epoch(self) -> float:
        """Run one training epoch."""
        self.model.train()
        total_loss = 0.0
        num_batches = 0

        pbar = tqdm(self.train_loader, desc='Training', leave=False)
        for batch in pbar:
            batch = batch.to(self.device)

            self.optimizer.zero_grad()

            if self.use_amp:
                with autocast():
                    logits = self.model.forward_batch(batch)
                    loss = self.criterion(logits, batch.y.squeeze())

                self.scaler.scale(loss).backward()
                self.scaler.unscale_(self.optimizer)
                torch.nn.utils.clip_grad_norm_(
                    self.model.parameters(), self.gradient_clip
                )
                self.scaler.step(self.optimizer)
                self.scaler.update()
            else:
                logits = self.model.forward_batch(batch)
                loss = self.criterion(logits, batch.y.squeeze())
                loss.backward()
                torch.nn.utils.clip_grad_norm_(
                    self.model.parameters(), self.gradient_clip
                )
                self.optimizer.step()

            self.scheduler.step()

            total_loss += loss.item()
            num_batches += 1
            pbar.set_postfix({'loss': f'{loss.item():.4f}'})

        return total_loss / num_batches

    @torch.no_grad()
    def evaluate(self, loader: DataLoader) -> Tuple[float, Dict[str, float]]:
        """Evaluate model on a DataLoader."""
        self.model.eval()

        all_preds = []
        all_targets = []
        total_loss = 0.0
        num_batches = 0

        for batch in loader:
            batch = batch.to(self.device)

            logits = self.model.forward_batch(batch)
            loss = self.criterion(logits, batch.y.squeeze())

            probs = torch.sigmoid(logits)
            all_preds.append(probs.cpu().numpy())
            all_targets.append(batch.y.squeeze().cpu().numpy())

            total_loss += loss.item()
            num_batches += 1

        avg_loss = total_loss / num_batches

        # Concatenate all predictions
        preds = np.concatenate(all_preds, axis=0)
        targets = np.concatenate(all_targets, axis=0)

        # Compute metrics
        metrics = compute_metrics(preds, targets)

        return avg_loss, metrics

    def train(self) -> Dict:
        """
        Run full training loop.

        Returns:
            Training history dictionary
        """
        print(f"\n{'='*60}")
        print(f"Training ToxGCN Model")
        print(f"{'='*60}")
        print(f"Device: {self.device}")
        print(f"Epochs: {self.num_epochs}")
        print(f"Mixed Precision: {self.use_amp}")
        print(f"Train batches: {len(self.train_loader)}")
        print(f"Val batches: {len(self.val_loader)}")
        print(f"{'='*60}\n")

        start_time = time.time()

        for epoch in range(1, self.num_epochs + 1):
            epoch_start = time.time()

            # Training
            train_loss = self.train_epoch()

            # Validation
            val_loss, metrics = self.evaluate(self.val_loader)

            epoch_time = time.time() - epoch_start
            current_lr = self.scheduler.get_last_lr()[0]

            # Update history
            self.history['train_loss'].append(train_loss)
            self.history['val_loss'].append(val_loss)
            self.history['val_auc'].append(metrics['mean_auc'])
            self.history['val_mcc'].append(metrics['mean_mcc'])
            self.history['lr'].append(current_lr)
            self.history['epoch_times'].append(epoch_time)

            # Print progress
            print(f"Epoch {epoch:3d}/{self.num_epochs} | "
                  f"Train Loss: {train_loss:.4f} | "
                  f"Val Loss: {val_loss:.4f} | "
                  f"Val AUC: {metrics['mean_auc']:.4f} | "
                  f"Val MCC: {metrics['mean_mcc']:.4f} | "
                  f"LR: {current_lr:.2e} | "
                  f"Time: {epoch_time:.1f}s")

            # Early stopping check
            if self.early_stopping(metrics['mean_auc'], epoch, self.model):
                print(f"\nEarly stopping triggered at epoch {epoch}")
                print(f"Best epoch: {self.early_stopping.best_epoch} "
                      f"with AUC: {self.early_stopping.best_score:.4f}")
                break

        total_time = time.time() - start_time
        print(f"\n{'='*60}")
        print(f"Training completed in {total_time/60:.1f} minutes")
        print(f"Best validation AUC: {self.early_stopping.best_score:.4f}")
        print(f"{'='*60}\n")

        # Save training history
        self._save_history()

        return self.history

    def _save_history(self):
        """Save training history to JSON."""
        history_path = self.output_dir / 'training_history.json'

        # Convert numpy types to Python types for JSON serialization
        history_serializable = {}
        for key, values in self.history.items():
            history_serializable[key] = [float(v) for v in values]

        history_serializable['best_epoch'] = self.early_stopping.best_epoch
        history_serializable['best_auc'] = float(self.early_stopping.best_score)
        history_serializable['timestamp'] = datetime.now().isoformat()

        with open(history_path, 'w') as f:
            json.dump(history_serializable, f, indent=2)

        print(f"Training history saved to {history_path}")

    def load_best_model(self):
        """Load the best model checkpoint."""
        checkpoint_path = self.output_dir / 'best_model.pt'
        if checkpoint_path.exists():
            checkpoint = torch.load(
                checkpoint_path,
                map_location=self.device,
                weights_only=False  # Allow loading full checkpoint dict
            )
            self.model.load_state_dict(checkpoint['model_state_dict'])
            print(f"Loaded best model from epoch {checkpoint['epoch']}")
        else:
            print("No checkpoint found!")