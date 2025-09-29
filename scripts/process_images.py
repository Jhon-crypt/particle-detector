#!/usr/bin/env python3

import os
import sys
import argparse
import cv2
import pandas as pd
from datetime import datetime

# Add the project root directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.detector.core import detect_particles, analyze_size_distribution, generate_summary_report

def process_image_batch(input_dir, output_dir, min_size=5, max_size=500, min_circularity=0.6):
    """
    Process a batch of images in a directory
    
    Args:
        input_dir (str): Directory containing input images
        output_dir (str): Directory to save results
        min_size (int): Minimum particle size in pixels
        max_size (int): Maximum particle size in pixels
        min_circularity (float): Minimum circularity (0-1)
    """
    # Create timestamp for this batch
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    batch_dir = os.path.join(output_dir, f"batch_{timestamp}")
    os.makedirs(batch_dir, exist_ok=True)
    
    # Get all image files
    valid_extensions = ['.jpg', '.jpeg', '.png', '.tif', '.tiff']
    image_files = [f for f in os.listdir(input_dir) 
                  if os.path.isfile(os.path.join(input_dir, f)) and
                  os.path.splitext(f)[1].lower() in valid_extensions]
    
    if not image_files:
        print(f"No valid image files found in {input_dir}")
        return
    
    # Process each image
    all_particles = []
    
    for img_file in image_files:
        print(f"Processing {img_file}...")
        img_path = os.path.join(input_dir, img_file)
        
        # Create output directory for this image
        img_output_dir = os.path.join(batch_dir, os.path.splitext(img_file)[0])
        os.makedirs(img_output_dir, exist_ok=True)
        
        try:
            # Detect particles
            _, particles_df, visualization = detect_particles(
                img_path,
                min_size=min_size,
                max_size=max_size,
                min_circularity=min_circularity,
                output_dir=img_output_dir
            )
            
            # Add filename to particles dataframe
            particles_df['image'] = img_file
            
            # Append to all particles list
            all_particles.append(particles_df)
            
            # Save visualization
            cv2.imwrite(os.path.join(img_output_dir, 'visualization.png'), visualization)
            
            # Create size distribution for this image
            if len(particles_df) > 0:
                analyze_size_distribution(
                    particles_df, 
                    bin_count=min(10, len(particles_df)),
                    output_path=os.path.join(img_output_dir, 'size_distribution.png')
                )
                
                # Generate summary report for this image
                generate_summary_report(
                    particles_df,
                    img_path,
                    img_output_dir
                )
            
            # Count particles by size bin
            if len(particles_df) > 0:
                small_count = sum(particles_df['size_bin'] == 'small')
                medium_count = sum(particles_df['size_bin'] == 'medium')
                large_count = sum(particles_df['size_bin'] == 'large')
                
                print(f"  Found {len(particles_df)} particles:")
                print(f"    Small: {small_count}, Medium: {medium_count}, Large: {large_count}")
            else:
                print(f"  No particles detected")
            
        except Exception as e:
            print(f"  Error processing {img_file}: {str(e)}")
            import traceback
            traceback.print_exc()
    
    # Combine all particles data
    if all_particles and len(all_particles) > 0:
        combined_df = pd.concat(all_particles, ignore_index=True)
        combined_df.to_csv(os.path.join(batch_dir, 'all_particles.csv'), index=False)
        
        # Create batch summary HTML
        create_batch_summary(combined_df, image_files, batch_dir)
        
        print(f"\nProcessed {len(image_files)} images with {len(combined_df)} total particles")
        print(f"Results saved to {batch_dir}")
        print(f"Batch summary: {os.path.join(batch_dir, 'batch_summary.html')}")
    else:
        print("No particles detected in any images")

def create_batch_summary(particles_df, image_files, output_dir):
    """Create a summary HTML for the batch processing"""
    
    # Group by image
    image_stats = []
    for img in image_files:
        img_particles = particles_df[particles_df['image'] == img]
        if len(img_particles) > 0:
            small_count = sum(img_particles['size_bin'] == 'small')
            medium_count = sum(img_particles['size_bin'] == 'medium')
            large_count = sum(img_particles['size_bin'] == 'large')
            
            image_stats.append({
                'image': img,
                'total': len(img_particles),
                'small': small_count,
                'medium': medium_count,
                'large': large_count,
                'min_size': img_particles['area'].min(),
                'max_size': img_particles['area'].max(),
                'mean_size': img_particles['area'].mean()
            })
    
    # Create HTML
    html = []
    html.append("<html><head>")
    html.append("<style>")
    html.append("body { font-family: Arial, sans-serif; margin: 20px; }")
    html.append("table { border-collapse: collapse; width: 100%; }")
    html.append("th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }")
    html.append("th { background-color: #f2f2f2; }")
    html.append("tr:nth-child(even) { background-color: #f9f9f9; }")
    html.append("img { max-width: 100%; }")
    html.append(".small { color: green; }")
    html.append(".medium { color: orange; }")
    html.append(".large { color: red; }")
    html.append("</style>")
    html.append("</head><body>")
    
    # Header
    html.append("<h1>Batch Processing Summary</h1>")
    html.append(f"<p>Processed {len(image_files)} images, detected {len(particles_df)} particles</p>")
    
    # Overall statistics
    small_total = sum(particles_df['size_bin'] == 'small')
    medium_total = sum(particles_df['size_bin'] == 'medium')
    large_total = sum(particles_df['size_bin'] == 'large')
    
    html.append("<h2>Overall Statistics</h2>")
    html.append("<table>")
    html.append("<tr><th>Metric</th><th>Value</th></tr>")
    html.append(f"<tr><td>Total particles</td><td>{len(particles_df)}</td></tr>")
    html.append(f"<tr><td>Small particles (&lt;20px)</td><td class='small'>{small_total} ({small_total/len(particles_df)*100:.1f}%)</td></tr>")
    html.append(f"<tr><td>Medium particles (20-100px)</td><td class='medium'>{medium_total} ({medium_total/len(particles_df)*100:.1f}%)</td></tr>")
    html.append(f"<tr><td>Large particles (&gt;100px)</td><td class='large'>{large_total} ({large_total/len(particles_df)*100:.1f}%)</td></tr>")
    html.append("</table>")
    
    # Per-image summary
    html.append("<h2>Per-Image Summary</h2>")
    html.append("<table>")
    html.append("<tr><th>Image</th><th>Total</th><th>Small</th><th>Medium</th><th>Large</th><th>Min Size</th><th>Max Size</th><th>Mean Size</th><th>Link</th></tr>")
    
    for stat in image_stats:
        img_name = stat['image']
        img_base = os.path.splitext(img_name)[0]
        html.append("<tr>")
        html.append(f"<td>{img_name}</td>")
        html.append(f"<td>{stat['total']}</td>")
        html.append(f"<td class='small'>{stat['small']}</td>")
        html.append(f"<td class='medium'>{stat['medium']}</td>")
        html.append(f"<td class='large'>{stat['large']}</td>")
        html.append(f"<td>{stat['min_size']:.1f}</td>")
        html.append(f"<td>{stat['max_size']:.1f}</td>")
        html.append(f"<td>{stat['mean_size']:.1f}</td>")
        html.append(f"<td><a href='{img_base}/report.html'>View Report</a></td>")
        html.append("</tr>")
    
    html.append("</table>")
    
    # Close HTML
    html.append("</body></html>")
    
    # Write HTML report
    with open(os.path.join(output_dir, 'batch_summary.html'), 'w') as f:
        f.write('\n'.join(html))

def main():
    parser = argparse.ArgumentParser(description='Detect and analyze particles in images')
    parser.add_argument('input_dir', help='Directory containing input images')
    parser.add_argument('--output_dir', default='results', help='Directory to save results')
    parser.add_argument('--min_size', type=int, default=5, help='Minimum particle size in pixels')
    parser.add_argument('--max_size', type=int, default=500, help='Maximum particle size in pixels')
    parser.add_argument('--min_circularity', type=float, default=0.6, help='Minimum circularity (0-1)')
    
    args = parser.parse_args()
    
    # Create output directory if it doesn't exist
    os.makedirs(args.output_dir, exist_ok=True)
    
    # Process images
    process_image_batch(
        args.input_dir,
        args.output_dir,
        min_size=args.min_size,
        max_size=args.max_size,
        min_circularity=args.min_circularity
    )

if __name__ == "__main__":
    main()