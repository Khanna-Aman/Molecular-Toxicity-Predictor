"""
Graph Featurization Module for The Pocket Toxicologist.

Converts SMILES strings to PyTorch Geometric graph objects with
rich node (atom) and edge (bond) features for GCN training.
"""

from typing import List, Optional, Tuple
import torch
import numpy as np
from rdkit import Chem
from torch_geometric.data import Data

# Atom feature specifications
ATOM_TYPES = ['C', 'N', 'O', 'S', 'F', 'Cl', 'Br', 'I', 'P', 'Si', 'B', 'Na', 'K', 'Ca', 'Unknown']
HYBRIDIZATIONS = [
    Chem.rdchem.HybridizationType.SP,
    Chem.rdchem.HybridizationType.SP2,
    Chem.rdchem.HybridizationType.SP3,
    Chem.rdchem.HybridizationType.SP3D,
    Chem.rdchem.HybridizationType.SP3D2,
]
MAX_DEGREE = 6
MAX_HYDROGENS = 4

# Bond feature specifications
BOND_TYPES = [
    Chem.rdchem.BondType.SINGLE,
    Chem.rdchem.BondType.DOUBLE,
    Chem.rdchem.BondType.TRIPLE,
    Chem.rdchem.BondType.AROMATIC,
]


def one_hot_encode(value, choices: list) -> List[int]:
    """One-hot encode a value from a list of choices."""
    encoding = [0] * len(choices)
    try:
        idx = choices.index(value)
        encoding[idx] = 1
    except ValueError:
        # Value not in choices, use last position as "Unknown"
        if len(encoding) > 0:
            encoding[-1] = 1
    return encoding


def get_atom_features(atom) -> List[float]:
    """
    Extract features from an RDKit atom.
    
    Features (39 dimensions total):
    - Atom type: one-hot (15)
    - Degree: one-hot (7)
    - Formal charge: scalar (1)
    - Hybridization: one-hot (5)
    - Aromaticity: boolean (1)
    - Total Hydrogens: one-hot (5)
    - In ring: boolean (1)
    - Chirality: one-hot (4)
    
    Returns:
        List of atom features
    """
    # Atom type
    symbol = atom.GetSymbol()
    if symbol not in ATOM_TYPES[:-1]:
        symbol = 'Unknown'
    atom_type = one_hot_encode(symbol, ATOM_TYPES)
    
    # Degree (0-6)
    degree = one_hot_encode(min(atom.GetDegree(), MAX_DEGREE), list(range(MAX_DEGREE + 1)))
    
    # Formal charge (normalized)
    charge = [float(atom.GetFormalCharge())]
    
    # Hybridization
    hybridization = one_hot_encode(atom.GetHybridization(), HYBRIDIZATIONS)
    
    # Aromaticity
    aromatic = [1.0 if atom.GetIsAromatic() else 0.0]
    
    # Total hydrogens (0-4)
    n_hydrogens = one_hot_encode(min(atom.GetTotalNumHs(), MAX_HYDROGENS), list(range(MAX_HYDROGENS + 1)))
    
    # In ring
    in_ring = [1.0 if atom.IsInRing() else 0.0]
    
    # Chirality
    chirality_types = ['CHI_UNSPECIFIED', 'CHI_TETRAHEDRAL_CW', 'CHI_TETRAHEDRAL_CCW', 'CHI_OTHER']
    chiral_tag = str(atom.GetChiralTag()).split('.')[-1]
    chirality = one_hot_encode(chiral_tag, chirality_types)
    
    return atom_type + degree + charge + hybridization + aromatic + n_hydrogens + in_ring + chirality


def get_bond_features(bond) -> List[float]:
    """
    Extract features from an RDKit bond.
    
    Features (10 dimensions total):
    - Bond type: one-hot (4)
    - Conjugated: boolean (1)
    - In ring: boolean (1)
    - Stereo: one-hot (4)
    
    Returns:
        List of bond features
    """
    # Bond type
    bond_type = one_hot_encode(bond.GetBondType(), BOND_TYPES)
    
    # Conjugation
    conjugated = [1.0 if bond.GetIsConjugated() else 0.0]
    
    # In ring
    in_ring = [1.0 if bond.IsInRing() else 0.0]
    
    # Stereochemistry
    stereo_types = ['STEREONONE', 'STEREOZ', 'STEREOE', 'STEREOCIS']
    stereo = str(bond.GetStereo()).split('.')[-1]
    stereochemistry = one_hot_encode(stereo, stereo_types)
    
    return bond_type + conjugated + in_ring + stereochemistry


def molecule_to_graph(smiles: str, y: Optional[torch.Tensor] = None) -> Optional[Data]:
    """
    Convert a SMILES string to a PyTorch Geometric Data object.
    
    Args:
        smiles: SMILES string
        y: Optional label tensor
        
    Returns:
        PyG Data object or None if conversion fails
    """
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    
    # Get atom features
    atom_features = []
    for atom in mol.GetAtoms():
        atom_features.append(get_atom_features(atom))
    
    x = torch.tensor(atom_features, dtype=torch.float)
    
    # Get edge index and edge features
    edge_index = []
    edge_attr = []
    
    for bond in mol.GetBonds():
        i = bond.GetBeginAtomIdx()
        j = bond.GetEndAtomIdx()
        
        bond_features = get_bond_features(bond)
        
        # Add edges in both directions (undirected graph)
        edge_index.append([i, j])
        edge_index.append([j, i])
        edge_attr.append(bond_features)
        edge_attr.append(bond_features)
    
    if len(edge_index) > 0:
        edge_index = torch.tensor(edge_index, dtype=torch.long).t().contiguous()
        edge_attr = torch.tensor(edge_attr, dtype=torch.float)
    else:
        # Handle molecules with no bonds (single atoms)
        edge_index = torch.zeros((2, 0), dtype=torch.long)
        edge_attr = torch.zeros((0, 10), dtype=torch.float)
    
    # Create Data object
    data = Data(x=x, edge_index=edge_index, edge_attr=edge_attr)
    
    if y is not None:
        data.y = y
    
    # Store SMILES for reference
    data.smiles = smiles

    return data


def batch_convert_smiles(
    smiles_list: List[str],
    labels_list: Optional[List[torch.Tensor]] = None,
    show_progress: bool = True
) -> Tuple[List[Data], List[str]]:
    """
    Convert a batch of SMILES strings to PyG Data objects.

    Args:
        smiles_list: List of SMILES strings
        labels_list: Optional list of label tensors
        show_progress: Show progress bar

    Returns:
        Tuple of (list of Data objects, list of failed SMILES)
    """
    from tqdm import tqdm

    graphs = []
    failed = []

    iterator = tqdm(enumerate(smiles_list), total=len(smiles_list),
                    desc="Converting", disable=not show_progress)

    for i, smiles in iterator:
        y = labels_list[i] if labels_list is not None else None
        data = molecule_to_graph(smiles, y=y)

        if data is not None:
            graphs.append(data)
        else:
            failed.append(smiles)

    return graphs, failed


# Feature dimensions for reference
ATOM_FEATURE_DIM = 39  # 15+7+1+5+1+5+1+4
BOND_FEATURE_DIM = 10  # 4+1+1+4

