#!/bin/bash
# Seed sample data into source database for testing

set -e

echo "=========================================="
echo "Seeding Sample Data"
echo "=========================================="

# Check if Docker Compose is available
if ! command -v docker-compose &> /dev/null; then
    echo "Docker Compose not found. Please install Docker Compose."
    exit 1
fi

# Check if containers are running
if ! docker-compose ps | grep -q "Up"; then
    echo "Starting Docker containers..."
    docker-compose up -d
    echo "Waiting for databases to be ready..."
    sleep 10
fi

# Determine database type from config
DB_TYPE=$(grep -A 5 "source:" config/database.yml | grep "type:" | awk '{print $2}' || echo "postgresql")

if [ "$DB_TYPE" = "postgresql" ]; then
    echo "Seeding PostgreSQL source database..."
    
    docker-compose exec -T postgres-source psql -U postgres -d source_db <<EOF
-- Insert sample users
INSERT INTO users (username, email, password_hash) VALUES
('alice', 'alice@example.com', 'hash1'),
('bob', 'bob@example.com', 'hash2'),
('charlie', 'charlie@example.com', 'hash3')
ON CONFLICT DO NOTHING;

-- Insert sample orders
INSERT INTO orders (user_id, order_number, total_amount, status) VALUES
(1, 'ORD-001', 99.99, 'completed'),
(1, 'ORD-002', 149.50, 'pending'),
(2, 'ORD-003', 75.00, 'completed'),
(3, 'ORD-004', 200.00, 'shipped')
ON CONFLICT DO NOTHING;

-- Show counts
SELECT 'Users:' as table_name, COUNT(*) as count FROM users
UNION ALL
SELECT 'Orders:', COUNT(*) FROM orders;
EOF

elif [ "$DB_TYPE" = "mysql" ]; then
    echo "Seeding MySQL source database..."
    
    docker-compose exec -T mysql-source mysql -uroot -proot123 source_db <<EOF
-- Insert sample users
INSERT IGNORE INTO users (username, email, password_hash) VALUES
('alice', 'alice@example.com', 'hash1'),
('bob', 'bob@example.com', 'hash2'),
('charlie', 'charlie@example.com', 'hash3');

-- Insert sample orders
INSERT IGNORE INTO orders (user_id, order_number, total_amount, status) VALUES
(1, 'ORD-001', 99.99, 'completed'),
(1, 'ORD-002', 149.50, 'pending'),
(2, 'ORD-003', 75.00, 'completed'),
(3, 'ORD-004', 200.00, 'shipped');

-- Show counts
SELECT 'Users' as table_name, COUNT(*) as count FROM users
UNION ALL
SELECT 'Orders', COUNT(*) FROM orders;
EOF

else
    echo "Unknown database type: $DB_TYPE"
    exit 1
fi

echo ""
echo "=========================================="
echo "Sample data seeded successfully!"
echo "=========================================="

