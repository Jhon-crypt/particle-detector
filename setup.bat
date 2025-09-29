@echo off
echo Setting up Particle Detector environment for Windows...

REM Check if conda is available
where conda >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    echo Creating conda environment...
    conda env create -f environment.yml
    echo.
    echo To activate the environment, run: conda activate particle-detector
) else (
    echo Conda not found. Using virtualenv instead...
    
    REM Check if Python is installed
    where python >nul 2>nul
    if %ERRORLEVEL% NEQ 0 (
        echo Python is not installed or not in PATH. Please install Python and try again.
        exit /b 1
    )
    
    REM Create virtual environment
    echo Creating virtual environment...
    python -m venv env\particle-detector
    
    REM Activate virtual environment and install dependencies
    echo Installing dependencies...
    call env\particle-detector\Scripts\activate.bat
    pip install -r requirements.txt
    
    REM Install package in development mode
    pip install -e .
    
    echo.
    echo Virtual environment created at env\particle-detector
    echo To activate the environment, run: env\particle-detector\Scripts\activate.bat
)

REM Create data directories if they don't exist
if not exist data\raw mkdir data\raw
if not exist data\processed mkdir data\processed
if not exist results mkdir results

echo.
echo Setup complete!
echo.
