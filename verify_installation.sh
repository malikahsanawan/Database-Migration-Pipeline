#!/bin/bash
# Verification script for Database Migration Pipeline installation

set -e

echo "=========================================="
echo "Database Migration Pipeline - Verification"
echo "=========================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

PASSED=0
FAILED=0

check() {
    local result=$?
    if [ $result -eq 0 ]; then
        echo -e "${GREEN}✓${NC} $1"
        PASSED=$((PASSED + 1))
        return 0
    else
        echo -e "${RED}✗${NC} $1"
        FAILED=$((FAILED + 1))
        return 1
    fi
}

# Check Python
echo "Checking Python installation..."
python3 --version > /dev/null 2>&1
check "Python 3 is installed"

# Check required Python packages
echo ""
echo "Checking Python dependencies..."
python3 -c "import yaml" > /dev/null 2>&1
check "PyYAML installed"

python3 -c "import psycopg2" > /dev/null 2>&1
check "psycopg2-binary installed"

python3 -c "import pymysql" > /dev/null 2>&1
check "PyMySQL installed"

python3 -c "import tqdm" > /dev/null 2>&1
check "tqdm installed"

# Check project structure
echo ""
echo "Checking project structure..."
[ -d "src" ] && [ -f "src/orchestrator.py" ]
check "Source directory exists"

[ -d "config" ] && [ -f "config/database.example.yml" ]
check "Config directory exists"

[ -d "migrations/flyway" ] && [ -f "migrations/flyway/V1__Initial_schema.sql" ]
check "Migrations directory exists"

[ -d "scripts" ] && [ -f "scripts/setup.sh" ]
check "Scripts directory exists"

[ -f "requirements.txt" ]
check "Requirements file exists"

[ -f "README.md" ]
check "README exists"

# Check configuration
echo ""
echo "Checking configuration..."
if [ -f "config/database.yml" ]; then
    python3 -c "import yaml; yaml.safe_load(open('config/database.yml'))" > /dev/null 2>&1
    check "database.yml is valid YAML"
else
    echo -e "${YELLOW}⚠${NC} database.yml not found (create from database.example.yml)"
fi

# Check Docker (optional)
echo ""
echo "Checking Docker (optional)..."
if command -v docker > /dev/null 2>&1; then
    docker --version > /dev/null 2>&1
    check "Docker is installed"
    
    if command -v docker-compose > /dev/null 2>&1; then
        docker-compose --version > /dev/null 2>&1
        check "Docker Compose is installed"
    else
        echo -e "${YELLOW}⚠${NC} Docker Compose not found (optional)"
    fi
else
    echo -e "${YELLOW}⚠${NC} Docker not installed (optional)"
fi

# Check Flyway (optional)
echo ""
echo "Checking Flyway (optional)..."
if command -v flyway > /dev/null 2>&1; then
    flyway -v > /dev/null 2>&1
    check "Flyway CLI is installed"
else
    echo -e "${YELLOW}⚠${NC} Flyway CLI not found (will use Docker if available)"
fi

# Test imports
echo ""
echo "Testing Python module imports..."
python3 test_setup.py > /dev/null 2>&1
check "All Python modules can be imported"

# Summary
echo ""
echo "=========================================="
echo "Verification Summary"
echo "=========================================="
echo -e "Passed: ${GREEN}${PASSED}${NC}"
if [ $FAILED -gt 0 ]; then
    echo -e "Failed: ${RED}${FAILED}${NC}"
    echo ""
    echo "Please fix the failed checks above."
    exit 1
else
    echo -e "Failed: ${RED}${FAILED}${NC}"
    echo ""
    echo -e "${GREEN}All checks passed!${NC}"
    echo ""
    echo "Next steps:"
    echo "1. Configure config/database.yml with your database credentials"
    echo "2. Run: python src/orchestrator.py"
    exit 0
fi

