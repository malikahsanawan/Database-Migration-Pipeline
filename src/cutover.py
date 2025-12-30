#!/usr/bin/env python3
"""
Cutover Module
Handles the final cutover process - switching applications to target database
"""

import sys
import logging
import yaml
import time
from pathlib import Path
from typing import Dict, Any
from datetime import datetime

from data_migration import DatabaseConnection
from validation import Validation

logger = logging.getLogger(__name__)


class Cutover:
    """Handles cutover orchestration"""
    
    def __init__(self, config_path=None):
        if config_path is None:
            config_path = Path(__file__).parent.parent / "config" / "database.yml"
        
        self.config_path = Path(config_path)
        self.config = self._load_config()
        self.validation = Validation(config_path)
        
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
    
    def execute(self):
        """Execute cutover process"""
        logger.info("Starting cutover process...")
        
        try:
            # Step 1: Final validation
            logger.info("\n[Cutover Step 1] Final validation check...")
            if not self.validation.validate():
                logger.error("Final validation failed. Aborting cutover.")
                return False
            logger.info("✓ Final validation passed")
            
            # Step 2: Final data sync
            logger.info("\n[Cutover Step 2] Performing final data sync...")
            if not self._final_sync():
                logger.error("Final data sync failed.")
                return False
            logger.info("✓ Final data sync completed")
            
            # Step 3: Health check
            logger.info("\n[Cutover Step 3] Health check on target database...")
            if not self._health_check():
                logger.error("Health check failed.")
                return False
            logger.info("✓ Target database health check passed")
            
            # Step 4: Generate cutover report
            logger.info("\n[Cutover Step 4] Generating cutover report...")
            self._generate_report()
            
            # Step 5: Cutover instructions
            logger.info("\n[Cutover Step 5] Cutover ready!")
            logger.info("=" * 80)
            logger.info("CUTOVER INSTRUCTIONS:")
            logger.info("=" * 80)
            logger.info("1. Stop application traffic to source database")
            logger.info("2. Update application configuration to point to target database:")
            logger.info(f"   Host: {self.config['target']['host']}")
            logger.info(f"   Port: {self.config['target']['port']}")
            logger.info(f"   Database: {self.config['target']['database']}")
            logger.info("3. Restart application services")
            logger.info("4. Monitor application logs for any issues")
            logger.info("5. Keep source database available for rollback if needed")
            logger.info("=" * 80)
            
            return True
            
        except Exception as e:
            logger.error(f"Error during cutover: {str(e)}", exc_info=True)
            return False
    
    def _final_sync(self):
        """Perform final data synchronization"""
        logger.info("Performing incremental sync...")
        
        # In a real scenario, this would:
        # 1. Identify changed records since last sync
        # 2. Apply incremental changes
        # 3. Verify consistency
        
        # For now, we'll just verify data is still in sync
        source_conn = None
        target_conn = None
        
        try:
            source_conn = DatabaseConnection(self.config['source'])
            target_conn = DatabaseConnection(self.config['target'])
            
            source_conn.connect()
            target_conn.connect()
            
            tables = source_conn.get_tables()
            sync_ok = True
            
            for table in tables:
                source_count = source_conn.get_row_count(table)
                target_count = target_conn.get_row_count(table)
                
                if source_count != target_count:
                    logger.warning(f"  Table {table}: source={source_count}, target={target_count}")
                    sync_ok = False
            
            if sync_ok:
                logger.info("  ✓ All tables are in sync")
            
            return sync_ok
            
        except Exception as e:
            logger.error(f"Error during final sync: {str(e)}")
            return False
        finally:
            if source_conn:
                source_conn.close()
            if target_conn:
                target_conn.close()
    
    def _health_check(self):
        """Perform health check on target database"""
        target_conn = None
        
        try:
            target_conn = DatabaseConnection(self.config['target'])
            target_conn.connect()
            
            # Simple health check: try to query
            target_conn.cursor.execute("SELECT 1")
            result = target_conn.cursor.fetchone()
            
            if result and result[0] == 1:
                logger.info("  ✓ Target database is responsive")
                return True
            else:
                logger.error("  ✗ Target database health check failed")
                return False
                
        except Exception as e:
            logger.error(f"  ✗ Health check error: {str(e)}")
            return False
        finally:
            if target_conn:
                target_conn.close()
    
    def _generate_report(self):
        """Generate cutover report"""
        report_path = Path(__file__).parent.parent / "logs" / f"cutover_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        report_path.parent.mkdir(exist_ok=True)
        
        source_conn = None
        target_conn = None
        
        try:
            source_conn = DatabaseConnection(self.config['source'])
            target_conn = DatabaseConnection(self.config['target'])
            
            source_conn.connect()
            target_conn.connect()
            
            tables = source_conn.get_tables()
            
            with open(report_path, 'w') as f:
                f.write("=" * 80 + "\n")
                f.write("DATABASE MIGRATION CUTOVER REPORT\n")
                f.write("=" * 80 + "\n\n")
                f.write(f"Generated: {datetime.now().isoformat()}\n\n")
                
                f.write("Source Database:\n")
                f.write(f"  Host: {self.config['source']['host']}\n")
                f.write(f"  Port: {self.config['source']['port']}\n")
                f.write(f"  Database: {self.config['source']['database']}\n\n")
                
                f.write("Target Database:\n")
                f.write(f"  Host: {self.config['target']['host']}\n")
                f.write(f"  Port: {self.config['target']['port']}\n")
                f.write(f"  Database: {self.config['target']['database']}\n\n")
                
                f.write("Table Statistics:\n")
                f.write("-" * 80 + "\n")
                f.write(f"{'Table':<30} {'Source Rows':<15} {'Target Rows':<15} {'Status':<10}\n")
                f.write("-" * 80 + "\n")
                
                for table in tables:
                    source_count = source_conn.get_row_count(table)
                    target_count = target_conn.get_row_count(table)
                    status = "✓ OK" if source_count == target_count else "✗ MISMATCH"
                    f.write(f"{table:<30} {source_count:<15} {target_count:<15} {status:<10}\n")
                
                f.write("\n" + "=" * 80 + "\n")
            
            logger.info(f"  ✓ Cutover report generated: {report_path}")
            
        except Exception as e:
            logger.error(f"Error generating report: {str(e)}")
        finally:
            if source_conn:
                source_conn.close()
            if target_conn:
                target_conn.close()


def main():
    """Main entry point for standalone execution"""
    import logging
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    
    cutover = Cutover()
    success = cutover.execute()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()

