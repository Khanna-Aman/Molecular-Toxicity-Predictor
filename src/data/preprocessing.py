"""
SMILES Preprocessing Module for The Pocket Toxicologist.

Provides functions for standardizing and validating molecular SMILES strings
using RDKit for consistent graph featurization.
"""

from typing import Optional, Tuple, List
import logging
from rdkit import Chem
from rdkit.Chem import SaltRemover, AllChem
from rdkit.Chem.MolStandardize import rdMolStandardize

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize salt remover with default salts
SALT_REMOVER = SaltRemover.SaltRemover()


def validate_smiles(smiles: str) -> bool:
    """
    Validate if a SMILES string can be parsed by RDKit.
    
    Args:
        smiles: SMILES string to validate
        
    Returns:
        True if valid, False otherwise
    """
    if not smiles or not isinstance(smiles, str):
        return False
    mol = Chem.MolFromSmiles(smiles)
    return mol is not None


def canonicalize_smiles(smiles: str) -> Optional[str]:
    """
    Convert SMILES to canonical form.
    
    Args:
        smiles: SMILES string to canonicalize
        
    Returns:
        Canonical SMILES or None if invalid
    """
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    return Chem.MolToSmiles(mol, canonical=True)


def remove_salts(smiles: str) -> Optional[str]:
    """
    Remove salts and keep the largest fragment.
    
    Args:
        smiles: SMILES string with potential salts
        
    Returns:
        SMILES of largest fragment or None if invalid
    """
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    
    try:
        # Remove common salts
        mol = SALT_REMOVER.StripMol(mol, dontRemoveEverything=True)
        
        # If still multiple fragments, keep largest
        fragments = Chem.GetMolFrags(mol, asMols=True)
        if len(fragments) > 1:
            mol = max(fragments, key=lambda x: x.GetNumAtoms())
        
        return Chem.MolToSmiles(mol, canonical=True)
    except Exception as e:
        logger.warning(f"Salt removal failed for {smiles}: {e}")
        return None


def neutralize_charges(smiles: str) -> Optional[str]:
    """
    Neutralize charged molecules where possible.
    
    Args:
        smiles: SMILES string to neutralize
        
    Returns:
        Neutralized SMILES or None if invalid
    """
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    
    try:
        uncharger = rdMolStandardize.Uncharger()
        mol = uncharger.uncharge(mol)
        return Chem.MolToSmiles(mol, canonical=True)
    except Exception as e:
        logger.warning(f"Neutralization failed for {smiles}: {e}")
        return Chem.MolToSmiles(mol, canonical=True)  # Return original if neutralization fails


def standardize_smiles(smiles: str) -> Tuple[Optional[str], str]:
    """
    Apply full standardization pipeline to a SMILES string.
    
    Pipeline:
    1. Validate SMILES
    2. Remove salts (keep largest fragment)
    3. Neutralize charges
    4. Canonicalize
    
    Args:
        smiles: SMILES string to standardize
        
    Returns:
        Tuple of (standardized_smiles, status_message)
    """
    # Step 1: Validate
    if not validate_smiles(smiles):
        return None, "invalid_smiles"
    
    # Step 2: Remove salts
    cleaned = remove_salts(smiles)
    if cleaned is None:
        return None, "salt_removal_failed"
    
    # Step 3: Neutralize
    neutralized = neutralize_charges(cleaned)
    if neutralized is None:
        return None, "neutralization_failed"
    
    # Step 4: Final canonicalization
    canonical = canonicalize_smiles(neutralized)
    if canonical is None:
        return None, "canonicalization_failed"
    
    return canonical, "success"

