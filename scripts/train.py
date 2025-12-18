#!/usr/bin/env python
"""
Training Script for The Pocket Toxicologist.

Usage:
    python scripts/train.py                    # Default settings
    python scripts/train.py --epochs 50        # Custom epochs
    python scripts/train.py --batch-size 64    # Custom batch size
    python scripts/train.py --no-amp           # Disable mixed precision
"""

import argparse
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import torch
from src.data.dataset import get_dataloaders
from src.models.gcn import ToxGCN
from src.models.trainer import Trainer


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description='Train ToxGCN model on Tox21 dataset'
    )
    
    # Data arguments
    parser.add_argument(
        '--data-dir', type=str, default='data',
        help='Path to data directory (default: data)'
    )
    parser.add_argument(
        '--batch-size', type=int, default=32,
        help='Batch size for training (default: 32)'
    )
    parser.add_argument(
        '--num-workers', type=int, default=0,
        help='Number of data loader workers (default: 0)'
    )
    
    # Model arguments
    parser.add_argument(
        '--hidden-dims', type=int, nargs='+', default=[64, 128, 256],
        help='Hidden dimensions for GCN layers (default: 64 128 256)'
    )
    
    # Training arguments
    parser.add_argument(
        '--epochs', type=int, default=100,
        help='Maximum number of epochs (default: 100)'
    )
    parser.add_argument(
        '--lr', type=float, default=1e-3,
        help='Learning rate (default: 1e-3)'
    )
    parser.add_argument(
        '--weight-decay', type=float, default=1e-4,
        help='Weight decay (default: 1e-4)'
    )
    parser.add_argument(
        '--patience', type=int, default=15,
        help='Early stopping patience (default: 15)'
    )
    parser.add_argument(
        '--no-amp', action='store_true',
        help='Disable mixed precision training'
    )
    parser.add_argument(
        '--no-class-weights', action='store_true',
        help='Disable class weights for imbalanced data'
    )
    
    # Output arguments
    parser.add_argument(
        '--output-dir', type=str, default='data/models',
        help='Output directory for checkpoints (default: data/models)'
    )
    
    return parser.parse_args()


def main():
    """Main training function."""
    args = parse_args()
    
    # Device setup
    if torch.cuda.is_available():
        device = torch.device('cuda')
        print(f"🚀 Using GPU: {torch.cuda.get_device_name(0)}")
        print(f"   CUDA Version: {torch.version.cuda}")
        print(f"   Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")
    else:
        device = torch.device('cpu')
        print("⚠️ GPU not available, using CPU")
    
    # Load data
    print("\n📊 Loading datasets...")
    train_loader, val_loader, test_loader = get_dataloaders(
        data_root=args.data_dir,
        batch_size=args.batch_size,
        num_workers=args.num_workers,
    )
    print(f"   Train: {len(train_loader.dataset)} samples, {len(train_loader)} batches")
    print(f"   Val:   {len(val_loader.dataset)} samples, {len(val_loader)} batches")
    print(f"   Test:  {len(test_loader.dataset)} samples, {len(test_loader)} batches")
    
    # Create model
    print("\n🤖 Creating model...")
    model = ToxGCN(
        num_node_features=train_loader.dataset.num_node_features,
        num_tasks=train_loader.dataset.num_tasks,
        hidden_dims=args.hidden_dims,
    )
    print(f"   Parameters: {model.count_parameters():,}")
    print(f"   Size: {model.get_model_size_mb():.2f} MB")
    
    # Create trainer
    trainer = Trainer(
        model=model,
        train_loader=train_loader,
        val_loader=val_loader,
        device=device,
        output_dir=args.output_dir,
        learning_rate=args.lr,
        weight_decay=args.weight_decay,
        num_epochs=args.epochs,
        patience=args.patience,
        use_class_weights=not args.no_class_weights,
        use_amp=not args.no_amp,
    )
    
    # Train
    history = trainer.train()
    
    # Final evaluation on test set
    print("\n📈 Final evaluation on test set...")
    trainer.load_best_model()
    test_loss, test_metrics = trainer.evaluate(test_loader)
    
    print(f"\n{'='*60}")
    print("TEST SET RESULTS")
    print(f"{'='*60}")
    print(f"Test Loss: {test_loss:.4f}")
    print(f"Test AUC:  {test_metrics['mean_auc']:.4f}")
    print(f"Test MCC:  {test_metrics['mean_mcc']:.4f}")
    print(f"{'='*60}")
    
    # Print per-task results
    print("\nPer-task AUC scores:")
    task_names = [
        'NR-AR', 'NR-AR-LBD', 'NR-AhR', 'NR-Aromatase', 'NR-ER', 'NR-ER-LBD',
        'NR-PPAR-gamma', 'SR-ARE', 'SR-ATAD5', 'SR-HSE', 'SR-MMP', 'SR-p53'
    ]
    for task in task_names:
        if f'{task}_auc' in test_metrics:
            print(f"  {task:15s}: {test_metrics[f'{task}_auc']:.4f}")
    
    print(f"\n✅ Training complete! Model saved to: {args.output_dir}/best_model.pt")


if __name__ == '__main__':
    main()

