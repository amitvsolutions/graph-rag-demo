#!/bin/bash

# Graph RAG Demo - Quick Start Script
# This script sets up and runs the complete demo

set -e  # Exit on error

echo "============================================================"
echo "  Graph RAG System - Quick Start Demo"
echo "============================================================"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if Docker is running
echo "📋 Checking prerequisites..."
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}Error: Docker is not running. Please start Docker first.${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Docker is running${NC}"

# Check if docker-compose is available
if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}Error: docker-compose not found. Please install docker-compose.${NC}"
    exit 1
fi
echo -e "${GREEN}✓ docker-compose is available${NC}"

# Start database containers
echo ""
echo "🐳 Starting database containers (Qdrant & Neo4j)..."
docker-compose up -d

# Wait for services to be ready
echo ""
echo "⏳ Waiting for databases to be ready (30 seconds)..."
sleep 30

# Check if containers are running
if [ "$(docker ps -q -f name=qdrant)" ] && [ "$(docker ps -q -f name=neo4j)" ]; then
    echo -e "${GREEN}✓ Databases are running${NC}"
else
    echo -e "${RED}Error: Database containers failed to start${NC}"
    echo "Run 'docker-compose logs' to see what went wrong"
    exit 1
fi

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo ""
    echo "📝 Creating .env configuration file..."
    cp .env.template .env
    echo -e "${GREEN}✓ .env file created${NC}"
    echo -e "${YELLOW}Note: Edit .env to add your OpenAI API key if you want LLM responses${NC}"
fi

# Install Python dependencies
echo ""
echo "📦 Installing Python dependencies..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

source venv/bin/activate

# Install data-ingestion-pipeline dependencies
echo "Installing data-ingestion-pipeline dependencies..."
cd data-ingestion-pipeline
pip install -q -r requirements.txt
cd ..

# Install query-pipeline dependencies
echo "Installing query-pipeline dependencies..."
cd query-pipeline
pip install -q -r requirements.txt
cd ..

echo -e "${GREEN}✓ Dependencies installed${NC}"

# Ingest sample data
echo ""
echo "📄 Ingesting sample documents..."
cd data-ingestion-pipeline
python ingestion_pipeline.py --directory ../sample_data --role user
cd ..

echo ""
echo -e "${GREEN}✓ Sample data ingested successfully!${NC}"

# Print access information
echo ""
echo "============================================================"
echo "  Setup Complete! 🎉"
echo "============================================================"
echo ""
echo "Database Access:"
echo "  - Qdrant (Vector DB): http://localhost:6333/dashboard"
echo "  - Neo4j Browser: http://localhost:7474"
echo "    Username: neo4j"
echo "    Password: password123"
echo ""
echo "To run queries:"
echo "  1. Interactive mode (recommended for demo):"
echo "     cd query-pipeline"
echo "     source ../venv/bin/activate"
echo "     python query_pipeline.py --interactive"
echo ""
echo "  2. Single query:"
echo "     cd query-pipeline"
echo "     source ../venv/bin/activate"
echo "     python query_pipeline.py --query \"What is AI?\""
echo ""
echo "Sample queries to try:"
echo "  - What companies are working on AI?"
echo "  - Tell me about climate change solutions"
echo "  - Who are the godfathers of AI?"
echo "  - What is space exploration?"
echo "  - How do neural networks work?"
echo ""
echo "To stop databases:"
echo "  docker-compose down"
echo ""
echo "To view this guide again:"
echo "  cat README.md"
echo ""
echo "============================================================"
echo ""

# Ask if user wants to start interactive mode
read -p "Do you want to start the interactive query mode now? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    cd query-pipeline
    source ../venv/bin/activate
    python query_pipeline.py --interactive
fi
