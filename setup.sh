#!/bin/bash

# Setup script for Customer Support Analytics Application
# This script automates the setup process

echo " Setting up Customer Support Analytics Application..."
echo ""

# Check Python version
echo " Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Found Python $python_version"
echo ""

# Create virtual environment
echo "🔧 Creating virtual environment..."
python3 -m venv venv
echo " Virtual environment created"
echo ""

# Activate virtual environment
echo "⚡ Activating virtual environment..."
source venv/bin/activate
echo " Virtual environment activated"
echo ""

# Install dependencies
echo " Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt
echo " Dependencies installed"
echo ""

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo " Creating .env file from template..."
    cp .env.example .env
    echo " .env file created"
    echo ""
    echo "  IMPORTANT: Edit .env file and add your Gemini API key!"
    echo "   Get your API key from: https://makersuite.google.com/app/apikey"
else
    echo "  .env file already exists, skipping..."
fi

echo ""
echo " Setup complete!"
echo ""
echo " Next steps:"
echo "   1. Activate the virtual environment:"
echo "      source venv/bin/activate"
echo ""
echo "   2. Edit .env and add your Gemini API key:"
echo "      GEMINI_API_KEY=your_actual_api_key_here"
echo ""
echo "   3. Run the application:"
echo "      streamlit run main.py"
echo ""
echo "Happy analyzing! "
