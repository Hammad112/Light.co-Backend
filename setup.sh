#!/bin/bash
# Quick setup script for LIGHT Health Backend

set -e

echo "================================"
echo "LIGHT Health Backend Setup"
echo "================================"
echo ""

# Check Python version
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
REQUIRED_VERSION="3.12"

if [[ "$PYTHON_VERSION" < "$REQUIRED_VERSION" ]]; then
    echo "❌ Python 3.12+ required (found: $PYTHON_VERSION)"
    exit 1
fi
echo "✅ Python $PYTHON_VERSION detected"

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
else
    echo "✅ Virtual environment already exists"
fi

# Activate venv
echo "🔄 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Check for .env file
if [ ! -f ".env" ]; then
    echo "⚠️  .env file not found. Creating from template..."
    cp .env.example .env
    echo "📝 Edit .env with your credentials:"
    echo "   - ANTHROPIC_API_KEY"
    echo "   - SHOPIFY_STORE_DOMAIN, SHOPIFY_ACCESS_TOKEN, SHOPIFY_DEFAULT_BLOG_ID"
    echo "   - DATABASE_URL (PostgreSQL)"
    echo "   - API_SECRET_KEY"
    echo ""
    echo "❌ Setup paused. Please configure .env and run again."
    exit 1
fi

echo "✅ .env file found"

# Check database connection
echo ""
echo "🔍 Checking PostgreSQL connection..."
if python3 -c "from app.database import get_settings; from sqlalchemy import create_engine; s = get_settings(); e = create_engine(s.database_url.replace('asyncpg', 'psycopg2')); e.connect(); print('OK')" 2>/dev/null; then
    echo "✅ Database connection OK"
else
    echo "⚠️  Could not connect to database. Check DATABASE_URL in .env"
    exit 1
fi

# Initialize database
echo ""
echo "🗄️  Initializing database..."
python3 -m alembic upgrade head

# Seed data
echo ""
echo "🌱 Seeding initial data..."
python3 scripts/seed.py

echo ""
echo "================================"
echo "✅ Setup Complete!"
echo "================================"
echo ""
echo "Next steps:"
echo "1. Activate virtual environment:"
echo "   source venv/bin/activate"
echo ""
echo "2. Start the server:"
echo "   uvicorn app.main:app --reload --port 3001"
echo ""
echo "3. Access documentation:"
echo "   http://localhost:3001/docs"
echo ""
