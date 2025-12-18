"""
Fixtures for API tests.
"""

import pytest
from fastapi.testclient import TestClient


@pytest.fixture(scope="module")
def client():
    """Create a test client for the FastAPI app."""
    from src.api.main import app
    
    with TestClient(app) as c:
        yield c


@pytest.fixture
def valid_predict_payload():
    """Valid payload for /predict endpoint."""
    return {"smiles": "CCO"}  # Ethanol


@pytest.fixture
def invalid_predict_payload():
    """Invalid payload for /predict endpoint."""
    return {"smiles": "not_a_valid_smiles"}


@pytest.fixture
def complex_molecule_payload():
    """Complex molecule for testing."""
    return {"smiles": "CC(=O)Nc1ccc(O)cc1"}  # Paracetamol/Acetaminophen

