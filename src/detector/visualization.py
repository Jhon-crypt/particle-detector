import os
import cv2
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from datetime import datetime

def generate_report(particles_df, output_dir, image_files):
    """
    Generate a summary report of particle analysis
    
    Args:
        particles_df (DataFrame): Combined DataFrame of all particles
        output_dir (str): Directory to save the report
        image_files (list): List of processed image files
    """
    # Create HTML report
    html = []
    html.append("<html><head>")
    html.append("<style>")
    html.append("body { font-family: Arial, sans-serif; margin: 20px; }")
    html.append("table { border-collapse: collapse; width: 100%; }")
    html.append("th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }")
    html.append("th { background-color: #f2f2f2; }")
    html.append("tr:nth-child(even) { background-color: #f9f9f9; }")
    html.append("img { max-width: 100%; }")
    html.append("</style>")
    html.append("</head><body>")
    
    # Report header
    html.append(f"<h1>Particle Detection Report</h1>")
    html.append(f"<p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>")
    html.append(f"<p>Processed {len(image_files)} images</p>")
    
    # Summary statistics
    html.append("<h2>Summary Statistics</h2>")
    html.append("<table>")
    html.append("<tr><th>Metric</th><th>Value</th></tr>")
    html.append(f"<tr><td>Total particles detected</td><td>{len(particles_df)}</td></tr>")
    html.append(f"<tr><td>Average particles per image</td><td>{len(particles_df)/len(image_files):.1f}</td></tr>")
    html.append(f"<tr><td>Minimum particle size</td><td>{particles_df['area'].min():.1f} pixels</td></tr>")
    html.append(f"<tr><td>Maximum particle size</td><td>{particles_df['area'].max():.1f} pixels</td></tr>")
    html.append(f"<tr><td>Mean particle size</td><td>{particles_df['area'].mean():.1f} pixels</td></tr>")
    html.append(f"<tr><td>Median particle size</td><td>{particles_df['area'].median():.1f} pixels</td></tr>")
    html.append("</table>")
    
    # Size distribution for all particles
    plt.figure(figsize=(10, 6))
    plt.hist(particles_df['area'], bins=20, edgecolor='black', alpha=0.7)
    plt.xlabel('Particle Size (pixels)')
    plt.ylabel('Count')
    plt.title('Overall Particle Size Distribution')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    dist_path = os.path.join(output_dir, 'overall_distribution.png')
    plt.savefig(dist_path)
    plt.close()
    
    html.append("<h2>Overall Size Distribution</h2>")
    html.append(f"<img src='{os.path.basename(dist_path)}' alt='Size Distribution'>")
    
    # Per-image summary
    html.append("<h2>Per-Image Summary</h2>")
    html.append("<table>")
    html.append("<tr><th>Image</th><th>Particles</th><th>Min Size</th><th>Max Size</th><th>Mean Size</th></tr>")
    
    for img in image_files:
        img_particles = particles_df[particles_df['image'] == img]
        if len(img_particles) > 0:
            html.append("<tr>")
            html.append(f"<td>{img}</td>")
            html.append(f"<td>{len(img_particles)}</td>")
            html.append(f"<td>{img_particles['area'].min():.1f}</td>")
            html.append(f"<td>{img_particles['area'].max():.1f}</td>")
            html.append(f"<td>{img_particles['area'].mean():.1f}</td>")
            html.append("</tr>")
    
    html.append("</table>")
    
    # Close HTML
    html.append("</body></html>")
    
    # Write HTML report
    with open(os.path.join(output_dir, 'report.html'), 'w') as f:
        f.write('\n'.join(html))
