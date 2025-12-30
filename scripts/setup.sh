#!/bin/bash
# Setup script for Database Migration Pipeline

set -e

echo "=========================================="
echo "Database Migration Pipeline Setup"
echo "=========================================="

# Check Python version
echo "Checking Python version..."
python3 --version || { echo "Python 3 is required"; exit 1; }

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install Python dependencies
echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create config file if it doesn't exist
if [ ! -f "config/database.yml" ]; then
    echo "Creating database.yml from example..."
    cp config/database.example.yml config/database.yml
    echo "Please edit config/database.yml with your database credentials"
fi

# Create logs directory
mkdir -p logs

# Check Docker (optional)
if command -v docker &> /dev/null; then
    echo "Docker is available"
    if command -v docker-compose &> /dev/null; then
        echo "Docker Compose is available"
    fi
else
    echo "Docker is not installed (optional for containerized deployment)"
fi

# Check Flyway (optional)
if command -v flyway &> /dev/null; then
    echo "Flyway CLI is available"
else
    echo "Flyway CLI not found (will use Docker if available)"
fi

echo ""
echo "=========================================="
echo "Setup completed!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Edit config/database.yml with your database credentials"
echo "2. Add your migration SQL files to migrations/flyway/"
echo "3. Run: python src/orchestrator.py"
echo ""

