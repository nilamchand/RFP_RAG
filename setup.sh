#!/bin/bash

# Nashville Airport Marriott RFP System - Setup Script

echo "=================================================="
echo "Nashville Airport Marriott RFP System Setup"
echo "=================================================="

# Check Python version
echo -e "\n1. Checking Python version..."
python_version=$(python --version 2>&1 | awk '{print $2}')
echo "   Python version: $python_version"

# Create virtual environment
echo -e "\n2. Creating virtual environment..."
if [ ! -d "venv" ]; then
    python -m venv venv
    echo "   ✓ Virtual environment created"
else
    echo "   ✓ Virtual environment already exists"
fi

# Activate virtual environment
echo -e "\n3. Activating virtual environment..."
source venv/bin/activate
echo "   ✓ Virtual environment activated"

# Install dependencies
echo -e "\n4. Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt
echo "   ✓ Dependencies installed"

# Create .env file
echo -e "\n5. Setting up environment configuration..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "   ✓ Created .env file from template"
else
    echo "   ✓ .env file already exists"
fi

# Check Docker
echo -e "\n6. Checking Docker..."
if command -v docker &> /dev/null; then
    echo "   ✓ Docker is installed"

    # Check if Weaviate is running
    if docker ps | grep -q weaviate; then
        echo "   ✓ Weaviate is already running"
    else
        echo -e "\n   Starting Weaviate..."
        docker run -d \
          -p 8080:8080 \
          -p 50051:50051 \
          --name weaviate \
          -e QUERY_DEFAULTS_LIMIT=25 \
          -e AUTHENTICATION_ANONYMOUS_ACCESS_ENABLED=true \
          -e PERSISTENCE_DATA_PATH='/var/lib/weaviate' \
          -e DEFAULT_VECTORIZER_MODULE='none' \
          -e CLUSTER_HOSTNAME='node1' \
          semitechnologies/weaviate:latest

        echo "   ✓ Weaviate container started"

        # Wait for Weaviate to be ready
        echo "   Waiting for Weaviate to be ready..."
        sleep 5
    fi
else
    echo "   ✗ Docker is not installed"
    echo "   Please install Docker from https://docker.com"
fi

# Check Ollama
echo -e "\n7. Checking Ollama..."
if command -v ollama &> /dev/null; then
    echo "   ✓ Ollama is installed"

    # Check if llama2 model is available
    if ollama list | grep -q llama2; then
        echo "   ✓ llama2 model is available"
    else
        echo "   Pulling llama2 model (this may take a few minutes)..."
        ollama pull llama2
        echo "   ✓ llama2 model downloaded"
    fi
else
    echo "   ✗ Ollama is not installed"
    echo "   Please install Ollama from https://ollama.ai"
fi

# Summary
echo -e "\n=================================================="
echo "Setup Complete!"
echo "=================================================="
echo -e "\nNext steps:"
echo "1. Index documents:"
echo "   python index_documents.py"
echo ""
echo "2. Start the web interface:"
echo "   streamlit run app.py"
echo ""
echo "For more information, see README.md"
