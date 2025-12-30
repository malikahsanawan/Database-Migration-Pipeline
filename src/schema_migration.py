#!/usr/bin/env python3
"""
Schema Migration Module
Uses Flyway to migrate database schema from source to target
"""

import os
import sys
import subprocess
import logging
import yaml
from pathlib import Path

logger = logging.getLogger(__name__)


class SchemaMigration:
    """Handles schema migration using Flyway"""
    
    def __init__(self, config_path=None):
        if config_path is None:
            config_path = Path(__file__).parent.parent / "config" / "database.yml"
        
        self.config_path = Path(config_path)
        self.config = self._load_config()
        self.migrations_dir = Path(__file__).parent.parent / "migrations" / "flyway"
        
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
    
    def _get_flyway_command(self, command='migrate'):
        """Build Flyway command"""
        target = self.config['target']
        
        # Determine JDBC URL based on database type
        if target['type'] == 'postgresql':
            jdbc_url = f"jdbc:postgresql://{target['host']}:{target['port']}/{target['database']}"
            driver = "org.postgresql.Driver"
        elif target['type'] == 'mysql':
            jdbc_url = f"jdbc:mysql://{target['host']}:{target['port']}/{target['database']}"
            driver = "com.mysql.cj.jdbc.Driver"
        else:
            raise ValueError(f"Unsupported database type: {target['type']}")
        
        flyway_cmd = [
            'flyway',
            f'-url={jdbc_url}',
            f'-user={target["username"]}',
            f'-password={target["password"]}',
            f'-locations=filesystem:{self.migrations_dir}',
            f'-driver={driver}',
            '-baselineOnMigrate=true',
            '-validateOnMigrate=true',
            command
        ]
        
        return flyway_cmd
    
    def migrate(self):
        """Execute schema migration using Flyway"""
        logger.info("Starting schema migration...")
        
        # Check if migrations directory exists
        if not self.migrations_dir.exists():
            logger.error(f"Migrations directory not found: {self.migrations_dir}")
            return False
        
        # Check if Flyway is available
        try:
            result = subprocess.run(['flyway', '-v'], 
                                  capture_output=True, 
                                  text=True, 
                                  timeout=10)
            if result.returncode != 0:
                logger.warning("Flyway CLI not found. Attempting to use Docker...")
                return self._migrate_with_docker()
        except (FileNotFoundError, subprocess.TimeoutExpired):
            logger.info("Flyway CLI not found. Using Docker method...")
            return self._migrate_with_docker()
        
        # Execute Flyway migration
        try:
            logger.info("Running Flyway migration...")
            cmd = self._get_flyway_command('migrate')
            logger.debug(f"Executing: {' '.join(cmd)}")
            
            result = subprocess.run(cmd, 
                                  capture_output=True, 
                                  text=True, 
                                  timeout=300)
            
            if result.returncode == 0:
                logger.info("Schema migration completed successfully")
                if result.stdout:
                    logger.debug(result.stdout)
                return True
            else:
                logger.error(f"Schema migration failed: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            logger.error("Schema migration timed out")
            return False
        except Exception as e:
            logger.error(f"Error during schema migration: {str(e)}")
            return False
    
    def _migrate_with_docker(self):
        """Execute migration using Docker Flyway container"""
        logger.info("Using Docker Flyway container...")
        
        target = self.config['target']
        migrations_abs = self.migrations_dir.absolute()
        
        # Build Docker command
        if target['type'] == 'postgresql':
            jdbc_url = f"jdbc:postgresql://{target['host']}:{target['port']}/{target['database']}"
        elif target['type'] == 'mysql':
            jdbc_url = f"jdbc:mysql://{target['host']}:{target['port']}/{target['database']}"
        else:
            logger.error(f"Unsupported database type: {target['type']}")
            return False
        
        docker_cmd = [
            'docker', 'run', '--rm',
            '-v', f'{migrations_abs}:/flyway/sql',
            'flyway/flyway:9.22.0',
            f'-url={jdbc_url}',
            f'-user={target["username"]}',
            f'-password={target["password"]}',
            '-locations=filesystem:/flyway/sql',
            '-baselineOnMigrate=true',
            '-validateOnMigrate=true',
            'migrate'
        ]
        
        try:
            logger.info("Running Flyway via Docker...")
            result = subprocess.run(docker_cmd, 
                                  capture_output=True, 
                                  text=True, 
                                  timeout=300)
            
            if result.returncode == 0:
                logger.info("Schema migration completed successfully")
                if result.stdout:
                    logger.info(result.stdout)
                return True
            else:
                logger.error(f"Schema migration failed: {result.stderr}")
                if result.stdout:
                    logger.error(result.stdout)
                return False
                
        except subprocess.TimeoutExpired:
            logger.error("Schema migration timed out")
            return False
        except Exception as e:
            logger.error(f"Error during schema migration: {str(e)}")
            return False
    
    def info(self):
        """Get migration info"""
        try:
            cmd = self._get_flyway_command('info')
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            logger.info(result.stdout)
            return result.returncode == 0
        except Exception as e:
            logger.error(f"Error getting migration info: {str(e)}")
            return False


def main():
    """Main entry point for standalone execution"""
    import logging
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    
    migration = SchemaMigration()
    success = migration.migrate()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()

