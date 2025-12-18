"""
Tox21 Dataset Module for The Pocket Toxicologist.

Provides PyTorch Geometric Dataset and DataLoader for molecular graphs.
"""

from typing import Optional, List, Callable, Tuple
from pathlib import Path
import os
import pandas as pd
import torch
from torch_geometric.data import Data, InMemoryDataset
from torch_geometric.loader import DataLoader
from tqdm import tqdm


class Tox21Dataset(InMemoryDataset):
    """
    PyTorch Geometric Dataset for Tox21 molecular toxicity data.
    
    Converts SMILES to graph representations and handles multi-task labels.
    Labels use -1 for missing values (to be masked during training).
    """
    
    # Task names for reference
    TASKS = [
        'NR-AR', 'NR-AR-LBD', 'NR-AhR', 'NR-Aromatase', 'NR-ER', 'NR-ER-LBD',
        'NR-PPAR-gamma', 'SR-ARE', 'SR-ATAD5', 'SR-HSE', 'SR-MMP', 'SR-p53'
    ]
    
    def __init__(
        self,
        root: str,
        split: str = 'train',
        transform: Optional[Callable] = None,
        pre_transform: Optional[Callable] = None,
        pre_filter: Optional[Callable] = None,
    ):
        """
        Initialize Tox21 Dataset.
        
        Args:
            root: Root directory for data (contains raw/ and processed/)
            split: One of 'train', 'valid', 'test'
            transform: Transform to apply on each access
            pre_transform: Transform to apply during processing
            pre_filter: Filter to apply during processing
        """
        self.split = split
        super().__init__(root, transform, pre_transform, pre_filter)
        self.load(self.processed_paths[0])
    
    @property
    def raw_file_names(self) -> List[str]:
        """Files needed in raw/ directory."""
        return [f'tox21_{self.split}.csv']
    
    @property
    def processed_file_names(self) -> List[str]:
        """Files that will be created in processed/ directory."""
        return [f'tox21_{self.split}_graphs.pt']
    
    @property
    def raw_dir(self) -> str:
        """Use processed CSV files as raw input."""
        return os.path.join(self.root, 'processed')
    
    @property
    def processed_dir(self) -> str:
        """Directory for processed .pt files."""
        return os.path.join(self.root, 'processed', 'graphs')
    
    def download(self):
        """No download needed - data comes from TASK-101."""
        pass
    
    def process(self):
        """Convert CSV data to graph Data objects."""
        from src.data.featurization import molecule_to_graph
        
        # Load CSV
        csv_path = os.path.join(self.raw_dir, f'tox21_{self.split}.csv')
        df = pd.read_csv(csv_path)
        
        # Get task columns
        task_cols = [c for c in df.columns if c not in ['smiles', 'split']]
        
        data_list = []
        for idx, row in tqdm(df.iterrows(), total=len(df), 
                            desc=f"Processing {self.split}"):
            smiles = row['smiles']
            
            # Create label tensor (-1 for NaN/missing)
            labels = []
            for task in task_cols:
                val = row[task]
                if pd.isna(val):
                    labels.append(-1.0)  # Missing label marker
                else:
                    labels.append(float(val))
            y = torch.tensor([labels], dtype=torch.float)
            
            # Convert to graph
            data = molecule_to_graph(smiles, y=y)
            if data is not None:
                data_list.append(data)
        
        # Apply pre-filter and pre-transform
        if self.pre_filter is not None:
            data_list = [d for d in data_list if self.pre_filter(d)]
        
        if self.pre_transform is not None:
            data_list = [self.pre_transform(d) for d in data_list]
        
        # Save processed data
        self.save(data_list, self.processed_paths[0])
    
    @property
    def num_tasks(self) -> int:
        """Number of toxicity prediction tasks."""
        return len(self.TASKS)
    
    @property
    def num_node_features(self) -> int:
        """Dimension of node features."""
        return 39  # From featurization.py
    
    @property
    def num_edge_features(self) -> int:
        """Dimension of edge features."""
        return 10  # From featurization.py


def get_dataloaders(
    data_root: str,
    batch_size: int = 32,
    num_workers: int = 0,
) -> Tuple[DataLoader, DataLoader, DataLoader]:
    """
    Create train, validation, and test DataLoaders.
    
    Args:
        data_root: Path to data directory
        batch_size: Batch size for DataLoader
        num_workers: Number of worker processes
        
    Returns:
        Tuple of (train_loader, val_loader, test_loader)
    """
    train_dataset = Tox21Dataset(root=data_root, split='train')
    val_dataset = Tox21Dataset(root=data_root, split='valid')
    test_dataset = Tox21Dataset(root=data_root, split='test')
    
    train_loader = DataLoader(
        train_dataset, batch_size=batch_size, shuffle=True, 
        num_workers=num_workers, drop_last=True
    )
    val_loader = DataLoader(
        val_dataset, batch_size=batch_size, shuffle=False,
        num_workers=num_workers
    )
    test_loader = DataLoader(
        test_dataset, batch_size=batch_size, shuffle=False,
        num_workers=num_workers
    )
    
    return train_loader, val_loader, test_loader

