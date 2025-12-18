"""
Unit tests for src/api/main.py

Tests all FastAPI endpoints: /health, /tasks, /predict
"""

import pytest


class TestHealthEndpoint:
    """Tests for GET /health endpoint."""
    
    def test_health_returns_200(self, client):
        """Health endpoint should return 200."""
        response = client.get("/health")
        assert response.status_code == 200
    
    def test_health_response_structure(self, client):
        """Health response should have expected fields."""
        response = client.get("/health")
        data = response.json()
        
        assert "status" in data
        assert "model_loaded" in data
        assert "device" in data
    
    def test_health_model_loaded(self, client):
        """Model should be loaded in test environment."""
        response = client.get("/health")
        data = response.json()
        
        # Model should be loaded if file exists
        assert data["model_loaded"] is True
        assert data["status"] == "healthy"


class TestTasksEndpoint:
    """Tests for GET /tasks endpoint."""
    
    def test_tasks_returns_200(self, client):
        """Tasks endpoint should return 200."""
        response = client.get("/tasks")
        assert response.status_code == 200
    
    def test_tasks_response_structure(self, client):
        """Tasks response should have expected fields."""
        response = client.get("/tasks")
        data = response.json()
        
        assert "tasks" in data
        assert "count" in data
        assert isinstance(data["tasks"], list)
    
    def test_tasks_count_matches(self, client):
        """Count should match number of tasks."""
        response = client.get("/tasks")
        data = response.json()
        
        assert data["count"] == len(data["tasks"])
    
    def test_tasks_has_12_endpoints(self, client):
        """Should have exactly 12 Tox21 endpoints."""
        response = client.get("/tasks")
        data = response.json()
        
        assert data["count"] == 12
    
    def test_tasks_includes_expected_names(self, client):
        """Should include expected Tox21 task names."""
        response = client.get("/tasks")
        data = response.json()
        
        expected = ["NR-AR", "NR-AhR", "SR-MMP", "SR-p53"]
        for task in expected:
            assert task in data["tasks"]


class TestPredictEndpoint:
    """Tests for POST /predict endpoint."""
    
    def test_predict_returns_200(self, client, valid_predict_payload):
        """Predict endpoint should return 200 for valid SMILES."""
        response = client.post("/predict", json=valid_predict_payload)
        assert response.status_code == 200
    
    def test_predict_response_structure(self, client, valid_predict_payload):
        """Predict response should have expected fields."""
        response = client.post("/predict", json=valid_predict_payload)
        data = response.json()
        
        assert "smiles" in data
        assert "is_valid" in data
        assert "predictions" in data
        assert "latency_ms" in data
    
    def test_predict_valid_smiles(self, client, valid_predict_payload):
        """Valid SMILES should return predictions."""
        response = client.post("/predict", json=valid_predict_payload)
        data = response.json()
        
        assert data["is_valid"] is True
        assert data["predictions"] is not None
        assert len(data["predictions"]) == 12
    
    def test_predict_invalid_smiles(self, client, invalid_predict_payload):
        """Invalid SMILES should return is_valid=False."""
        response = client.post("/predict", json=invalid_predict_payload)
        data = response.json()
        
        assert response.status_code == 200  # Still 200, not 4xx
        assert data["is_valid"] is False
        assert data["error"] is not None
    
    def test_predict_returns_probabilities(self, client, valid_predict_payload):
        """Predictions should be probabilities between 0 and 1."""
        response = client.post("/predict", json=valid_predict_payload)
        data = response.json()
        
        for pred in data["predictions"]:
            assert 0 <= pred["probability"] <= 1
    
    def test_predict_includes_task_names(self, client, valid_predict_payload):
        """Each prediction should include task name."""
        response = client.post("/predict", json=valid_predict_payload)
        data = response.json()
        
        for pred in data["predictions"]:
            assert "task" in pred
            assert "probability" in pred
            assert "is_toxic" in pred
    
    def test_predict_is_toxic_threshold(self, client, valid_predict_payload):
        """is_toxic should be True if probability > 0.5."""
        response = client.post("/predict", json=valid_predict_payload)
        data = response.json()
        
        for pred in data["predictions"]:
            expected = pred["probability"] > 0.5
            assert pred["is_toxic"] == expected
    
    def test_predict_latency_recorded(self, client, valid_predict_payload):
        """Latency should be recorded and positive."""
        response = client.post("/predict", json=valid_predict_payload)
        data = response.json()
        
        assert data["latency_ms"] > 0
    
    def test_predict_complex_molecule(self, client, complex_molecule_payload):
        """Should handle complex molecules like paracetamol."""
        response = client.post("/predict", json=complex_molecule_payload)
        data = response.json()
        
        assert response.status_code == 200
        assert data["is_valid"] is True
        assert len(data["predictions"]) == 12


class TestPredictEdgeCases:
    """Edge case tests for /predict endpoint."""
    
    def test_empty_smiles(self, client):
        """Empty SMILES should be handled gracefully."""
        response = client.post("/predict", json={"smiles": ""})
        data = response.json()
        
        # Should return 200 with is_valid=False
        assert response.status_code == 200
        assert data["is_valid"] is False
    
    def test_missing_smiles_field(self, client):
        """Missing SMILES field should return 422."""
        response = client.post("/predict", json={})
        assert response.status_code == 422  # Validation error
    
    def test_single_atom(self, client):
        """Single atom should work."""
        response = client.post("/predict", json={"smiles": "C"})
        data = response.json()
        
        assert data["is_valid"] is True

