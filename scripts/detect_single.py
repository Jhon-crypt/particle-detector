#!/usr/bin/env python3

import os
import sys
import argparse
import matplotlib.pyplot as plt
import cv2

# Add the project root directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.detector.core import detect_particles, analyze_size_distribution, generate_summary_report

def main():
    parser = argparse.ArgumentParser(description='Detect particles in a single image')
    parser.add_argument('image_path', help='Path to the input image')
    parser.add_argument('--output_dir', default='results/single', help='Directory to save results')
    parser.add_argument('--min_size', type=int, default=5, help='Minimum particle size in pixels')
    parser.add_argument('--max_size', type=int, default=500, help='Maximum particle size in pixels')
    parser.add_argument('--min_circularity', type=float, default=0.6, help='Minimum circularity (0-1)')
    parser.add_argument('--show', action='store_true', help='Show visualization')
    
    args = parser.parse_args()
    
    # Create output directory if it doesn't exist
    if args.output_dir:
        os.makedirs(args.output_dir, exist_ok=True)
    
    # Detect particles
    try:
        contours, particles_df, visualization = detect_particles(
            args.image_path,
            min_size=args.min_size,
            max_size=args.max_size,
            min_circularity=args.min_circularity,
            output_dir=args.output_dir
        )
        
        # Print summary
        if len(particles_df) > 0:
            print(f"Detected {len(particles_df)} particles")
            
            # Count particles by size bin
            small_count = sum(particles_df['size_bin'] == 'small')
            medium_count = sum(particles_df['size_bin'] == 'medium')
            large_count = sum(particles_df['size_bin'] == 'large')
            
            print(f"Small particles (<20px): {small_count}")
            print(f"Medium particles (20-100px): {medium_count}")
            print(f"Large particles (>100px): {large_count}")
            print(f"Size range: {particles_df['area'].min():.1f} - {particles_df['area'].max():.1f} pixels")
            print(f"Mean size: {particles_df['area'].mean():.1f} pixels")
        else:
            print("No particles detected. Try adjusting the parameters.")
        
        # Analyze size distribution
        if args.output_dir and len(particles_df) > 0:
            analyze_size_distribution(
                particles_df, 
                bin_count=min(10, len(particles_df)),
                output_path=os.path.join(args.output_dir, 'size_distribution.png')
            )
            
            # Generate summary report
            generate_summary_report(
                particles_df,
                args.image_path,
                args.output_dir
            )
            
            print(f"Results saved to {args.output_dir}")
            print(f"Report generated at {os.path.join(args.output_dir, 'report.html')}")
        
        # Display visualization if requested
        if args.show:
            plt.figure(figsize=(12, 10))
            plt.imshow(cv2.cvtColor(visualization, cv2.COLOR_BGR2RGB))
            plt.title('Detected Particles')
            plt.axis('off')
            plt.tight_layout()
            plt.show()
            
    except Exception as e:
        print(f"Error processing image: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()