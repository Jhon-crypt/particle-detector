import cv2
import numpy as np
import matplotlib.pyplot as plt
from skimage import measure, filters
import pandas as pd
import os

def detect_particles(image_path, min_size=5, max_size=500, min_circularity=0.5, output_dir=None):
    """
    Detects particles in an image, differentiating them from noise and edges.
    
    Args:
        image_path (str): Path to the input image
        min_size (int): Minimum particle size in pixels
        max_size (int): Maximum particle size in pixels
        min_circularity (float): Minimum circularity (0-1) to be considered a particle
        output_dir (str): Directory to save output files (if None, no files saved)
        
    Returns:
        tuple: (contours, properties_df, visualization)
    """
    # Create output directory if specified
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # Step 1: Read and preprocess the image
    # Read the image
    original = cv2.imread(image_path)
    if original is None:
        raise ValueError(f"Could not read image: {image_path}")
    
    # Convert to grayscale if needed
    if len(original.shape) > 2:
        gray = cv2.cvtColor(original, cv2.COLOR_BGR2GRAY)
    else:
        gray = original.copy()
        original = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
    
    # Save original for visualization
    visualization = original.copy()
    
    # Step 2: Apply Gaussian blur to reduce noise
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    
    # Step 3: Apply Otsu's thresholding
    _, binary_otsu = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    
    # Step 4: Apply adaptive thresholding as well
    binary_adaptive = cv2.adaptiveThreshold(blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                           cv2.THRESH_BINARY_INV, 11, 2)
    
    # Combine both thresholding methods
    binary = cv2.bitwise_and(binary_otsu, binary_adaptive)
    
    # Step 5: Noise filtering with morphological operations
    kernel = np.ones((3, 3), np.uint8)
    opening = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel, iterations=1)
    closing = cv2.morphologyEx(opening, cv2.MORPH_CLOSE, kernel, iterations=1)
    
    # Step 6: Remove edge artifacts using distance from center
    height, width = closing.shape
    center_y, center_x = height // 2, width // 2
    Y, X = np.ogrid[:height, :width]
    
    # Create a mask for the circular region of interest
    radius = min(height, width) // 2 - 20  # Smaller than image radius to avoid edges
    dist_from_center = np.sqrt((X - center_x)**2 + (Y - center_y)**2)
    mask = dist_from_center <= radius
    
    # Apply the mask to remove edge artifacts
    masked_binary = np.zeros_like(closing)
    masked_binary[mask] = closing[mask]
    
    # Step 7: Find contours
    contours, _ = cv2.findContours(masked_binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    # Step 8: Filter contours and extract properties
    particles = []
    valid_contours = []
    
    for i, contour in enumerate(contours):
        # Calculate area
        area = cv2.contourArea(contour)
        
        # Filter by size
        if area < min_size or area > max_size:
            continue
        
        # Calculate perimeter
        perimeter = cv2.arcLength(contour, True)
        
        # Calculate circularity
        circularity = 0
        if perimeter > 0:
            circularity = 4 * np.pi * area / (perimeter * perimeter)
        
        # Filter by circularity
        if circularity < min_circularity:
            continue
        
        # Calculate centroid
        M = cv2.moments(contour)
        if M["m00"] != 0:
            cx = int(M["m10"] / M["m00"])
            cy = int(M["m01"] / M["m00"])
        else:
            cx, cy = 0, 0
        
        # Calculate bounding box
        x, y, w, h = cv2.boundingRect(contour)
        
        # Calculate equivalent diameter
        equivalent_diameter = np.sqrt(4 * area / np.pi)
        
        # Calculate aspect ratio
        aspect_ratio = float(w) / h if h > 0 else 0
        
        # Calculate mean intensity
        mask = np.zeros(gray.shape, dtype=np.uint8)
        cv2.drawContours(mask, [contour], 0, 255, -1)
        mean_intensity = cv2.mean(gray, mask=mask)[0]
        
        # Determine size bin
        if area < 20:
            size_bin = "small"
            color = (0, 255, 0)  # Green
        elif area < 100:
            size_bin = "medium"
            color = (0, 165, 255)  # Orange
        else:
            size_bin = "large"
            color = (0, 0, 255)  # Red
        
        # Store particle data
        particle = {
            'id': i + 1,
            'x': cx,
            'y': cy,
            'area': area,
            'perimeter': perimeter,
            'circularity': circularity,
            'equivalent_diameter': equivalent_diameter,
            'aspect_ratio': aspect_ratio,
            'mean_intensity': mean_intensity,
            'min_x': x,
            'min_y': y,
            'width': w,
            'height': h,
            'size_bin': size_bin
        }
        
        particles.append(particle)
        valid_contours.append(contour)
        
        # Draw on visualization
        # Draw contour
        cv2.drawContours(visualization, [contour], 0, color, 2)
        
        # Draw centroid
        cv2.circle(visualization, (cx, cy), 2, color, -1)
        
        # Add label with ID and size
        label = f"#{i+1}: {area:.1f}px"
        cv2.putText(visualization, label, (cx + 5, cy), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
    
    # Convert to DataFrame
    particles_df = pd.DataFrame(particles)
    
    # Save results if output directory is specified
    if output_dir:
        # Save visualization
        cv2.imwrite(os.path.join(output_dir, 'visualization.png'), visualization)
        
        # Save intermediate processing steps for debugging
        cv2.imwrite(os.path.join(output_dir, 'original.png'), original)
        cv2.imwrite(os.path.join(output_dir, 'gray.png'), gray)
        cv2.imwrite(os.path.join(output_dir, 'binary_otsu.png'), binary_otsu)
        cv2.imwrite(os.path.join(output_dir, 'binary_adaptive.png'), binary_adaptive)
        cv2.imwrite(os.path.join(output_dir, 'binary_combined.png'), binary)
        cv2.imwrite(os.path.join(output_dir, 'masked_binary.png'), masked_binary)
        
        # Create contour overlay
        contour_overlay = original.copy()
        cv2.drawContours(contour_overlay, valid_contours, -1, (0, 255, 0), 1)
        cv2.imwrite(os.path.join(output_dir, 'contours.png'), contour_overlay)
        
        # Save CSV with particle data
        if not particles_df.empty:
            particles_df.to_csv(os.path.join(output_dir, 'particles.csv'), index=False)
    
    return valid_contours, particles_df, visualization

def analyze_size_distribution(particles_df, bin_count=10, output_path=None):
    """
    Analyze the size distribution of detected particles
    
    Args:
        particles_df (DataFrame): DataFrame containing particle properties
        bin_count (int): Number of bins for histogram
        output_path (str): Path to save the histogram image
        
    Returns:
        tuple: (bin_edges, hist_values)
    """
    if len(particles_df) == 0:
        print("No particles to analyze.")
        return None, None
    
    # Create histogram of particle sizes
    hist_values, bin_edges = np.histogram(particles_df['area'], bins=bin_count)
    
    # Plot histogram
    plt.figure(figsize=(10, 6))
    
    # Create a colorful histogram
    colors = ['green', 'orange', 'red']
    small_mask = particles_df['area'] < 20
    medium_mask = (particles_df['area'] >= 20) & (particles_df['area'] < 100)
    large_mask = particles_df['area'] >= 100
    
    if sum(small_mask) > 0:
        plt.hist(particles_df.loc[small_mask, 'area'], bins=bin_count, 
                alpha=0.7, label='Small (<20px)', color='green')
    
    if sum(medium_mask) > 0:
        plt.hist(particles_df.loc[medium_mask, 'area'], bins=bin_count, 
                alpha=0.7, label='Medium (20-100px)', color='orange')
    
    if sum(large_mask) > 0:
        plt.hist(particles_df.loc[large_mask, 'area'], bins=bin_count, 
                alpha=0.7, label='Large (>100px)', color='red')
    
    plt.xlabel('Particle Size (pixels)')
    plt.ylabel('Count')
    plt.title('Particle Size Distribution')
    plt.grid(True, alpha=0.3)
    plt.legend()
    
    # Add summary statistics as text
    stats_text = (
        f"Total particles: {len(particles_df)}\n"
        f"Small: {sum(small_mask)} ({sum(small_mask)/len(particles_df)*100:.1f}%)\n"
        f"Medium: {sum(medium_mask)} ({sum(medium_mask)/len(particles_df)*100:.1f}%)\n"
        f"Large: {sum(large_mask)} ({sum(large_mask)/len(particles_df)*100:.1f}%)"
    )
    
    plt.figtext(0.7, 0.7, stats_text, bbox=dict(facecolor='white', alpha=0.5))
    
    if output_path:
        plt.savefig(output_path)
    
    plt.close()
    
    return bin_edges, hist_values

def generate_summary_report(particles_df, image_path, output_dir):
    """
    Generate a summary report with particle statistics
    
    Args:
        particles_df (DataFrame): DataFrame containing particle properties
        image_path (str): Path to the original image
        output_dir (str): Directory to save the report
    """
    if len(particles_df) == 0:
        print("No particles to report.")
        return
    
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
    html.append(".small { color: green; }")
    html.append(".medium { color: orange; }")
    html.append(".large { color: red; }")
    html.append("</style>")
    html.append("</head><body>")
    
    # Report header
    html.append(f"<h1>Particle Detection Report</h1>")
    html.append(f"<p>Image: {os.path.basename(image_path)}</p>")
    
    # Summary statistics
    small_count = sum(particles_df['size_bin'] == 'small')
    medium_count = sum(particles_df['size_bin'] == 'medium')
    large_count = sum(particles_df['size_bin'] == 'large')
    
    html.append("<h2>Summary Statistics</h2>")
    html.append("<table>")
    html.append("<tr><th>Metric</th><th>Value</th></tr>")
    html.append(f"<tr><td>Total particles detected</td><td>{len(particles_df)}</td></tr>")
    html.append(f"<tr><td>Small particles (&lt;20px)</td><td class='small'>{small_count} ({small_count/len(particles_df)*100:.1f}%)</td></tr>")
    html.append(f"<tr><td>Medium particles (20-100px)</td><td class='medium'>{medium_count} ({medium_count/len(particles_df)*100:.1f}%)</td></tr>")
    html.append(f"<tr><td>Large particles (&gt;100px)</td><td class='large'>{large_count} ({large_count/len(particles_df)*100:.1f}%)</td></tr>")
    html.append(f"<tr><td>Minimum particle size</td><td>{particles_df['area'].min():.1f} pixels</td></tr>")
    html.append(f"<tr><td>Maximum particle size</td><td>{particles_df['area'].max():.1f} pixels</td></tr>")
    html.append(f"<tr><td>Mean particle size</td><td>{particles_df['area'].mean():.1f} pixels</td></tr>")
    html.append(f"<tr><td>Median particle size</td><td>{particles_df['area'].median():.1f} pixels</td></tr>")
    html.append("</table>")
    
    # Images
    html.append("<h2>Visualization</h2>")
    html.append("<div style='display: flex; flex-wrap: wrap;'>")
    html.append(f"<div style='flex: 50%; padding: 10px;'><h3>Original Image</h3><img src='original.png' alt='Original Image'></div>")
    html.append(f"<div style='flex: 50%; padding: 10px;'><h3>Detected Particles</h3><img src='visualization.png' alt='Detected Particles'></div>")
    html.append("</div>")
    
    # Size distribution
    html.append("<h2>Size Distribution</h2>")
    html.append(f"<img src='size_distribution.png' alt='Size Distribution'>")
    
    # Particle details
    html.append("<h2>Particle Details</h2>")
    html.append("<table>")
    html.append("<tr><th>ID</th><th>Size Bin</th><th>Area (px)</th><th>X</th><th>Y</th><th>Circularity</th><th>Aspect Ratio</th></tr>")
    
    for _, particle in particles_df.iterrows():
        size_class = particle['size_bin']
        html.append(f"<tr>")
        html.append(f"<td>{int(particle['id'])}</td>")
        html.append(f"<td class='{size_class}'>{size_class}</td>")
        html.append(f"<td>{particle['area']:.1f}</td>")
        html.append(f"<td>{particle['x']}</td>")
        html.append(f"<td>{particle['y']}</td>")
        html.append(f"<td>{particle['circularity']:.3f}</td>")
        html.append(f"<td>{particle['aspect_ratio']:.3f}</td>")
        html.append("</tr>")
    
    html.append("</table>")
    
    # Close HTML
    html.append("</body></html>")
    
    # Write HTML report
    with open(os.path.join(output_dir, 'report.html'), 'w') as f:
        f.write('\n'.join(html))