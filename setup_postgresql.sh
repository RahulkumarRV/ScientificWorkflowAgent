#!/bin/bash

# PostgreSQL setup script for Scientific Workflow Agent
# This script sets up PostgreSQL with PostGIS extensions

set -e

echo "🐘 Setting up PostgreSQL for Scientific Workflow Agent..."

# Check if PostgreSQL is installed
if ! command -v psql &> /dev/null; then
    echo "❌ PostgreSQL is not installed. Installing..."
    
    # Detect OS and install PostgreSQL
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        if command -v brew &> /dev/null; then
            echo "📦 Installing PostgreSQL via Homebrew..."
            brew install postgresql postgis
            brew services start postgresql
        else
            echo "❌ Homebrew not found. Please install PostgreSQL manually."
            exit 1
        fi
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        # Linux
        echo "📦 Installing PostgreSQL on Linux..."
        sudo apt-get update
        sudo apt-get install -y postgresql postgresql-contrib postgis postgresql-postgis
        sudo systemctl start postgresql
        sudo systemctl enable postgresql
    else
        echo "❌ Unsupported OS. Please install PostgreSQL manually."
        exit 1
    fi
else
    echo "✅ PostgreSQL is already installed"
fi

# Check if PostGIS is available
if ! psql -d postgres -c "SELECT PostGIS_Version();" &> /dev/null; then
    echo "📦 Installing PostGIS extensions..."
    
    if [[ "$OSTYPE" == "darwin"* ]]; then
        brew install postgis
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        sudo apt-get install -y postgis postgresql-postgis
    fi
fi

# Database configuration
DB_NAME="geo_agent_db"
DB_USER="geo_agent"
DB_PASSWORD="geo_agent_pass"

echo "🔧 Setting up database and user..."

# Create database user and database
psql -d postgres -c "CREATE USER $DB_USER WITH PASSWORD '$DB_PASSWORD';" || echo "User already exists"
psql -d postgres -c "CREATE DATABASE $DB_NAME OWNER $DB_USER;" || echo "Database already exists"
psql -d postgres -c "GRANT ALL PRIVILEGES ON DATABASE $DB_NAME TO $DB_USER;"

# Enable PostGIS extensions
echo "🌍 Enabling PostGIS extensions..."
psql -d $DB_NAME -c "CREATE EXTENSION IF NOT EXISTS postgis;"
psql -d $DB_NAME -c "CREATE EXTENSION IF NOT EXISTS postgis_topology;"
psql -d $DB_NAME -c "CREATE EXTENSION IF NOT EXISTS fuzzystrmatch;"
psql -d $DB_NAME -c "CREATE EXTENSION IF NOT EXISTS postgis_tiger_geocoder;"

# Test connection
echo "🧪 Testing database connection..."
if psql -d $DB_NAME -U $DB_USER -c "SELECT version(), PostGIS_Version();" &> /dev/null; then
    echo "✅ Database setup completed successfully!"
    echo ""
    echo "📊 Database Information:"
    echo "  • Database: $DB_NAME"
    echo "  • User: $DB_USER"
    echo "  • Host: localhost"
    echo "  • Port: 5432"
    echo ""
    echo "🔗 Connection URL:"
    echo "  postgresql://$DB_USER:$DB_PASSWORD@localhost:5432/$DB_NAME"
    echo ""
    echo "✏️  Update your .env file with this connection string."
else
    echo "❌ Database connection test failed!"
    exit 1
fi

# Create sample spatial data for testing
echo "🗺️  Creating sample spatial data..."
psql -d $DB_NAME -U $DB_USER << EOF
-- Create a sample spatial table for testing
CREATE TABLE IF NOT EXISTS sample_locations (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100),
    location GEOMETRY(POINT, 4326),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert some sample data (Indian locations)
INSERT INTO sample_locations (name, location) VALUES 
    ('Mumbai', ST_GeomFromText('POINT(72.8777 19.0760)', 4326)),
    ('Delhi', ST_GeomFromText('POINT(77.1025 28.7041)', 4326)),
    ('Bangalore', ST_GeomFromText('POINT(77.5946 12.9716)', 4326)),
    ('Pune', ST_GeomFromText('POINT(73.8567 18.5204)', 4326)),
    ('Chennai', ST_GeomFromText('POINT(80.2707 13.0827)', 4326))
ON CONFLICT DO NOTHING;

-- Test spatial query
SELECT name, ST_AsText(location) as coordinates, 
       ST_Distance(location, ST_GeomFromText('POINT(73.8567 18.5204)', 4326)) as distance_from_pune
FROM sample_locations 
ORDER BY distance_from_pune;
EOF

echo "✅ Sample spatial data created!"

# Performance optimizations
echo "⚡ Applying performance optimizations..."
psql -d $DB_NAME -U $DB_USER << EOF
-- Create spatial indexes
CREATE INDEX IF NOT EXISTS idx_sample_locations_geom ON sample_locations USING GIST (location);

-- Set some performance parameters
ALTER DATABASE $DB_NAME SET shared_preload_libraries = 'postgis';
ALTER DATABASE $DB_NAME SET max_connections = 100;
ALTER DATABASE $DB_NAME SET work_mem = '256MB';
ALTER DATABASE $DB_NAME SET maintenance_work_mem = '512MB';
EOF

echo "🎉 PostgreSQL setup complete!"
echo ""
echo "Next steps:"
echo "1. Update your .env file with the database URL"
echo "2. Run: python -c \"from src.database.manager import DatabaseManager; import asyncio; asyncio.run(DatabaseManager.from_config().initialize_database())\""
echo "3. Start using the Scientific Workflow Agent with PostgreSQL!"

# Show database status
echo ""
echo "📈 Database Status:"
psql -d $DB_NAME -U $DB_USER -c "
SELECT 
    'Database Size' as metric, 
    pg_size_pretty(pg_database_size('$DB_NAME')) as value
UNION ALL 
SELECT 
    'PostGIS Version', 
    PostGIS_Version()
UNION ALL
SELECT 
    'Sample Locations', 
    COUNT(*)::text 
FROM sample_locations;
"