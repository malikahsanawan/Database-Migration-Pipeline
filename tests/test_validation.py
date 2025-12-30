#!/usr/bin/env python3
"""
Tests for validation module
"""

import pytest
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from validation import Validation


def test_validation_config_loading():
    """Test that validation can load configuration"""
    config_path = Path(__file__).parent.parent / "config" / "database.example.yml"
    validation = Validation(config_path=str(config_path))
    assert validation.config is not None
    assert 'source' in validation.config
    assert 'target' in validation.config


def test_validation_initialization():
    """Test validation module initialization"""
    config_path = Path(__file__).parent.parent / "config" / "database.example.yml"
    validation = Validation(config_path=str(config_path))
    assert validation.sample_size > 0
    assert validation.validation_config is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

