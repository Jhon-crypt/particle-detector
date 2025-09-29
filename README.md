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
├── setup.sh               # Environment setup script for macOS/Linux
└── setup.bat              # Environment setup script for Windows
```

## Installation

### macOS / Linux

#### Option 1: Using Conda (Recommended)

```bash
# Clone the repository
git clone https://github.com/yourusername/particle-detector.git
cd particle-detector

# Run the setup script
./setup.sh

# Activate the environment
conda activate particle-detector
```

#### Option 2: Using Virtualenv

```bash
# Clone the repository
git clone https://github.com/yourusername/particle-detector.git
cd particle-detector

# Run the setup script
./setup.sh

# Activate the environment
source env/particle-detector/bin/activate
```

### Windows

#### Option 1: Using Conda (Recommended)

```cmd
# Clone the repository
git clone https://github.com/yourusername/particle-detector.git
cd particle-detector

# Run the setup script
setup.bat

# Activate the environment
conda activate particle-detector
```

#### Option 2: Using Virtualenv

```cmd
# Clone the repository
git clone https://github.com/yourusername/particle-detector.git
cd particle-detector

# Run the setup script
setup.bat

# Activate the environment
env\particle-detector\Scripts\activate.bat
```

#### Windows-Specific Notes

- If you encounter permission issues when running scripts, you may need to adjust PowerShell's execution policy:
  ```powershell
  Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
  ```

- For running Python scripts directly, use:
  ```cmd
  python scripts\calibrate.py path\to\image.png --output_dir results\calibration
  ```

- If you're using Git Bash on Windows, you can use the Unix-style commands with forward slashes.

## Usage

### 1. Calibrate Detection Parameters

Before processing your images, it's recommended to calibrate the detection parameters using a representative image:

```bash
# macOS/Linux
./scripts/calibrate.py path/to/image.png --output_dir results/calibration

# Windows
python scripts\calibrate.py path\to\image.png --output_dir results\calibration
```

This will open an interactive window where you can adjust:
- Min size: Minimum particle size in pixels
- Max size: Maximum particle size in pixels
- Min circularity: Minimum circularity (0-1) to filter out non-circular objects

### 2. Process a Single Image

```bash
# macOS/Linux
./scripts/detect_single.py path/to/image.png --output_dir results/single --show

# Windows
python scripts\detect_single.py path\to\image.png --output_dir results\single --show
```

Optional arguments:
- `--min_size`: Minimum particle size in pixels (default: 5)
- `--max_size`: Maximum particle size in pixels (default: 500)
- `--min_circularity`: Minimum circularity (default: 0.6)
- `--show`: Display the visualization

### 3. Process Multiple Images

```bash
# macOS/Linux
./scripts/process_images.py data/raw --output_dir results

# Windows
python scripts\process_images.py data\raw --output_dir results
```

Optional arguments:
- `--min_size`: Minimum particle size in pixels (default: 5)
- `--max_size`: Maximum particle size in pixels (default: 500)
- `--min_circularity`: Minimum circularity (default: 0.6)

## Output

The tool generates:
- Visualizations of detected particles
- CSV files with particle measurements
- Size distribution histograms
- HTML report with summary statistics

## Calibration Tips

For optimal particle detection:
1. Start with a representative image
2. Adjust min/max size to filter out noise and large artifacts
3. Use circularity to differentiate between particles and non-circular objects
4. Look for small bright spots that represent actual particles
5. Use the color-coded visualization to identify different particle size categories:
   - Green: Small particles (<20px)
   - Orange: Medium particles (20-100px)
   - Red: Large particles (>100px)

## Troubleshooting

### Common Issues

1. **OpenCV Installation Problems**:
   - Windows: Try `pip install opencv-python-headless` if you have issues with the regular OpenCV package
   - macOS: You may need to install XQuartz for GUI functionality

2. **Display Issues**:
   - If matplotlib displays don't appear, try adding `plt.switch_backend('TkAgg')` at the beginning of your script

3. **Performance Issues**:
   - For large images, try processing them in batches or reducing the resolution
   - Adjust the min_size parameter to filter out smaller noise particles

## License

This project is licensed under the MIT License - see the LICENSE file for details.