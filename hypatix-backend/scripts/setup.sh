#!/bin/bash

echo "🚀 Setting up Hypatix.AI Backend..."

# Create environment file
if [ ! -f .env ]; then
    cp .env.example .env
    echo "✅ Created .env file from template"
fi

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt

# Create shared module
touch shared/__init__.py

# Create service directories and __init__.py files
for service in gateway auth ai-core analytics notifications files; do
    mkdir -p services/$service
    touch services/$service/__init__.py
done

# Create test directory
mkdir -p tests
touch tests/__init__.py

# Create storage directory for files service
mkdir -p storage

echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. Update .env with your configuration"
echo "2. Start services: docker-compose up -d"
echo "3. Access API docs: http://localhost:8000/docs"
