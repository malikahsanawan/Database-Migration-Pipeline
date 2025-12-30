#!/usr/bin/env python3
"""
Database Migration Pipeline Orchestrator
Coordinates the complete migration process: Schema → Data → Validation → Cutover
"""

import sys
import os
import logging
from datetime import datetime
from pathlib import Path

# Add src to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from schema_migration import SchemaMigration
from data_migration import DataMigration
from validation import Validation
from cutover import Cutover

# Setup logging
log_dir = Path(__file__).parent.parent / "logs"
log_dir.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_dir / f"orchestrator_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


class MigrationOrchestrator:
    """Orchestrates the complete database migration pipeline"""
    
    def __init__(self):
        self.schema_migration = SchemaMigration()
        self.data_migration = DataMigration()
        self.validation = Validation()
        self.cutover = Cutover()
        
    def run(self):
        """Execute the complete migration pipeline"""
        logger.info("=" * 80)
        logger.info("Starting Database Migration Pipeline")
        logger.info("=" * 80)
        
        try:
            # Step 1: Schema Migration
            logger.info("\n[STEP 1/4] Schema Migration")
            logger.info("-" * 80)
            if not self.schema_migration.migrate():
                logger.error("Schema migration failed. Aborting pipeline.")
                return False
            logger.info("✓ Schema migration completed successfully")
            
            # Step 2: Data Migration
            logger.info("\n[STEP 2/4] Data Migration")
            logger.info("-" * 80)
            if not self.data_migration.migrate():
                logger.error("Data migration failed. Aborting pipeline.")
                return False
            logger.info("✓ Data migration completed successfully")
            
            # Step 3: Validation
            logger.info("\n[STEP 3/4] Validation")
            logger.info("-" * 80)
            if not self.validation.validate():
                logger.error("Validation failed. Aborting pipeline.")
                return False
            logger.info("✓ Validation completed successfully")
            
            # Step 4: Cutover
            logger.info("\n[STEP 4/4] Cutover")
            logger.info("-" * 80)
            if not self.cutover.execute():
                logger.error("Cutover failed.")
                return False
            logger.info("✓ Cutover completed successfully")
            
            logger.info("\n" + "=" * 80)
            logger.info("Migration Pipeline Completed Successfully!")
            logger.info("=" * 80)
            return True
            
        except Exception as e:
            logger.error(f"Pipeline execution failed: {str(e)}", exc_info=True)
            return False


def main():
    """Main entry point"""
    orchestrator = MigrationOrchestrator()
    success = orchestrator.run()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()

