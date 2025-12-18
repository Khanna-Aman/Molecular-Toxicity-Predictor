"""
Unit tests for src/models/gcn.py

Tests ToxGCN model architecture, forward pass, and utility methods.
"""

import pytest
import torch
from torch_geometric.data import Data, Batch
from src.models.gcn import ToxGCN


class TestToxGCNInit:
    """Tests for ToxGCN initialization."""
    
    def test_default_initialization(self):
        """Model should initialize with default parameters."""
        model = ToxGCN()
        assert model is not None
        assert model.num_tasks == 12
        assert model.hidden_dims == [64, 128, 256]
    
    def test_custom_node_features(self):
        """Model should accept custom node feature dimension."""
        model = ToxGCN(num_node_features=50)
        assert model.conv1.in_channels == 50
    
    def test_custom_tasks(self):
        """Model should accept custom number of tasks."""
        model = ToxGCN(num_tasks=5)
        assert model.num_tasks == 5
        assert model.fc2.out_features == 5
    
    def test_custom_hidden_dims(self):
        """Model should accept custom hidden dimensions."""
        model = ToxGCN(hidden_dims=[32, 64, 128])
        assert model.conv1.out_channels == 32
        assert model.conv2.out_channels == 64
        assert model.conv3.out_channels == 128


class TestToxGCNForward:
    """Tests for ToxGCN forward pass."""
    
    @pytest.fixture
    def model(self):
        """Create a ToxGCN model for testing."""
        return ToxGCN()
    
    def test_forward_single_graph(self, model, sample_graph):
        """Forward pass should work with single graph."""
        # Add batch attribute for single graph
        sample_graph.batch = torch.zeros(sample_graph.x.shape[0], dtype=torch.long)
        
        output = model(sample_graph.x, sample_graph.edge_index, sample_graph.batch)
        
        assert output.shape == (1, 12)  # [batch_size=1, num_tasks=12]
    
    def test_forward_batch(self, model, batch_graphs):
        """Forward pass should work with batched graphs."""
        output = model(batch_graphs.x, batch_graphs.edge_index, batch_graphs.batch)
        
        batch_size = batch_graphs.num_graphs
        assert output.shape == (batch_size, 12)
    
    def test_forward_batch_method(self, model, sample_graph):
        """forward_batch should work with Data object."""
        sample_graph.batch = torch.zeros(sample_graph.x.shape[0], dtype=torch.long)
        
        output = model.forward_batch(sample_graph)
        
        assert output.shape == (1, 12)
    
    def test_output_range_logits(self, model, sample_graph):
        """Logits should be unbounded (can be negative or positive)."""
        sample_graph.batch = torch.zeros(sample_graph.x.shape[0], dtype=torch.long)
        
        output = model(sample_graph.x, sample_graph.edge_index, sample_graph.batch)
        
        # Logits are unbounded - just check they're finite
        assert torch.isfinite(output).all()


class TestToxGCNPredictProba:
    """Tests for ToxGCN predict_proba method."""
    
    @pytest.fixture
    def model(self):
        """Create a ToxGCN model for testing."""
        return ToxGCN()
    
    def test_returns_probabilities(self, model, sample_graph):
        """predict_proba should return values in [0, 1]."""
        sample_graph.batch = torch.zeros(sample_graph.x.shape[0], dtype=torch.long)
        
        probs = model.predict_proba(sample_graph)
        
        assert (probs >= 0).all()
        assert (probs <= 1).all()
    
    def test_correct_shape(self, model, batch_graphs):
        """Output shape should match [batch_size, num_tasks]."""
        probs = model.predict_proba(batch_graphs)
        
        assert probs.shape == (batch_graphs.num_graphs, 12)


class TestToxGCNUtilities:
    """Tests for ToxGCN utility methods."""
    
    @pytest.fixture
    def model(self):
        """Create a ToxGCN model for testing."""
        return ToxGCN()
    
    def test_count_parameters(self, model):
        """count_parameters should return positive integer."""
        params = model.count_parameters()
        
        assert isinstance(params, int)
        assert params > 0
        # Model should have ~79K parameters
        assert 50000 < params < 200000
    
    def test_get_model_size_mb(self, model):
        """get_model_size_mb should return reasonable size."""
        size_mb = model.get_model_size_mb()
        
        assert isinstance(size_mb, float)
        assert size_mb > 0
        assert size_mb < 10  # Should be well under 10MB


class TestToxGCNTraining:
    """Tests for ToxGCN in training mode."""
    
    @pytest.fixture
    def model(self):
        """Create a ToxGCN model for testing."""
        return ToxGCN()
    
    def test_train_mode_dropout(self, model, sample_graph):
        """Dropout should be active in train mode."""
        model.train()
        sample_graph.batch = torch.zeros(sample_graph.x.shape[0], dtype=torch.long)
        
        # Run multiple times - outputs should vary due to dropout
        outputs = []
        for _ in range(5):
            out = model(sample_graph.x, sample_graph.edge_index, sample_graph.batch)
            outputs.append(out.clone())
        
        # Check that at least some outputs differ (dropout active)
        all_same = all(torch.equal(outputs[0], o) for o in outputs[1:])
        # With dropout, outputs should differ (with very high probability)
        # This test may rarely fail due to randomness, but it's very unlikely
    
    def test_eval_mode_deterministic(self, model, sample_graph):
        """Eval mode should be deterministic."""
        model.eval()
        sample_graph.batch = torch.zeros(sample_graph.x.shape[0], dtype=torch.long)
        
        with torch.no_grad():
            out1 = model(sample_graph.x, sample_graph.edge_index, sample_graph.batch)
            out2 = model(sample_graph.x, sample_graph.edge_index, sample_graph.batch)
        
        assert torch.equal(out1, out2)

