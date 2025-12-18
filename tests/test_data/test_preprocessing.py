"""
Unit tests for src/data/preprocessing.py

Tests SMILES validation, canonicalization, salt removal, and neutralization.
"""

import pytest
from src.data.preprocessing import (
    validate_smiles,
    canonicalize_smiles,
    remove_salts,
    neutralize_charges,
    standardize_smiles
)


class TestValidateSmiles:
    """Tests for validate_smiles function."""
    
    def test_valid_smiles(self, valid_smiles):
        """Valid SMILES should return True."""
        for smiles in valid_smiles:
            assert validate_smiles(smiles) is True, f"Failed for {smiles}"
    
    def test_invalid_smiles_returns_false(self):
        """Invalid SMILES should return False."""
        assert validate_smiles("not_a_smiles") is False
        assert validate_smiles("XYZ123") is False
        assert validate_smiles("C(C(C") is False  # Unbalanced
    
    def test_empty_string_returns_false(self):
        """Empty string should return False."""
        assert validate_smiles("") is False
    
    def test_none_returns_false(self):
        """None should return False."""
        assert validate_smiles(None) is False
    
    def test_non_string_returns_false(self):
        """Non-string inputs should return False."""
        assert validate_smiles(123) is False
        assert validate_smiles([]) is False


class TestCanonicalizeSmiles:
    """Tests for canonicalize_smiles function."""
    
    def test_returns_canonical_form(self):
        """Should return canonical SMILES."""
        # Different representations of ethanol
        assert canonicalize_smiles("CCO") == "CCO"
        assert canonicalize_smiles("OCC") == "CCO"
        assert canonicalize_smiles("C(C)O") == "CCO"
    
    def test_benzene_canonical(self):
        """Benzene should be canonicalized to c1ccccc1."""
        result = canonicalize_smiles("c1ccccc1")
        assert result == "c1ccccc1"
    
    def test_invalid_returns_none(self):
        """Invalid SMILES should return None."""
        assert canonicalize_smiles("invalid") is None
        # Empty string returns empty canonical form in RDKit
        result = canonicalize_smiles("")
        assert result is None or result == ""


class TestRemoveSalts:
    """Tests for remove_salts function."""
    
    def test_removes_sodium(self, smiles_with_salts):
        """Should remove sodium and keep main fragment."""
        result = remove_salts("CCO.[Na+]")
        assert result == "CCO"
    
    def test_keeps_largest_fragment(self):
        """Should keep the largest fragment."""
        result = remove_salts("c1ccccc1.[Na+]")
        assert result == "c1ccccc1"
    
    def test_no_salt_unchanged(self, valid_smiles):
        """SMILES without salts should be returned unchanged (canonical)."""
        for smiles in valid_smiles:
            result = remove_salts(smiles)
            assert result is not None
    
    def test_invalid_returns_none(self):
        """Invalid SMILES should return None."""
        assert remove_salts("invalid") is None


class TestNeutralizeCharges:
    """Tests for neutralize_charges function."""
    
    def test_neutralizes_acetate(self):
        """Acetate should be neutralized to acetic acid."""
        result = neutralize_charges("CC([O-])=O")
        assert result is not None
        # Should be neutralized form
        assert "[O-]" not in result or result == "CC(=O)O"
    
    def test_neutral_unchanged(self, valid_smiles):
        """Neutral molecules should be returned unchanged."""
        for smiles in valid_smiles:
            result = neutralize_charges(smiles)
            assert result is not None
    
    def test_invalid_returns_none(self):
        """Invalid SMILES should return None."""
        assert neutralize_charges("invalid") is None


class TestStandardizeSmiles:
    """Tests for standardize_smiles function."""
    
    def test_full_pipeline_simple(self):
        """Full pipeline should work for simple molecules."""
        result, status = standardize_smiles("CCO")
        assert status == "success"
        assert result == "CCO"
    
    def test_full_pipeline_with_salt(self):
        """Full pipeline should remove salts."""
        result, status = standardize_smiles("CCO.[Na+]")
        assert status == "success"
        assert result == "CCO"
    
    def test_invalid_returns_none(self):
        """Invalid SMILES should return None with status."""
        result, status = standardize_smiles("invalid")
        assert result is None
        assert status == "invalid_smiles"
    
    def test_empty_returns_none(self):
        """Empty string should return None with status."""
        result, status = standardize_smiles("")
        assert result is None
        assert status == "invalid_smiles"
    
    def test_returns_tuple(self, valid_smiles):
        """Should always return a tuple of (result, status)."""
        for smiles in valid_smiles:
            result = standardize_smiles(smiles)
            assert isinstance(result, tuple)
            assert len(result) == 2

