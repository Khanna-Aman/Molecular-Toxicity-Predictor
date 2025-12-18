"""
Integration tests for end-to-end prediction flow.

Tests the complete pipeline: SMILES → Preprocessing → Graph → Model → Prediction
"""

import pytest
import torch
from pathlib import Path


class TestEndToEndPrediction:
    """Integration tests for complete prediction pipeline."""
    
    @pytest.fixture
    def predictor(self):
        """Load the ToxPredictor for testing."""
        from src.inference import ToxPredictor
        model_path = Path("data/models/best_model.pt")
        if not model_path.exists():
            pytest.skip("Model file not found")
        return ToxPredictor(model_path)
    
    def test_simple_molecule_prediction(self, predictor):
        """Test prediction for simple molecule (ethanol)."""
        result = predictor.predict("CCO")
        
        assert result.is_valid is True
        assert result.predictions is not None
        assert len(result.predictions) == 12
    
    def test_complex_molecule_prediction(self, predictor):
        """Test prediction for complex molecule (caffeine)."""
        caffeine = "CN1C=NC2=C1C(=O)N(C(=O)N2C)C"
        result = predictor.predict(caffeine)
        
        assert result.is_valid is True
        assert len(result.predictions) == 12
    
    def test_known_toxic_molecule(self, predictor):
        """Test prediction for known toxic molecule."""
        # Benzene - known carcinogen
        benzene = "c1ccccc1"
        result = predictor.predict(benzene)
        
        assert result.is_valid is True
        # At least check it returns predictions
        assert len(result.predictions) == 12
    
    def test_prediction_probabilities_range(self, predictor):
        """All predictions should be in [0, 1]."""
        result = predictor.predict("CCO")
        
        for task, prob in result.predictions.items():
            assert 0 <= prob <= 1, f"Probability for {task} out of range: {prob}"
    
    def test_invalid_smiles_handling(self, predictor):
        """Invalid SMILES should return is_valid=False."""
        result = predictor.predict("not_a_valid_smiles")
        
        assert result.is_valid is False
        assert result.error is not None
    
    def test_batch_predictions_consistency(self, predictor):
        """Same SMILES should produce same predictions."""
        smiles = "CC(=O)O"  # Acetic acid
        
        result1 = predictor.predict(smiles)
        result2 = predictor.predict(smiles)
        
        for task in result1.predictions:
            assert abs(result1.predictions[task] - result2.predictions[task]) < 1e-5


class TestDataPipelineIntegration:
    """Integration tests for data pipeline."""
    
    def test_preprocessing_to_graph(self):
        """Test preprocessing output feeds into graph conversion."""
        from src.data.preprocessing import standardize_smiles
        from src.data.featurization import molecule_to_graph
        
        # Start with raw SMILES
        raw_smiles = "CCO.[Na+]"  # Ethanol with salt
        
        # Preprocess
        standardized, status = standardize_smiles(raw_smiles)
        assert status == "success"
        
        # Convert to graph
        graph = molecule_to_graph(standardized)
        assert graph is not None
        assert graph.x.shape[1] == 39  # Expected atom features
    
    def test_graph_to_model(self):
        """Test graph feeds correctly into model."""
        from src.data.featurization import molecule_to_graph
        from src.models.gcn import ToxGCN
        
        # Create graph
        graph = molecule_to_graph("CCO")
        graph.batch = torch.zeros(graph.x.shape[0], dtype=torch.long)
        
        # Load model
        model = ToxGCN()
        model.eval()
        
        # Forward pass
        with torch.no_grad():
            output = model(graph.x, graph.edge_index, graph.batch)
        
        assert output.shape == (1, 12)


class TestModelLoadingIntegration:
    """Integration tests for model loading."""
    
    def test_model_loads_from_checkpoint(self):
        """Test model loads correctly from checkpoint."""
        from src.inference import ToxPredictor
        model_path = Path("data/models/best_model.pt")
        
        if not model_path.exists():
            pytest.skip("Model file not found")
        
        predictor = ToxPredictor(model_path)
        assert predictor.model is not None
    
    def test_model_in_eval_mode(self):
        """Loaded model should be in eval mode."""
        from src.inference import ToxPredictor
        model_path = Path("data/models/best_model.pt")
        
        if not model_path.exists():
            pytest.skip("Model file not found")
        
        predictor = ToxPredictor(model_path)
        assert not predictor.model.training


class TestAPIIntegration:
    """Integration tests for API with real model."""
    
    @pytest.fixture
    def client(self):
        """Create test client."""
        from fastapi.testclient import TestClient
        from src.api.main import app
        
        with TestClient(app) as c:
            yield c
    
    def test_full_api_prediction_flow(self, client):
        """Test complete flow: HTTP request → API → Model → Response."""
        # Make prediction request
        response = client.post("/predict", json={"smiles": "CCO"})
        
        assert response.status_code == 200
        
        data = response.json()
        assert data["is_valid"] is True
        assert len(data["predictions"]) == 12
        
        # Verify all tasks are present
        task_names = [p["task"] for p in data["predictions"]]
        assert "NR-AR" in task_names
        assert "SR-p53" in task_names
    
    def test_api_latency_acceptable(self, client):
        """API latency should be under 500ms."""
        response = client.post("/predict", json={"smiles": "CCO"})
        data = response.json()
        
        assert data["latency_ms"] < 500  # Target from requirements

