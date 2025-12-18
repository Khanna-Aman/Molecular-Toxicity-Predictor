"""
GNNExplainer Module for The Pocket Toxicologist.

Provides atom-level explanations for toxicity predictions using
gradient-based attribution (simple, fast, reliable).

Usage:
    explainer = ToxExplainer(model_path)
    result = explainer.explain("CCO", task_index=0)
    # result.atom_importance contains per-atom contribution scores
"""

import torch
import torch.nn.functional as F
from pathlib import Path
from dataclasses import dataclass
from typing import Dict, List, Optional, Union
from rdkit import Chem

from src.inference.predictor import TOX21_TASKS, validate_smiles


@dataclass
class ExplanationResult:
    """Result of an explanation request."""
    smiles: str
    task: str
    is_valid: bool
    prediction: Optional[float] = None
    atom_importance: Optional[List[float]] = None
    atom_symbols: Optional[List[str]] = None
    error: Optional[str] = None
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            'smiles': self.smiles,
            'task': self.task,
            'is_valid': self.is_valid,
            'prediction': self.prediction,
            'atom_importance': self.atom_importance,
            'atom_symbols': self.atom_symbols,
            'error': self.error
        }
    
    def get_top_atoms(self, n: int = 5) -> List[dict]:
        """Get top N most important atoms."""
        if not self.atom_importance or not self.atom_symbols:
            return []
        
        indexed = [(i, self.atom_symbols[i], self.atom_importance[i]) 
                   for i in range(len(self.atom_importance))]
        indexed.sort(key=lambda x: x[2], reverse=True)
        
        return [{'index': i, 'symbol': s, 'importance': round(imp, 4)} 
                for i, s, imp in indexed[:n]]


class ToxExplainer:
    """
    Gradient-based explainer for toxicity predictions.
    
    Uses input gradient method for fast, reliable atom attributions.
    """
    
    def __init__(
        self, 
        model_path: Union[str, Path],
        device: Optional[str] = None
    ):
        """
        Initialize explainer with trained model.
        
        Args:
            model_path: Path to model checkpoint (.pt file)
            device: Device to use ('cpu', 'cuda', or None for auto-detect)
        """
        self.model_path = Path(model_path)
        
        if device is None:
            self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        else:
            self.device = torch.device(device)
        
        self.model = None
        self._load_model()
    
    def _load_model(self):
        """Load model from checkpoint."""
        if not self.model_path.exists():
            raise FileNotFoundError(f"Model not found: {self.model_path}")
        
        from src.models.gcn import ToxGCN
        
        checkpoint = torch.load(
            self.model_path, 
            map_location=self.device,
            weights_only=False
        )
        
        self.model = ToxGCN()
        self.model.load_state_dict(checkpoint['model_state_dict'])
        self.model.to(self.device)
        self.model.eval()
    
    def _smiles_to_graph(self, smiles: str):
        """Convert SMILES to PyG graph."""
        from src.data.featurization import molecule_to_graph
        return molecule_to_graph(smiles)
    
    def _get_atom_symbols(self, smiles: str) -> List[str]:
        """Get atom symbols from SMILES."""
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            return []
        return [atom.GetSymbol() for atom in mol.GetAtoms()]
    
    def explain(
        self, 
        smiles: str, 
        task: Union[int, str] = 0
    ) -> ExplanationResult:
        """
        Generate atom-level explanation for a prediction.
        
        Args:
            smiles: SMILES string
            task: Task index (0-11) or task name (e.g., 'NR-AR')
            
        Returns:
            ExplanationResult with atom importance scores
        """
        # Resolve task name to index
        if isinstance(task, str):
            if task not in TOX21_TASKS:
                return ExplanationResult(
                    smiles=smiles, task=str(task), is_valid=False,
                    error=f"Unknown task: {task}. Valid: {TOX21_TASKS}"
                )
            task_idx = TOX21_TASKS.index(task)
            task_name = task
        else:
            task_idx = task
            task_name = TOX21_TASKS[task_idx] if 0 <= task_idx < 12 else f"Task-{task_idx}"
        
        # Validate SMILES
        is_valid, error, mol = validate_smiles(smiles)
        if not is_valid:
            return ExplanationResult(smiles=smiles, task=task_name, is_valid=False, error=error)
        
        # Convert to graph
        graph = self._smiles_to_graph(smiles)
        if graph is None:
            return ExplanationResult(
                smiles=smiles, task=task_name, is_valid=False,
                error="Failed to convert SMILES to graph"
            )
        
        # Move to device and enable gradients
        graph = graph.to(self.device)
        graph.batch = torch.zeros(graph.x.size(0), dtype=torch.long, device=self.device)
        x = graph.x.clone().requires_grad_(True)
        
        # Forward pass
        self.model.eval()
        output = self.model(x, graph.edge_index, graph.batch)
        pred_prob = torch.sigmoid(output[0, task_idx])
        
        # Backward pass for gradients
        pred_prob.backward()
        
        # Get atom importance from gradient magnitudes
        grad = x.grad.abs().sum(dim=1)  # Sum across feature dimensions
        importance = grad / (grad.sum() + 1e-8)  # Normalize to sum to 1
        
        atom_importance = importance.detach().cpu().tolist()
        atom_symbols = self._get_atom_symbols(smiles)
        
        return ExplanationResult(
            smiles=smiles,
            task=task_name,
            is_valid=True,
            prediction=round(pred_prob.item(), 4),
            atom_importance=[round(x, 4) for x in atom_importance],
            atom_symbols=atom_symbols
        )

