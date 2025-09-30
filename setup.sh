#!/bin/bash

# Setup script for Geo Agent - Scientific Workflow Agent System
# This script creates a virtual environment and installs dependencies

set -e  # Exit on any error

echo "🚀 Setting up Geo Agent - Scientific Workflow Agent System..."
echo "================================================================"

# Check Python version
python_version=$(python3 --version 2>&1 | grep -oE '[0-9]+\.[0-9]+')
required_version="3.8"
if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "❌ Python 3.8+ is required. Found: Python $python_version"
    exit 1
fi
echo "✅ Python version check passed: Python $python_version"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "📦 Virtual environment already exists"
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip setuptools wheel

# Install dependencies
echo "📚 Installing dependencies..."
pip install -r requirements.txt

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p data logs cache
mkdir -p data/temp

# Create default .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "⚙️  Creating default .env file..."
    cp .env.example .env
    echo "✏️  Please edit .env file with your API keys and database URL"
    echo "    Required: OPENAI_API_KEY, CORE_STACK_API_KEY"
    echo "    Optional: GOOGLE_PLACES_API_KEY, ANTHROPIC_API_KEY"
fi

# Ask about PostgreSQL setup
echo ""
echo "🐘 Database Setup Options:"
echo "  1. PostgreSQL + PostGIS (Recommended for production)"
echo "  2. SQLite (Quick start, limited spatial features)"
echo ""
read -p "Choose option (1/2, default=1): " db_choice
db_choice=${db_choice:-1}

if [ "$db_choice" = "1" ]; then
    if [ -f "./setup_postgresql.sh" ]; then
        echo "🔧 Setting up PostgreSQL with PostGIS..."
        chmod +x setup_postgresql.sh
        ./setup_postgresql.sh
        
        if [ $? -eq 0 ]; then
            echo "✅ PostgreSQL setup completed!"
            echo "💡 Your database is ready for spatial scientific workflows"
        else
            echo "⚠️  PostgreSQL setup had issues. You can run ./setup_postgresql.sh separately"
            echo "    Falling back to SQLite for now."
        fi
    else
        echo "⚠️  setup_postgresql.sh not found. Using SQLite as fallback."
    fi
else
    echo "📝 Using SQLite database"
    echo "⚠️  Note: For production use, PostgreSQL with PostGIS is recommended"
fi

# Run comprehensive validation
echo ""
echo "🔍 Running comprehensive validation..."
python3 validate_setup.py

echo ""
echo "🎉 Setup complete!"
echo "================================================================"
echo ""
echo "📋 Next steps:"
echo ""
echo "1. 🔑 Configure API keys:"
echo "   Edit .env file with your API keys:"
echo "   - OPENAI_API_KEY (required for LLM functionality)"
echo "   - CORE_STACK_API_KEY (required for geospatial data)"
echo "   - GOOGLE_PLACES_API_KEY (optional, for location data)"
echo ""
echo "2. 🚀 Start using the system:"
echo "   source venv/bin/activate"
echo "   python basic_demo.py          # Test basic functionality"
echo "   python full_demo.py           # Full demo with APIs"
echo "   python examples/demo.py       # Interactive examples"
echo ""
echo "3. 📚 Learn more:"
echo "   - Read README.md for detailed documentation"
echo "   - Check examples/ directory for usage patterns"
echo "   - Review TECHNICAL_DOCS.md for architecture details"
echo ""
echo "🆘 Need help? Check the Troubleshooting section in README.md"
echo ""