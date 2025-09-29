# Particle Detector

A Python tool for detecting, measuring, and analyzing particles in microscopy images. This tool can differentiate particles from noise based on brightness, size, and shape characteristics.

## Features

- Detect particles as small as 0.01μm (depending on image resolution)
- Measure particle size and location
- Filter out noise based on brightness, size, and shape
- Generate size distribution histograms
- Create detailed reports with particle statistics
- Interactive parameter calibration

## Project Structure

```
particle-detector/
├── data/                  # Data directory
│   ├── raw/               # Raw input images
│   └── processed/         # Processed images
├── docs/                  # Documentation
├── env/                   # Virtual environment
├── results/               # Output results
├── scripts/               # Executable scripts
│   ├── calibrate.py       # Parameter calibration tool
│   ├── detect_single.py   # Process a single image
│   └── process_images.py  # Process multiple images
├── src/                   # Source code
│   └── detector/          # Core detection module
│       ├── __init__.py
│       ├── core.py        # Core detection algorithms
│       └── visualization.py # Visualization and reporting
├── tests/                 # Unit tests
├── environment.yml        # Conda environment file
├── requirements.txt       # Python dependencies
├── setup.py               # Package setup file
└── setup.sh               # Environment setup script
```

## Installation

### Option 1: Using Conda (Recommended)

```bash
# Clone the repository
git clone https://github.com/yourusername/particle-detector.git
cd particle-detector

# Run the setup script
./setup.sh

# Activate the environment
conda activate particle-detector
```

### Option 2: Using Virtualenv

```bash
# Clone the repository
git clone https://github.com/yourusername/particle-detector.git
cd particle-detector

# Run the setup script
./setup.sh

# Activate the environment
source env/particle-detector/bin/activate
```

## Usage

### 1. Calibrate Detection Parameters

Before processing your images, it's recommended to calibrate the detection parameters using a representative image:

```bash
# Using the script directly
./scripts/calibrate.py path/to/image.png --output_dir results/calibration

# Or using the installed command
particle-calibrate path/to/image.png --output_dir results/calibration
```

This will open an interactive window where you can adjust:
- Brightness threshold: Minimum brightness to consider a pixel part of a particle
- Min size: Minimum particle size in pixels
- Max size: Maximum particle size in pixels
- Min circularity: Minimum circularity (0-1) to filter out non-circular objects

### 2. Process a Single Image

```bash
# Using the script directly
./scripts/detect_single.py path/to/image.png --output_dir results/single --show

# Or using the installed command
particle-detect path/to/image.png --output_dir results/single --show
```

Optional arguments:
- `--min_brightness`: Brightness threshold (default: 180)
- `--min_size`: Minimum particle size in pixels (default: 5)
- `--max_size`: Maximum particle size in pixels (default: 500)
- `--min_circularity`: Minimum circularity (default: 0.5)
- `--show`: Display the visualization

### 3. Process Multiple Images

```bash
# Using the script directly
./scripts/process_images.py data/raw --output_dir results

# Or using the installed command
particle-batch data/raw --output_dir results
```

Optional arguments:
- `--min_brightness`: Brightness threshold (default: 180)
- `--min_size`: Minimum particle size in pixels (default: 5)
- `--max_size`: Maximum particle size in pixels (default: 500)
- `--min_circularity`: Minimum circularity (default: 0.5)

## Output

The tool generates:
- Visualizations of detected particles
- CSV files with particle measurements
- Size distribution histograms
- HTML report with summary statistics

## Calibration Tips

For optimal particle detection:
1. Start with a representative image
2. Adjust brightness threshold to separate particles from background
3. Set min/max size to filter out noise and large artifacts
4. Use circularity to differentiate between particles and non-circular objects

## License

This project is licensed under the MIT License - see the LICENSE file for details.