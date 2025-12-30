#!/usr/bin/env python3
"""
Quick setup test script
Tests that all modules can be imported and basic configuration works
"""

import sys
from pathlib import Path

def test_imports():
    """Test that all modules can be imported"""
    print("Testing imports...")
    
    try:
        sys.path.insert(0, str(Path(__file__).parent / "src"))
        from schema_migration import SchemaMigration
        from data_migration import DataMigration
        from validation import Validation
        from cutover import Cutover
        from orchestrator import MigrationOrchestrator
        print("✓ All modules imported successfully")
        return True
    except Exception as e:
        print(f"✗ Import failed: {str(e)}")
        return False

def test_config():
    """Test configuration loading"""
    print("\nTesting configuration...")
    
    try:
        config_path = Path(__file__).parent / "config" / "database.yml"
        if not config_path.exists():
            print("⚠ Configuration file not found (this is OK if using Docker)")
            return True
        
        import yaml
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        
        if 'source' in config and 'target' in config:
            print("✓ Configuration file is valid")
            return True
        else:
            print("✗ Configuration file missing required sections")
            return False
    except Exception as e:
        print(f"✗ Configuration test failed: {str(e)}")
        return False

def test_dependencies():
    """Test that required dependencies are installed"""
    print("\nTesting dependencies...")
    
    dependencies = {
        'yaml': 'pyyaml',
        'psycopg2': 'psycopg2-binary',
        'pymysql': 'PyMySQL',
        'tqdm': 'tqdm'
    }
    
    all_ok = True
    for module, package in dependencies.items():
        try:
            __import__(module)
            print(f"✓ {package} installed")
        except ImportError:
            print(f"✗ {package} not installed")
            all_ok = False
    
    return all_ok

def main():
    """Run all tests"""
    print("=" * 60)
    print("Database Migration Pipeline - Setup Test")
    print("=" * 60)
    
    results = []
    results.append(("Imports", test_imports()))
    results.append(("Configuration", test_config()))
    results.append(("Dependencies", test_dependencies()))
    
    print("\n" + "=" * 60)
    print("Test Results:")
    print("=" * 60)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{name}: {status}")
    
    all_passed = all(result for _, result in results)
    
    if all_passed:
        print("\n✓ All tests passed!")
        return 0
    else:
        print("\n✗ Some tests failed. Please check the output above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())

