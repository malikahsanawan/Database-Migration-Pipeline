#!/usr/bin/env python3
"""
Validation Module
Validates data integrity and consistency after migration
"""

import sys
import logging
import yaml
from pathlib import Path
from typing import List, Dict, Any

from data_migration import DatabaseConnection

logger = logging.getLogger(__name__)


class Validation:
    """Validates migrated data"""
    
    def __init__(self, config_path=None):
        if config_path is None:
            config_path = Path(__file__).parent.parent / "config" / "database.yml"
        
        self.config_path = Path(config_path)
        self.config = self._load_config()
        self.validation_config = self.config.get('validation', {})
        self.sample_size = self.validation_config.get('sample_size', 100)
        
    def _load_config(self):
        """Load database configuration"""
        try:
            with open(self.config_path, 'r') as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            logger.error(f"Configuration file not found: {self.config_path}")
            logger.info("Please copy config/database.example.yml to config/database.yml and configure it")
            sys.exit(1)
        except Exception as e:
            logger.error(f"Error loading configuration: {str(e)}")
            sys.exit(1)
    
    def validate(self):
        """Execute validation checks"""
        logger.info("Starting validation...")
        
        source_conn = None
        target_conn = None
        
        try:
            # Connect to databases
            source_conn = DatabaseConnection(self.config['source'])
            target_conn = DatabaseConnection(self.config['target'])
            
            source_conn.connect()
            target_conn.connect()
            
            # Get list of tables
            source_tables = source_conn.get_tables()
            target_tables = target_conn.get_tables()
            
            # Check if all tables exist
            missing_tables = set(source_tables) - set(target_tables)
            if missing_tables:
                logger.error(f"Missing tables in target: {missing_tables}")
                return False
            
            logger.info(f"Validating {len(source_tables)} tables...")
            
            all_valid = True
            
            # Validate each table
            for table in source_tables:
                if not self._validate_table(source_conn, target_conn, table):
                    all_valid = False
            
            if all_valid:
                logger.info("✓ All validation checks passed")
            else:
                logger.error("✗ Some validation checks failed")
            
            return all_valid
            
        except Exception as e:
            logger.error(f"Error during validation: {str(e)}", exc_info=True)
            return False
        finally:
            if source_conn:
                source_conn.close()
            if target_conn:
                target_conn.close()
    
    def _validate_table(self, source_conn: DatabaseConnection, target_conn: DatabaseConnection, table_name: str):
        """Validate a single table"""
        logger.info(f"Validating table: {table_name}")
        
        try:
            # Check row counts
            source_count = source_conn.get_row_count(table_name)
            target_count = target_conn.get_row_count(table_name)
            
            logger.info(f"  Source rows: {source_count}, Target rows: {target_count}")
            
            if source_count != target_count:
                logger.error(f"  ✗ Row count mismatch: source={source_count}, target={target_count}")
                return False
            
            if source_count == 0:
                logger.info(f"  ✓ Table is empty (no data to validate)")
                return True
            
            # Check columns match
            source_columns = source_conn.get_table_columns(table_name)
            target_columns = target_conn.get_table_columns(table_name)
            
            if set(source_columns) != set(target_columns):
                logger.error(f"  ✗ Column mismatch: source={source_columns}, target={target_columns}")
                return False
            
            # Sample data validation
            if not self._validate_sample_data(source_conn, target_conn, table_name, source_columns):
                return False
            
            logger.info(f"  ✓ Table {table_name} validation passed")
            return True
            
        except Exception as e:
            logger.error(f"  Error validating table {table_name}: {str(e)}")
            return False
    
    def _validate_sample_data(self, source_conn: DatabaseConnection, target_conn: DatabaseConnection, 
                             table_name: str, columns: List[str]):
        """Validate sample data matches"""
        try:
            # Fetch sample from source
            sample_size = min(self.sample_size, source_conn.get_row_count(table_name))
            if sample_size == 0:
                return True
            
            source_rows = source_conn.fetch_batch(table_name, columns, 0, sample_size)
            
            # Fetch corresponding rows from target
            target_rows = target_conn.fetch_batch(table_name, columns, 0, sample_size)
            
            if len(source_rows) != len(target_rows):
                logger.error(f"  ✗ Sample size mismatch")
                return False
            
            # Compare rows
            mismatches = 0
            for i, (source_row, target_row) in enumerate(zip(source_rows, target_rows)):
                if source_row != target_row:
                    mismatches += 1
                    if mismatches <= 3:  # Log first 3 mismatches
                        logger.warning(f"  Row {i} mismatch: source={source_row}, target={target_row}")
            
            if mismatches > 0:
                logger.error(f"  ✗ Found {mismatches} mismatched rows in sample")
                return False
            
            logger.info(f"  ✓ Sample data validation passed ({sample_size} rows checked)")
            return True
            
        except Exception as e:
            logger.error(f"  Error validating sample data: {str(e)}")
            return False
    
    def _validate_foreign_keys(self, source_conn: DatabaseConnection, target_conn: DatabaseConnection):
        """Validate foreign key relationships"""
        if not self.validation_config.get('check_foreign_keys', True):
            return True
        
        logger.info("Validating foreign key relationships...")
        # TODO: Implement foreign key validation
        logger.info("  Foreign key validation skipped (not implemented)")
        return True


def main():
    """Main entry point for standalone execution"""
    import logging
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    
    validation = Validation()
    success = validation.validate()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()

