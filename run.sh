#!/bin/bash
# Setup script for DocuAuto

echo "🚀 Setting up DocuAuto..."

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Initialize database
echo "🗄️  Initializing database..."
python setup.py

# Run application
echo "▶️  Starting DocuAuto..."
streamlit run app/dashboard.py

