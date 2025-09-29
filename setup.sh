#!/bin/bash

# Create and activate conda environment
if command -v conda &> /dev/null; then
    echo "Creating conda environment..."
    conda env create -f environment.yml
    echo "To activate the environment, run: conda activate particle-detector"
else
    echo "Conda not found. Using virtualenv instead..."
    
    # Check if Python is installed
    if ! command -v python3 &> /dev/null; then
        echo "Python 3 is not installed. Please install Python 3 and try again."
        exit 1
    fi
    
    # Create virtual environment
    python3 -m venv env/particle-detector
    
    # Activate virtual environment
    source env/particle-detector/bin/activate
    
    # Install dependencies
    pip install -r requirements.txt
    
    # Install package in development mode
    pip install -e .
    
    echo "Virtual environment created at env/particle-detector"
    echo "To activate the environment, run: source env/particle-detector/bin/activate"
fi

# Create data directories if they don't exist
mkdir -p data/raw
mkdir -p data/processed
mkdir -p results

echo "Setup complete!"
