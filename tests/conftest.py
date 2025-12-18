"""
Shared pytest fixtures for The Pocket Toxicologist tests.
"""

import pytest
import torch
from pathlib import Path


# ============ Sample SMILES for Testing ============

@pytest.fixture
def valid_smiles():
    """Common valid SMILES strings for testing."""
    return [
        "CCO",           # Ethanol
        "CC(=O)O",       # Acetic acid
        "c1ccccc1",      # Benzene
        "CC(C)O",        # Isopropanol
        "CN",            # Methylamine
        "C",             # Methane (single atom)
    ]


@pytest.fixture
def invalid_smiles():
    """Invalid SMILES strings for testing."""
    return [
        "not_a_smiles",
        "XYZ123",
        "",
        None,
        "C(C(C",  # Unbalanced parentheses
    ]


@pytest.fixture
def smiles_with_salts():
    """SMILES containing salts for testing preprocessing."""
    return [
        "CCO.[Na+]",           # Ethanol + sodium
        "CC(=O)O.[Cl-]",       # Acetic acid + chloride
        "c1ccccc1.[K+].[Cl-]", # Benzene + KCl
    ]


@pytest.fixture
def charged_smiles():
    """Charged SMILES for testing neutralization."""
    return [
        "[NH4+]",      # Ammonium
        "[O-]",        # Oxide
        "CC([O-])=O",  # Acetate
    ]


# ============ Model Fixtures ============

@pytest.fixture
def model_path():
    """Path to trained model."""
    return Path("data/models/best_model.pt")


@pytest.fixture
def model_exists(model_path):
    """Check if model exists."""
    return model_path.exists()


# ============ Graph Fixtures ============

@pytest.fixture
def sample_graph():
    """Create a sample graph for testing GCN."""
    from src.data.featurization import molecule_to_graph
    return molecule_to_graph("CCO")


@pytest.fixture
def batch_graphs(valid_smiles):
    """Create a batch of graphs for testing."""
    from src.data.featurization import molecule_to_graph
    from torch_geometric.data import Batch
    
    graphs = [molecule_to_graph(s) for s in valid_smiles]
    graphs = [g for g in graphs if g is not None]
    return Batch.from_data_list(graphs)


# ============ API Fixtures ============

@pytest.fixture
def test_client():
    """Create a test client for FastAPI."""
    from fastapi.testclient import TestClient
    from src.api.main import app
    
    with TestClient(app) as client:
        yield client


# ============ Constants ============

@pytest.fixture
def tox21_tasks():
    """List of Tox21 task names."""
    return [
        "NR-AR", "NR-AR-LBD", "NR-AhR", "NR-Aromatase",
        "NR-ER", "NR-ER-LBD", "NR-PPAR-gamma", "SR-ARE",
        "SR-ATAD5", "SR-HSE", "SR-MMP", "SR-p53"
    ]


@pytest.fixture
def expected_atom_feature_dim():
    """Expected dimension of atom features."""
    return 39


@pytest.fixture
def expected_bond_feature_dim():
    """Expected dimension of bond features."""
    return 10

