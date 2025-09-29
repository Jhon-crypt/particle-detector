from setuptools import setup, find_packages

setup(
    name="particle_detector",
    version="0.1.0",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        "numpy>=1.24.0",
        "opencv-python>=4.8.0",
        "matplotlib>=3.7.0",
        "scikit-image>=0.21.0",
        "scipy>=1.11.0",
        "pandas>=2.0.0",
    ],
    scripts=[
        "scripts/detect_single.py",
        "scripts/process_images.py",
        "scripts/calibrate.py",
    ],
    entry_points={
        "console_scripts": [
            "particle-detect=detector.scripts.detect_single:main",
            "particle-batch=detector.scripts.process_images:main",
            "particle-calibrate=detector.scripts.calibrate:main",
        ],
    },
    python_requires=">=3.8",
    author="Your Name",
    author_email="your.email@example.com",
    description="A tool for detecting and analyzing particles in microscopy images",
    keywords="particle, detection, microscopy, image analysis",
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Science/Research",
        "Programming Language :: Python :: 3",
        "Topic :: Scientific/Engineering :: Image Recognition",
    ],
)