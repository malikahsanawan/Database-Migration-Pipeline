#!/usr/bin/env python3
"""
Tests for migration modules
"""

import pytest
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from schema_migration import SchemaMigration
from data_migration import DataMigration


def test_schema_migration_config_loading():
    """Test that schema migration can load configuration"""
    config_path = Path(__file__).parent.parent / "config" / "database.example.yml"
    migration = SchemaMigration(config_path=str(config_path))
    assert migration.config is not None
    assert 'target' in migration.config


def test_data_migration_config_loading():
    """Test that data migration can load configuration"""
    config_path = Path(__file__).parent.parent / "config" / "database.example.yml"
    migration = DataMigration(config_path=str(config_path))
    assert migration.config is not None
    assert 'source' in migration.config
    assert 'target' in migration.config
    assert migration.batch_size > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

