# Quick Start Guide

This guide will help you get the Database Migration Pipeline running quickly.

## Option 1: Using Docker (Recommended for Testing)

### Step 1: Install Docker and Docker Compose

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install docker.io docker-compose
sudo systemctl start docker
sudo systemctl enable docker
```

**macOS:**
```bash
brew install docker docker-compose
```

**Or download from:** https://www.docker.com/products/docker-desktop

### Step 2: Start the Databases

```bash
docker-compose up -d
```

This will start:
- PostgreSQL source database (port 5433)
- PostgreSQL target database (port 5434)
- MySQL source database (port 3307)
- MySQL target database (port 3308)

### Step 3: Configure the Pipeline

The configuration file is already set up for Docker. If you need to modify it:

```bash
cp config/database.example.yml config/database.yml
# Edit config/database.yml if needed
```

### Step 4: Seed Sample Data (Optional)

```bash
# First, create the schema in source database
docker-compose exec postgres-source psql -U postgres -d source_db -c "CREATE TABLE IF NOT EXISTS users (id SERIAL PRIMARY KEY, username VARCHAR(100), email VARCHAR(255));"

# Then seed data
bash scripts/seed_sample_data.sh
```

### Step 5: Run the Migration

```bash
# Install Python dependencies
pip install -r requirements.txt

# Run the complete pipeline
python src/orchestrator.py
```

## Option 2: Using Local Databases

### Step 1: Install Dependencies

```bash
# Install Python dependencies
pip install -r requirements.txt

# Or use the setup script
bash scripts/setup.sh
```

### Step 2: Configure Databases

Edit `config/database.yml` with your database credentials:

```yaml
source:
  host: localhost
  port: 5432
  database: your_source_db
  username: your_user
  password: your_password
  type: postgresql

target:
  host: localhost
  port: 5432
  database: your_target_db
  username: your_user
  password: your_password
  type: postgresql
```

### Step 3: Create Source Database Schema

Create your source database and tables. The migration will copy the schema to target.

### Step 4: Run Migration

```bash
python src/orchestrator.py
```

## Testing the Setup

Run the test script to verify everything is configured correctly:

```bash
python test_setup.py
```

## Common Issues

### Issue: "Configuration file not found"
**Solution:** Copy the example config:
```bash
cp config/database.example.yml config/database.yml
```

### Issue: "Connection refused"
**Solution:** 
- Check if database is running: `docker ps` or `systemctl status postgresql`
- Verify credentials in `config/database.yml`
- Check firewall settings

### Issue: "Flyway not found"
**Solution:** 
- Install Flyway CLI, or
- Use Docker (the script will automatically use Docker Flyway container)

### Issue: "Module not found"
**Solution:** Install dependencies:
```bash
pip install -r requirements.txt
```

## Next Steps

1. Review the migration SQL files in `migrations/flyway/`
2. Add your own migration files following the naming convention: `V{number}__{description}.sql`
3. Customize validation rules in `src/validation.py`
4. Review cutover process in `src/cutover.py`

## Getting Help

- Check logs in the `logs/` directory
- Review error messages in console output
- Verify configuration files are correct
- Ensure databases are accessible

