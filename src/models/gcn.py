"""
Graph Convolutional Network for Molecular Toxicity Prediction.

Architecture: 3-layer GCN with global mean pooling and MLP classifier.
Designed for multi-label classification on 12 Tox21 endpoints.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch_geometric.nn import GCNConv, global_mean_pool, BatchNorm


class ToxGCN(nn.Module):
    """
    GCN model for multi-task toxicity prediction.
    
    Architecture:
        Input → GCNConv(64) → GCNConv(128) → GCNConv(256) → 
        GlobalMeanPool → MLP(128) → Output(12)
    
    Features:
        - 3 GCN layers with increasing dimensions
        - BatchNorm after each GCN layer
        - Dropout with progressive rates (0.1, 0.2, 0.3, 0.4)
        - Global mean pooling for graph-level representation
        - MLP head for 12-task classification
    
    Args:
        num_node_features: Dimension of input node features (default: 39)
        num_tasks: Number of output tasks (default: 12)
        hidden_dims: Hidden layer dimensions (default: [64, 128, 256])
        dropout_rates: Dropout rates for each layer (default: [0.1, 0.2, 0.3, 0.4])
    """
    
    def __init__(
        self,
        num_node_features: int = 39,
        num_tasks: int = 12,
        hidden_dims: list = None,
        dropout_rates: list = None,
    ):
        super().__init__()
        
        # Default configurations
        if hidden_dims is None:
            hidden_dims = [64, 128, 256]
        if dropout_rates is None:
            dropout_rates = [0.1, 0.2, 0.3, 0.4]
        
        self.num_tasks = num_tasks
        self.hidden_dims = hidden_dims
        
        # GCN Layer 1: input → 64
        self.conv1 = GCNConv(num_node_features, hidden_dims[0])
        self.bn1 = BatchNorm(hidden_dims[0])
        self.dropout1 = nn.Dropout(dropout_rates[0])
        
        # GCN Layer 2: 64 → 128
        self.conv2 = GCNConv(hidden_dims[0], hidden_dims[1])
        self.bn2 = BatchNorm(hidden_dims[1])
        self.dropout2 = nn.Dropout(dropout_rates[1])
        
        # GCN Layer 3: 128 → 256
        self.conv3 = GCNConv(hidden_dims[1], hidden_dims[2])
        self.bn3 = BatchNorm(hidden_dims[2])
        self.dropout3 = nn.Dropout(dropout_rates[2])
        
        # Classification Head: 256 → 128 → 12
        self.fc1 = nn.Linear(hidden_dims[2], 128)
        self.fc_dropout = nn.Dropout(dropout_rates[3])
        self.fc2 = nn.Linear(128, num_tasks)
    
    def forward(self, x, edge_index, batch):
        """
        Forward pass.
        
        Args:
            x: Node features [num_nodes, num_node_features]
            edge_index: Graph connectivity [2, num_edges]
            batch: Batch assignment for nodes [num_nodes]
            
        Returns:
            logits: Raw predictions [batch_size, num_tasks]
        """
        # GCN layers with activation, normalization, dropout
        x = self.conv1(x, edge_index)
        x = F.relu(x)
        x = self.bn1(x)
        x = self.dropout1(x)
        
        x = self.conv2(x, edge_index)
        x = F.relu(x)
        x = self.bn2(x)
        x = self.dropout2(x)
        
        x = self.conv3(x, edge_index)
        x = F.relu(x)
        x = self.bn3(x)
        x = self.dropout3(x)
        
        # Global mean pooling: [num_nodes, 256] → [batch_size, 256]
        x = global_mean_pool(x, batch)
        
        # Classification head
        x = self.fc1(x)
        x = F.relu(x)
        x = self.fc_dropout(x)
        logits = self.fc2(x)
        
        return logits
    
    def forward_batch(self, data):
        """
        Convenience method for PyG Data/Batch objects.
        
        Args:
            data: PyG Data or Batch object
            
        Returns:
            logits: Raw predictions [batch_size, num_tasks]
        """
        return self.forward(data.x, data.edge_index, data.batch)
    
    def predict_proba(self, data):
        """
        Get probability predictions using sigmoid.
        
        Args:
            data: PyG Data or Batch object
            
        Returns:
            probs: Probability predictions [batch_size, num_tasks]
        """
        logits = self.forward_batch(data)
        return torch.sigmoid(logits)
    
    def count_parameters(self):
        """Count total trainable parameters."""
        return sum(p.numel() for p in self.parameters() if p.requires_grad)
    
    def get_model_size_mb(self):
        """Get model size in megabytes."""
        param_size = sum(p.nelement() * p.element_size() for p in self.parameters())
        buffer_size = sum(b.nelement() * b.element_size() for b in self.buffers())
        return (param_size + buffer_size) / (1024 * 1024)

