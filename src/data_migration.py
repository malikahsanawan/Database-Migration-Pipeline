#!/usr/bin/env python3
"""
Data Migration Module
Migrates data from source database to target database
"""

import sys
import logging
import yaml
from pathlib import Path
from typing import List, Dict, Any
from tqdm import tqdm

# Database connectors
try:
    import psycopg2
    from psycopg2.extras import execute_batch
    POSTGRES_AVAILABLE = True
except ImportError:
    POSTGRES_AVAILABLE = False

try:
    import pymysql
    MYSQL_AVAILABLE = True
except ImportError:
    MYSQL_AVAILABLE = False

logger = logging.getLogger(__name__)


class DatabaseConnection:
    """Database connection wrapper"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.conn = None
        self.cursor = None
        
    def connect(self):
        """Establish database connection"""
        db_type = self.config['type'].lower()
        
        if db_type == 'postgresql':
            if not POSTGRES_AVAILABLE:
                raise ImportError("psycopg2 not installed. Install with: pip install psycopg2-binary")
            
            self.conn = psycopg2.connect(
                host=self.config['host'],
                port=self.config['port'],
                database=self.config['database'],
                user=self.config['username'],
                password=self.config['password']
            )
            self.cursor = self.conn.cursor()
            
        elif db_type == 'mysql':
            if not MYSQL_AVAILABLE:
                raise ImportError("PyMySQL not installed. Install with: pip install PyMySQL")
            
            self.conn = pymysql.connect(
                host=self.config['host'],
                port=self.config['port'],
                database=self.config['database'],
                user=self.config['username'],
                password=self.config['password'],
                charset='utf8mb4'
            )
            self.cursor = self.conn.cursor()
            
        else:
            raise ValueError(f"Unsupported database type: {db_type}")
        
        logger.info(f"Connected to {db_type} database: {self.config['database']}")
        
    def close(self):
        """Close database connection"""
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()
    
    def get_tables(self) -> List[str]:
        """Get list of tables in the database"""
        db_type = self.config['type'].lower()
        
        if db_type == 'postgresql':
            query = """
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_type = 'BASE TABLE'
                ORDER BY table_name
            """
        elif db_type == 'mysql':
            query = """
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = %s
                AND table_type = 'BASE TABLE'
            """
            self.cursor.execute(query, (self.config['database'],))
            return [row[0] for row in self.cursor.fetchall()]
        
        self.cursor.execute(query)
        return [row[0] for row in self.cursor.fetchall()]
    
    def get_table_columns(self, table_name: str) -> List[str]:
        """Get column names for a table"""
        db_type = self.config['type'].lower()
        
        if db_type == 'postgresql':
            query = """
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_schema = 'public' 
                AND table_name = %s
                ORDER BY ordinal_position
            """
        elif db_type == 'mysql':
            query = """
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_schema = %s 
                AND table_name = %s
                ORDER BY ordinal_position
            """
            self.cursor.execute(query, (self.config['database'], table_name))
            return [row[0] for row in self.cursor.fetchall()]
        
        self.cursor.execute(query, (table_name,))
        return [row[0] for row in self.cursor.fetchall()]
    
    def get_row_count(self, table_name: str) -> int:
        """Get number of rows in a table"""
        query = f"SELECT COUNT(*) FROM {self._quote_identifier(table_name)}"
        self.cursor.execute(query)
        return self.cursor.fetchone()[0]
    
    def fetch_batch(self, table_name: str, columns: List[str], offset: int, limit: int):
        """Fetch a batch of rows from a table"""
        db_type = self.config['type'].lower()
        cols = ', '.join([self._quote_identifier(col) for col in columns])
        
        if db_type == 'mysql':
            # MySQL uses LIMIT offset, limit
            query = f"SELECT {cols} FROM {self._quote_identifier(table_name)} LIMIT %s, %s"
            self.cursor.execute(query, (offset, limit))
        else:
            # PostgreSQL uses LIMIT limit OFFSET offset
            query = f"SELECT {cols} FROM {self._quote_identifier(table_name)} LIMIT %s OFFSET %s"
            self.cursor.execute(query, (limit, offset))
        
        return self.cursor.fetchall()
    
    def insert_batch(self, table_name: str, columns: List[str], rows: List[tuple]):
        """Insert a batch of rows into a table"""
        if not rows:
            return
        
        db_type = self.config['type'].lower()
        cols = ', '.join([self._quote_identifier(col) for col in columns])
        placeholders = ', '.join(['%s'] * len(columns))
        query = f"INSERT INTO {self._quote_identifier(table_name)} ({cols}) VALUES ({placeholders})"
        
        if db_type == 'postgresql' and POSTGRES_AVAILABLE:
            execute_batch(self.cursor, query, rows)
        else:
            self.cursor.executemany(query, rows)
        
        self.conn.commit()
    
    def truncate_table(self, table_name: str):
        """Truncate a table (for testing/reset)"""
        query = f"TRUNCATE TABLE {self._quote_identifier(table_name)}"
        self.cursor.execute(query)
        self.conn.commit()
    
    def _quote_identifier(self, identifier: str) -> str:
        """Quote database identifier"""
        db_type = self.config['type'].lower()
        if db_type == 'postgresql':
            return f'"{identifier}"'
        elif db_type == 'mysql':
            return f'`{identifier}`'
        return identifier


class DataMigration:
    """Handles data migration from source to target database"""
    
    def __init__(self, config_path=None):
        if config_path is None:
            config_path = Path(__file__).parent.parent / "config" / "database.yml"
        
        self.config_path = Path(config_path)
        self.config = self._load_config()
        self.batch_size = self.config.get('migration', {}).get('batch_size', 1000)
        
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
    
    def migrate(self):
        """Execute data migration"""
        logger.info("Starting data migration...")
        
        source_conn = None
        target_conn = None
        
        try:
            # Connect to databases
            source_conn = DatabaseConnection(self.config['source'])
            target_conn = DatabaseConnection(self.config['target'])
            
            source_conn.connect()
            target_conn.connect()
            
            # Get list of tables
            tables = source_conn.get_tables()
            
            if not tables:
                logger.warning("No tables found in source database")
                return True
            
            logger.info(f"Found {len(tables)} tables to migrate")
            
            # Migrate each table
            for table in tables:
                if not self._migrate_table(source_conn, target_conn, table):
                    logger.error(f"Failed to migrate table: {table}")
                    return False
            
            logger.info("Data migration completed successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error during data migration: {str(e)}", exc_info=True)
            return False
        finally:
            if source_conn:
                source_conn.close()
            if target_conn:
                target_conn.close()
    
    def _migrate_table(self, source_conn: DatabaseConnection, target_conn: DatabaseConnection, table_name: str):
        """Migrate a single table"""
        logger.info(f"Migrating table: {table_name}")
        
        try:
            # Get columns
            columns = source_conn.get_table_columns(table_name)
            if not columns:
                logger.warning(f"No columns found for table: {table_name}")
                return True
            
            # Get row count
            total_rows = source_conn.get_row_count(table_name)
            logger.info(f"  Total rows: {total_rows}")
            
            if total_rows == 0:
                logger.info(f"  Table {table_name} is empty, skipping")
                return True
            
            # Clear target table (optional - comment out if you want to append)
            try:
                target_conn.truncate_table(table_name)
            except Exception as e:
                logger.warning(f"  Could not truncate target table (may not exist yet): {str(e)}")
            
            # Migrate data in batches
            offset = 0
            migrated_rows = 0
            
            with tqdm(total=total_rows, desc=f"  Migrating {table_name}", unit="rows") as pbar:
                while offset < total_rows:
                    # Fetch batch from source
                    rows = source_conn.fetch_batch(table_name, columns, offset, self.batch_size)
                    
                    if not rows:
                        break
                    
                    # Insert batch into target
                    target_conn.insert_batch(table_name, columns, rows)
                    
                    migrated_rows += len(rows)
                    offset += self.batch_size
                    pbar.update(len(rows))
            
            logger.info(f"  ✓ Migrated {migrated_rows} rows from {table_name}")
            return True
            
        except Exception as e:
            logger.error(f"  Error migrating table {table_name}: {str(e)}")
            return False


def main():
    """Main entry point for standalone execution"""
    import logging
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    
    migration = DataMigration()
    success = migration.migrate()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()

