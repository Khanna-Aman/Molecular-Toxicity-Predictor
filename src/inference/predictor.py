"""
Standalone Inference Module for The Pocket Toxicologist.

This module provides a clean, production-ready interface for 
toxicity prediction from SMILES strings.

Usage:
    predictor = ToxPredictor("data/models/best_model.pt")
    result = predictor.predict("CCO")  # Ethanol
    print(result.predictions)  # Dict of task -> probability
"""

import torch
from pathlib import Path
from dataclasses import dataclass
from typing import Dict, Optional, List, Union
from rdkit import Chem
from rdkit import RDLogger

# Suppress RDKit warnings for cleaner logs
RDLogger.DisableLog('rdApp.*')


# Tox21 task names in order
TOX21_TASKS = [
    'NR-AR', 'NR-AR-LBD', 'NR-AhR', 'NR-Aromatase',
    'NR-ER', 'NR-ER-LBD', 'NR-PPAR-gamma', 'SR-ARE',
    'SR-ATAD5', 'SR-HSE', 'SR-MMP', 'SR-p53'
]


@dataclass
class PredictionResult:
    """Result of a toxicity prediction."""
    smiles: str
    is_valid: bool
    predictions: Optional[Dict[str, float]] = None
    error: Optional[str] = None
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            'smiles': self.smiles,
            'is_valid': self.is_valid,
            'predictions': self.predictions,
            'error': self.error
        }


def validate_smiles(smiles: str) -> tuple[bool, Optional[str], Optional[Chem.Mol]]:
    """
    Validate a SMILES string.
    
    Args:
        smiles: SMILES string to validate
        
    Returns:
        Tuple of (is_valid, error_message, mol_object)
    """
    if not smiles or not isinstance(smiles, str):
        return False, "SMILES must be a non-empty string", None
    
    smiles = smiles.strip()
    if not smiles:
        return False, "SMILES cannot be empty or whitespace only", None
    
    # Try to parse with RDKit
    try:
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            return False, f"Invalid SMILES: '{smiles}' could not be parsed", None
        
        # Basic sanity checks
        if mol.GetNumAtoms() == 0:
            return False, "Molecule has no atoms", None
        if mol.GetNumAtoms() > 500:
            return False, f"Molecule too large ({mol.GetNumAtoms()} atoms, max 500)", None
            
        return True, None, mol
        
    except Exception as e:
        return False, f"Error parsing SMILES: {str(e)}", None


class ToxPredictor:
    """
    Production-ready toxicity predictor.
    
    Handles:
    - Model loading (CPU/GPU agnostic)
    - SMILES validation
    - Graph featurization
    - Batch prediction
    """
    
    def __init__(
        self, 
        model_path: Union[str, Path],
        device: Optional[str] = None
    ):
        """
        Initialize predictor with trained model.
        
        Args:
            model_path: Path to model checkpoint (.pt file)
            device: Device to use ('cpu', 'cuda', or None for auto-detect)
        """
        self.model_path = Path(model_path)
        
        # Auto-detect device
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
        
        # Import here to avoid circular imports
        from src.models.gcn import ToxGCN
        
        # Load checkpoint with CPU mapping for portability
        checkpoint = torch.load(
            self.model_path, 
            map_location=self.device,
            weights_only=False
        )
        
        # Create model and load weights
        self.model = ToxGCN()
        self.model.load_state_dict(checkpoint['model_state_dict'])
        self.model.to(self.device)
        self.model.eval()
        
        print(f"✓ Model loaded from {self.model_path}")
        print(f"  Device: {self.device}")
        print(f"  Parameters: {self.model.count_parameters():,}")
    
    def _smiles_to_graph(self, smiles: str):
        """Convert SMILES to PyG graph."""
        from src.data.featurization import molecule_to_graph
        return molecule_to_graph(smiles)
    
    def predict(self, smiles: str) -> PredictionResult:
        """
        Predict toxicity for a single SMILES.
        
        Args:
            smiles: SMILES string
            
        Returns:
            PredictionResult with predictions or error
        """
        # Validate SMILES
        is_valid, error, mol = validate_smiles(smiles)
        if not is_valid:
            return PredictionResult(smiles=smiles, is_valid=False, error=error)
        
        # Convert to graph
        graph = self._smiles_to_graph(smiles)
        if graph is None:
            return PredictionResult(
                smiles=smiles, 
                is_valid=False, 
                error="Failed to convert SMILES to graph"
            )
        
        # Run inference
        graph = graph.to(self.device)
        graph.batch = torch.zeros(graph.x.size(0), dtype=torch.long, device=self.device)

        with torch.no_grad():
            probs = self.model.predict_proba(graph)

        # Convert to dict with task names
        probs_np = probs.cpu().numpy()[0]
        predictions = {task: float(probs_np[i]) for i, task in enumerate(TOX21_TASKS)}

        return PredictionResult(
            smiles=smiles,
            is_valid=True,
            predictions=predictions
        )

    def predict_batch(self, smiles_list: List[str]) -> List[PredictionResult]:
        """
        Predict toxicity for multiple SMILES.

        Args:
            smiles_list: List of SMILES strings

        Returns:
            List of PredictionResults
        """
        return [self.predict(smiles) for smiles in smiles_list]

    def get_top_toxic_tasks(
        self,
        result: PredictionResult,
        threshold: float = 0.5
    ) -> List[tuple[str, float]]:
        """
        Get tasks predicted as toxic (above threshold).

        Args:
            result: Prediction result
            threshold: Probability threshold for toxicity

        Returns:
            List of (task_name, probability) tuples, sorted by probability
        """
        if not result.is_valid or result.predictions is None:
            return []

        toxic = [(task, prob) for task, prob in result.predictions.items() if prob >= threshold]
        return sorted(toxic, key=lambda x: x[1], reverse=True)

