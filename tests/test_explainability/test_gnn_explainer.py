"""
Unit tests for src/explainability/gnn_explainer.py

Tests the ToxExplainer class and ExplanationResult.
"""

import pytest
from pathlib import Path


class TestExplanationResult:
    """Tests for ExplanationResult dataclass."""
    
    @pytest.fixture
    def sample_result(self):
        """Create a sample explanation result."""
        from src.explainability.gnn_explainer import ExplanationResult
        return ExplanationResult(
            smiles="CCO",
            task="NR-AR",
            is_valid=True,
            prediction=0.25,
            atom_importance=[0.4, 0.35, 0.25],
            atom_symbols=["C", "C", "O"]
        )
    
    def test_to_dict(self, sample_result):
        """to_dict should return all fields."""
        d = sample_result.to_dict()
        
        assert d["smiles"] == "CCO"
        assert d["task"] == "NR-AR"
        assert d["is_valid"] is True
        assert d["prediction"] == 0.25
        assert len(d["atom_importance"]) == 3
    
    def test_get_top_atoms(self, sample_result):
        """get_top_atoms should return sorted atoms."""
        top = sample_result.get_top_atoms(2)
        
        assert len(top) == 2
        assert top[0]["index"] == 0  # Highest importance
        assert top[0]["symbol"] == "C"
        assert top[0]["importance"] == 0.4
    
    def test_get_top_atoms_empty(self):
        """get_top_atoms should handle invalid results."""
        from src.explainability.gnn_explainer import ExplanationResult
        result = ExplanationResult(
            smiles="invalid",
            task="NR-AR",
            is_valid=False,
            error="Invalid SMILES"
        )
        
        assert result.get_top_atoms(5) == []


class TestToxExplainer:
    """Tests for ToxExplainer class."""
    
    @pytest.fixture
    def explainer(self):
        """Load explainer for testing."""
        from src.explainability.gnn_explainer import ToxExplainer
        model_path = Path("data/models/best_model.pt")
        if not model_path.exists():
            pytest.skip("Model file not found")
        return ToxExplainer(model_path)
    
    def test_explain_valid_smiles(self, explainer):
        """Should explain valid SMILES."""
        result = explainer.explain("CCO", task="NR-AR")
        
        assert result.is_valid is True
        assert result.prediction is not None
        assert result.atom_importance is not None
        assert len(result.atom_importance) == 3  # C, C, O
    
    def test_explain_by_task_index(self, explainer):
        """Should accept task index."""
        result = explainer.explain("CCO", task=0)
        
        assert result.is_valid is True
        assert result.task == "NR-AR"
    
    def test_explain_by_task_name(self, explainer):
        """Should accept task name."""
        result = explainer.explain("CCO", task="SR-p53")
        
        assert result.is_valid is True
        assert result.task == "SR-p53"
    
    def test_explain_invalid_smiles(self, explainer):
        """Should handle invalid SMILES."""
        result = explainer.explain("not_valid", task="NR-AR")
        
        assert result.is_valid is False
        assert result.error is not None
    
    def test_explain_invalid_task(self, explainer):
        """Should handle invalid task name."""
        result = explainer.explain("CCO", task="INVALID-TASK")
        
        assert result.is_valid is False
        assert "Unknown task" in result.error
    
    def test_atom_importance_sums_to_one(self, explainer):
        """Atom importance should sum to ~1."""
        result = explainer.explain("CCO", task="NR-AR")
        
        total = sum(result.atom_importance)
        assert 0.99 <= total <= 1.01
    
    def test_atom_symbols_match_molecule(self, explainer):
        """Atom symbols should match molecule."""
        result = explainer.explain("c1ccccc1", task="NR-AR")  # Benzene
        
        assert result.is_valid is True
        assert len(result.atom_symbols) == 6
        assert all(s == "C" for s in result.atom_symbols)
    
    def test_complex_molecule(self, explainer):
        """Should handle complex molecules."""
        caffeine = "CN1C=NC2=C1C(=O)N(C(=O)N2C)C"
        result = explainer.explain(caffeine, task="NR-AhR")
        
        assert result.is_valid is True
        assert len(result.atom_importance) > 10


class TestExplainEndpoint:
    """Tests for /explain API endpoint."""
    
    @pytest.fixture
    def client(self):
        """Create test client."""
        from fastapi.testclient import TestClient
        from src.api.main import app
        
        with TestClient(app) as c:
            yield c
    
    def test_explain_returns_200(self, client):
        """Explain endpoint should return 200."""
        response = client.post("/explain", json={"smiles": "CCO", "task": "NR-AR"})
        assert response.status_code == 200
    
    def test_explain_response_structure(self, client):
        """Response should have expected fields."""
        response = client.post("/explain", json={"smiles": "CCO", "task": "NR-AR"})
        data = response.json()
        
        assert "smiles" in data
        assert "task" in data
        assert "is_valid" in data
        assert "prediction" in data
        assert "atom_importance" in data
        assert "top_atoms" in data
        assert "latency_ms" in data
    
    def test_explain_top_atoms(self, client):
        """Should return top atoms."""
        response = client.post("/explain", json={"smiles": "CCO", "task": "NR-AR"})
        data = response.json()
        
        assert len(data["top_atoms"]) <= 5
        for atom in data["top_atoms"]:
            assert "index" in atom
            assert "symbol" in atom
            assert "importance" in atom
    
    def test_explain_invalid_smiles(self, client):
        """Should handle invalid SMILES."""
        response = client.post("/explain", json={"smiles": "invalid", "task": "NR-AR"})
        data = response.json()
        
        assert response.status_code == 200
        assert data["is_valid"] is False

