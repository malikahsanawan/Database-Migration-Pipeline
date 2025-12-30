# Database Migration Pipeline

A comprehensive database migration pipeline that handles schema migration, data migration, validation, and cutover operations.

## Architecture

```
Source DB → Schema Migration → Data Migration → Validation → Cutover
```

### Components

1. **Schema Migration**: Uses Flyway to manage database schema changes
2. **Data Migration**: Uses AWS DMS patterns for data migration
3. **Validation**: Validates data integrity and consistency
4. **Cutover**: Orchestrates the final switchover to the target database

## Tech Stack

- **Flyway**: Schema migration tool
- **AWS DMS**: Data migration patterns
- **PostgreSQL/MySQL**: Database support
- **Python**: Orchestration and validation scripts
- **Docker**: Containerization for easy deployment

## Prerequisites

- Python 3.8 or higher
- Docker and Docker Compose (optional, for containerized setup)
- PostgreSQL or MySQL installed locally (for testing)
- Flyway CLI (optional, will use Docker if not available)

## Quick Start

### 1. Clone and Setup

```bash
cd folder-22
```

### 2. Install Dependencies

#### Python Dependencies
```bash
pip install -r requirements.txt
```

#### Java/Flyway
Flyway is included via Docker or you can download from https://flywaydb.org/

### 3. Configure Databases

Copy the example configuration:
```bash
cp config/database.example.yml config/database.yml
```

Edit `config/database.yml` with your database credentials:
```yaml
source:
  host: localhost
  port: 5432
  database: source_db
  username: postgres
  password: your_password
  type: postgresql  # or mysql

target:
  host: localhost
  port: 5432
  database: target_db
  username: postgres
  password: your_password
  type: postgresql  # or mysql
```

### 4. Verify Installation

Run the verification script to ensure everything is set up correctly:
```bash
bash verify_installation.sh
```

### 5. Run Migration Pipeline

#### Option A: Using Docker (Recommended)
```bash
docker-compose up -d
docker-compose exec migration python src/orchestrator.py
```

#### Option B: Local Execution
```bash
# Step 1: Schema Migration
python src/schema_migration.py

# Step 2: Data Migration
python src/data_migration.py

# Step 3: Validation
python src/validation.py

# Step 4: Cutover
python src/cutover.py
```

#### Option C: Run Complete Pipeline
```bash
python src/orchestrator.py
```

## Project Structure

```
folder-22/
├── README.md                 # This file
├── requirements.txt          # Python dependencies
├── docker-compose.yml        # Docker setup
├── Dockerfile               # Migration container
├── config/
│   ├── database.example.yml # Example database config
│   ├── database.yml         # Your database config (create from example)
│   └── flyway.conf          # Flyway configuration
├── src/
│   ├── orchestrator.py      # Main orchestration script
│   ├── schema_migration.py  # Schema migration using Flyway
│   ├── data_migration.py    # Data migration logic
│   ├── validation.py        # Data validation
│   └── cutover.py           # Cutover orchestration
├── migrations/
│   └── flyway/
│       └── V1__Initial_schema.sql  # Flyway migration scripts
├── scripts/
│   ├── setup.sh             # Setup script
│   └── cleanup.sh           # Cleanup script
└── tests/
    ├── test_validation.py    # Validation tests
    └── test_migration.py    # Migration tests
```

## Detailed Guide for Beginners

### Understanding the Migration Pipeline

#### Step 1: Schema Migration
Schema migration moves your database structure (tables, indexes, constraints) from source to target. This uses Flyway, which tracks migration versions.

**How it works:**
- Flyway reads SQL files from `migrations/flyway/`
- Files are named with version numbers (e.g., `V1__Initial_schema.sql`)
- Flyway applies migrations in order and tracks them in a schema history table

#### Step 2: Data Migration
Data migration copies actual data from source to target database.

**How it works:**
- Connects to both source and target databases
- Reads data in batches to avoid memory issues
- Handles data type conversions if needed
- Preserves referential integrity

#### Step 3: Validation
Validation ensures data was migrated correctly.

**Checks performed:**
- Row counts match between source and target
- Sample data integrity checks
- Foreign key relationships
- Data type consistency

#### Step 4: Cutover
Cutover is the final step where you switch applications to use the target database.

**What happens:**
- Final data sync
- Application configuration update
- Health checks
- Rollback plan activation if needed

### Configuration

#### Database Configuration (`config/database.yml`)

```yaml
source:
  host: your_source_host
  port: 5432
  database: source_db
  username: user
  password: pass
  type: postgresql  # Options: postgresql, mysql

target:
  host: your_target_host
  port: 5432
  database: target_db
  username: user
  password: pass
  type: postgresql
```

#### Flyway Configuration (`config/flyway.conf`)

```properties
flyway.url=jdbc:postgresql://localhost:5432/target_db
flyway.user=postgres
flyway.password=your_password
flyway.locations=filesystem:migrations/flyway
```

### Running Individual Components

#### Schema Migration Only
```bash
python src/schema_migration.py
```

#### Data Migration Only
```bash
python src/data_migration.py
```

#### Validation Only
```bash
python src/validation.py
```

### Testing

Run tests to verify everything works:
```bash
pytest tests/
```

### Troubleshooting

#### Common Issues

1. **Connection refused**
   - Check database is running: `docker ps` or `systemctl status postgresql`
   - Verify credentials in `config/database.yml`

2. **Flyway migration fails**
   - Check SQL syntax in migration files
   - Verify Flyway schema history table exists
   - Check database permissions

3. **Data migration timeout**
   - Increase batch size in `src/data_migration.py`
   - Check network connectivity
   - Verify source database is accessible

### Advanced Usage

#### Custom Migration Scripts

Add your own Flyway migrations:
1. Create file in `migrations/flyway/`
2. Name it `V{version}__{description}.sql`
3. Example: `V2__Add_user_table.sql`

**Note:** SQL syntax differs between PostgreSQL and MySQL:
- PostgreSQL uses `SERIAL` for auto-increment, MySQL uses `AUTO_INCREMENT`
- PostgreSQL uses `CREATE OR REPLACE FUNCTION` for triggers, MySQL uses `ON UPDATE CURRENT_TIMESTAMP`
- See `V1__Initial_schema_mysql.sql` for MySQL-compatible example

#### Parallel Migrations

For large databases, you can run multiple data migration processes:
```bash
python src/data_migration.py --table users --parallel
python src/data_migration.py --table orders --parallel
```

## Docker Setup

### Start Services
```bash
docker-compose up -d
```

### View Logs
```bash
docker-compose logs -f migration
```

### Stop Services
```bash
docker-compose down
```

## Production Considerations

1. **Backup**: Always backup source database before migration
2. **Testing**: Test migration on staging environment first
3. **Monitoring**: Monitor migration progress and database performance
4. **Rollback**: Have a rollback plan ready
5. **Downtime**: Plan for maintenance window during cutover

## Support

For issues or questions:
1. Check logs in `logs/` directory
2. Review error messages in console output
3. Verify configuration files are correct

## License

MIT License

