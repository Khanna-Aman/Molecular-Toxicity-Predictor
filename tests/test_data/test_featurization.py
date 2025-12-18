"""
Unit tests for src/data/featurization.py

Tests graph conversion, atom features, bond features, and batch processing.
"""

import pytest
import torch
from torch_geometric.data import Data
from src.data.featurization import (
    one_hot_encode,
    get_atom_features,
    get_bond_features,
    molecule_to_graph,
    batch_convert_smiles,
    ATOM_FEATURE_DIM,
    BOND_FEATURE_DIM,
)
from rdkit import Chem


class TestOneHotEncode:
    """Tests for one_hot_encode function."""
    
    def test_encodes_first_choice(self):
        """First choice should be [1, 0, 0, ...]."""
        result = one_hot_encode("A", ["A", "B", "C"])
        assert result == [1, 0, 0]
    
    def test_encodes_middle_choice(self):
        """Middle choice should have 1 in correct position."""
        result = one_hot_encode("B", ["A", "B", "C"])
        assert result == [0, 1, 0]
    
    def test_unknown_uses_last(self):
        """Unknown value should use last position."""
        result = one_hot_encode("X", ["A", "B", "Unknown"])
        assert result == [0, 0, 1]
    
    def test_returns_correct_length(self):
        """Should return list of correct length."""
        choices = ["A", "B", "C", "D", "E"]
        result = one_hot_encode("C", choices)
        assert len(result) == len(choices)


class TestGetAtomFeatures:
    """Tests for get_atom_features function."""
    
    def test_returns_correct_dimension(self):
        """Atom features should have expected dimension."""
        mol = Chem.MolFromSmiles("CCO")
        for atom in mol.GetAtoms():
            features = get_atom_features(atom)
            assert len(features) == ATOM_FEATURE_DIM
    
    def test_carbon_features(self):
        """Carbon atom should have correct one-hot encoding."""
        mol = Chem.MolFromSmiles("C")
        atom = mol.GetAtomWithIdx(0)
        features = get_atom_features(atom)
        # First 15 are atom type - Carbon is index 0
        assert features[0] == 1  # Carbon
    
    def test_oxygen_features(self):
        """Oxygen atom should have correct one-hot encoding."""
        mol = Chem.MolFromSmiles("O")
        atom = mol.GetAtomWithIdx(0)
        features = get_atom_features(atom)
        # Oxygen is index 2 in ATOM_TYPES
        assert features[2] == 1  # Oxygen
    
    def test_aromatic_detection(self):
        """Aromatic atoms should be detected."""
        mol = Chem.MolFromSmiles("c1ccccc1")  # Benzene
        atom = mol.GetAtomWithIdx(0)
        features = get_atom_features(atom)
        # Aromaticity is at index 15+7+1+5 = 28
        assert features[28] == 1.0  # Aromatic


class TestGetBondFeatures:
    """Tests for get_bond_features function."""
    
    def test_returns_correct_dimension(self):
        """Bond features should have expected dimension."""
        mol = Chem.MolFromSmiles("CCO")
        for bond in mol.GetBonds():
            features = get_bond_features(bond)
            assert len(features) == BOND_FEATURE_DIM
    
    def test_single_bond(self):
        """Single bond should have correct encoding."""
        mol = Chem.MolFromSmiles("CC")
        bond = mol.GetBondWithIdx(0)
        features = get_bond_features(bond)
        # Single bond is index 0
        assert features[0] == 1
    
    def test_double_bond(self):
        """Double bond should have correct encoding."""
        mol = Chem.MolFromSmiles("C=C")
        bond = mol.GetBondWithIdx(0)
        features = get_bond_features(bond)
        # Double bond is index 1
        assert features[1] == 1


class TestMoleculeToGraph:
    """Tests for molecule_to_graph function."""
    
    def test_returns_data_object(self, valid_smiles):
        """Should return PyG Data object for valid SMILES."""
        for smiles in valid_smiles:
            result = molecule_to_graph(smiles)
            assert isinstance(result, Data)
    
    def test_invalid_returns_none(self):
        """Should return None for invalid SMILES."""
        # Only truly invalid SMILES that RDKit rejects
        invalid = ["not_a_smiles", "XYZ123", "C(C(C"]
        for smiles in invalid:
            result = molecule_to_graph(smiles)
            assert result is None, f"Expected None for '{smiles}', got {result}"
    
    def test_node_features_shape(self, sample_graph, expected_atom_feature_dim):
        """Node features should have correct shape."""
        assert sample_graph.x.shape[1] == expected_atom_feature_dim
    
    def test_edge_index_shape(self, sample_graph):
        """Edge index should have shape [2, num_edges]."""
        assert sample_graph.edge_index.shape[0] == 2
    
    def test_edge_attr_shape(self, sample_graph, expected_bond_feature_dim):
        """Edge attributes should have correct feature dimension."""
        if sample_graph.edge_attr.shape[0] > 0:
            assert sample_graph.edge_attr.shape[1] == expected_bond_feature_dim
    
    def test_stores_smiles(self, sample_graph):
        """Should store original SMILES in data object."""
        assert hasattr(sample_graph, 'smiles')
        assert sample_graph.smiles == "CCO"
    
    def test_with_labels(self):
        """Should attach labels if provided."""
        y = torch.tensor([1.0, 0.0, 1.0])
        result = molecule_to_graph("CCO", y=y)
        assert torch.equal(result.y, y)
    
    def test_single_atom_molecule(self):
        """Single atom molecule should have no edges."""
        result = molecule_to_graph("C")  # Methane
        assert result.edge_index.shape[1] == 0


class TestBatchConvertSmiles:
    """Tests for batch_convert_smiles function."""
    
    def test_converts_valid_smiles(self, valid_smiles):
        """Should convert valid SMILES to graphs."""
        graphs, failed = batch_convert_smiles(valid_smiles, show_progress=False)
        assert len(graphs) == len(valid_smiles)
        assert len(failed) == 0
    
    def test_collects_failed_smiles(self):
        """Should collect failed SMILES in separate list."""
        mixed = ["CCO", "invalid", "c1ccccc1", "xyz"]
        graphs, failed = batch_convert_smiles(mixed, show_progress=False)
        assert len(graphs) == 2
        assert len(failed) == 2
        assert "invalid" in failed
        assert "xyz" in failed

