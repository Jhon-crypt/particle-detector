#!/usr/bin/env python3

import sys
import os
import argparse
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
import cv2
import numpy as np
import time
from threading import Thread, Event

# Add the project root directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.detector.core import detect_particles

def get_stats_text(df):
    """Helper function to get statistics text"""
    if len(df) == 0:
        return "No particles detected"
    
    small_count = sum(df['size_bin'] == 'small')
    medium_count = sum(df['size_bin'] == 'medium')
    large_count = sum(df['size_bin'] == 'large')
    
    return (f"Detected {len(df)} particles\n"
            f"Small (<20px): {small_count}\n"
            f"Medium (20-100px): {medium_count}\n"
            f"Large (>100px): {large_count}\n"
            f"Size range: {df['area'].min():.1f} - {df['area'].max():.1f} pixels\n"
            f"Mean size: {df['area'].mean():.1f} pixels")

class ParticleDetectionThread(Thread):
    def __init__(self, image_path, min_size, max_size, min_circularity):
        Thread.__init__(self)
        self.image_path = image_path
        self.min_size = min_size
        self.max_size = max_size
        self.min_circularity = min_circularity
        self.result = None
        self.done = Event()
        self.daemon = True  # Thread will exit when main program exits
        
    def run(self):
        try:
            self.result = detect_particles(
                self.image_path,
                min_size=self.min_size,
                max_size=self.max_size,
                min_circularity=self.min_circularity,
                output_dir=None  # Don't save intermediate results during calibration
            )
        except Exception as e:
            print(f"Error in detection thread: {str(e)}")
            self.result = None
        finally:
            self.done.set()

def calibrate_parameters(image_path, output_dir=None):
    """
    Interactive tool to calibrate particle detection parameters
    
    Args:
        image_path (str): Path to the input image
        output_dir (str): Directory to save calibration results
    """
    # Create output directory if specified
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # Initial parameter values
    init_min_size = 5
    init_max_size = 100
    init_circularity = 0.6
    
    # Cache for detection results to avoid recomputing
    detection_cache = {}
    
    # Flag to prevent multiple simultaneous updates
    updating = False
    current_thread = None
    
    # Create the figure and subplots
    plt.ion()  # Turn on interactive mode
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 8))
    plt.subplots_adjust(bottom=0.35)  # More space for sliders
    
    # Initial detection
    try:
        # Read the image
        original = cv2.imread(image_path)
        if original is None:
            raise ValueError(f"Could not read image: {image_path}")
            
        # Display original image
        ax1.imshow(cv2.cvtColor(original, cv2.COLOR_BGR2RGB))
        ax1.set_title('Original Image')
        ax1.axis('off')
        
        # Initial detection
        print("Performing initial detection...")
        _, particles_df, visualization = detect_particles(
            image_path,
            min_size=init_min_size,
            max_size=init_max_size,
            min_circularity=init_circularity
        )
        
        # Cache the result
        cache_key = (init_min_size, init_max_size, init_circularity)
        detection_cache[cache_key] = (particles_df, visualization)
        
        # Display detection results
        detection_img = ax2.imshow(cv2.cvtColor(visualization, cv2.COLOR_BGR2RGB))
        ax2.set_title(f'Detected Particles: {len(particles_df)}')
        ax2.axis('off')
        
        # Add text for particle count and stats
        stats_text = plt.figtext(0.5, 0.3, get_stats_text(particles_df), 
                              ha='center', fontsize=10, 
                              bbox={'facecolor': 'white', 'alpha': 0.7, 'pad': 10})
        
    except Exception as e:
        print(f"Error during initialization: {str(e)}")
        import traceback
        traceback.print_exc()
        return None
    
    # Create sliders with wider ranges for more flexibility
    ax_min_size = plt.axes([0.15, 0.20, 0.7, 0.03])
    ax_max_size = plt.axes([0.15, 0.15, 0.7, 0.03])
    ax_circularity = plt.axes([0.15, 0.10, 0.7, 0.03])
    
    s_min_size = Slider(ax_min_size, 'Min Size', 1, 50, valinit=init_min_size, valstep=1)
    s_max_size = Slider(ax_max_size, 'Max Size', 10, 500, valinit=init_max_size, valstep=5)
    s_circularity = Slider(ax_circularity, 'Min Circularity', 0.0, 1.0, valinit=init_circularity, valstep=0.05)
    
    # Create save button
    ax_save = plt.axes([0.8, 0.02, 0.1, 0.04])
    btn_save = Button(ax_save, 'Save Settings')
    
    # Status text
    status_text = plt.figtext(0.5, 0.25, "", 
                          ha='center', fontsize=10, 
                          bbox={'facecolor': 'white', 'alpha': 0.7, 'pad': 5})
    
    # Update function for sliders with debouncing
    last_update_time = time.time()
    update_delay = 0.5  # seconds
    
    def update(val):
        nonlocal updating, current_thread, last_update_time
        
        # Debounce - only update after user stops moving slider for a bit
        current_time = time.time()
        if current_time - last_update_time < update_delay:
            return
        
        last_update_time = current_time
        
        if updating:
            # If an update is already in progress, don't start another one
            return
        
        min_size = int(s_min_size.val)
        max_size = int(s_max_size.val)
        circularity = s_circularity.val
        
        # Check if we already have this result cached
        cache_key = (min_size, max_size, circularity)
        if cache_key in detection_cache:
            particles_df, visualization = detection_cache[cache_key]
            detection_img.set_data(cv2.cvtColor(visualization, cv2.COLOR_BGR2RGB))
            ax2.set_title(f'Detected Particles: {len(particles_df)}')
            stats_text.set_text(get_stats_text(particles_df))
            status_text.set_text("")
            fig.canvas.draw_idle()
            return
        
        # Show "Processing..." message
        status_text.set_text("Processing...")
        fig.canvas.draw_idle()
        
        updating = True
        
        # Start detection in a separate thread
        if current_thread and current_thread.is_alive():
            # If there's already a thread running, we don't want to wait for it
            pass
        
        # Create and start a new thread
        detection_thread = ParticleDetectionThread(
            image_path, min_size, max_size, circularity
        )
        current_thread = detection_thread
        detection_thread.start()
        
        # Check if the thread is done every 100ms
        def check_thread():
            if detection_thread.done.is_set():
                nonlocal updating
                if detection_thread.result:
                    _, particles_df, visualization = detection_thread.result
                    
                    # Cache the result
                    detection_cache[cache_key] = (particles_df, visualization)
                    
                    # Update the display
                    detection_img.set_data(cv2.cvtColor(visualization, cv2.COLOR_BGR2RGB))
                    ax2.set_title(f'Detected Particles: {len(particles_df)}')
                    stats_text.set_text(get_stats_text(particles_df))
                    status_text.set_text("")
                    fig.canvas.draw_idle()
                else:
                    status_text.set_text("Error during detection")
                    fig.canvas.draw_idle()
                
                updating = False
                return
            
            # If not done, check again in 100ms
            fig.canvas.draw_idle()
            fig.canvas.start_event_loop(0.1)
            check_thread()
        
        # Start checking the thread
        check_thread()
    
    # Connect sliders to update function with a delay
    def on_slider_changed(val):
        # Schedule the update after a delay
        fig.canvas.draw_idle()
        fig.canvas.start_event_loop(0.1)  # Small delay to improve responsiveness
        update(val)
    
    s_min_size.on_changed(on_slider_changed)
    s_max_size.on_changed(on_slider_changed)
    s_circularity.on_changed(on_slider_changed)
    
    # Save function for button
    def save_settings(event):
        settings = {
            'min_size': int(s_min_size.val),
            'max_size': int(s_max_size.val),
            'min_circularity': s_circularity.val
        }
        
        if output_dir:
            # Show saving message
            status_text.set_text("Saving settings and results...")
            fig.canvas.draw_idle()
            
            # Save settings to file
            with open(os.path.join(output_dir, 'calibration_settings.txt'), 'w') as f:
                for key, value in settings.items():
                    f.write(f"{key}: {value}\n")
            
            # Save final visualization
            try:
                _, particles_df, visualization = detect_particles(
                    image_path,
                    min_size=settings['min_size'],
                    max_size=settings['max_size'],
                    min_circularity=settings['min_circularity'],
                    output_dir=output_dir
                )
                
                print(f"Settings saved to {output_dir}/calibration_settings.txt")
                print(f"Detected {len(particles_df)} particles with these settings")
                
                # Generate command line example
                cmd = f"./scripts/detect_single.py {image_path} --min_size {settings['min_size']} --max_size {settings['max_size']} --min_circularity {settings['min_circularity']}"
                print(f"\nTo use these settings with detect_single.py, run:")
                print(cmd)
                
                status_text.set_text("Settings saved successfully!")
                fig.canvas.draw_idle()
            except Exception as e:
                print(f"Error saving results: {str(e)}")
                status_text.set_text(f"Error saving results: {str(e)}")
                fig.canvas.draw_idle()
        
        print("Calibrated Parameters:")
        for key, value in settings.items():
            print(f"  {key}: {value}")
    
    # Connect button to save function
    btn_save.on_clicked(save_settings)
    
    # Add instructions
    plt.figtext(0.5, 0.02, "Adjust sliders to optimize particle detection, then click 'Save Settings'",
              ha='center', fontsize=12)
    
    plt.ioff()  # Turn off interactive mode
    plt.show(block=True)
    
    # Return final settings
    return {
        'min_size': int(s_min_size.val),
        'max_size': int(s_max_size.val),
        'min_circularity': s_circularity.val
    }

def main():
    parser = argparse.ArgumentParser(description='Calibrate particle detection parameters')
    parser.add_argument('image_path', help='Path to the input image')
    parser.add_argument('--output_dir', default='results/calibration', help='Directory to save calibration results')
    
    args = parser.parse_args()
    
    calibrate_parameters(args.image_path, args.output_dir)

if __name__ == "__main__":
    main()