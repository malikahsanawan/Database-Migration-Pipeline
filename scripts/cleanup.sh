#!/bin/bash
# Cleanup script for Database Migration Pipeline

set -e

echo "=========================================="
echo "Database Migration Pipeline Cleanup"
echo "=========================================="

# Stop Docker containers if running
if command -v docker-compose &> /dev/null; then
    echo "Stopping Docker containers..."
    docker-compose down 2>/dev/null || true
fi

# Remove Python cache
echo "Cleaning Python cache..."
find . -type d -name "__pycache__" -exec rm -r {} + 2>/dev/null || true
find . -type f -name "*.pyc" -delete 2>/dev/null || true

# Remove virtual environment (optional - uncomment if desired)
# echo "Removing virtual environment..."
# rm -rf venv

echo ""
echo "=========================================="
echo "Cleanup completed!"
echo "=========================================="

