"""
Convert fMRIPrep QC SVG with animated layers to an animated GIF.
This script specifically handles SVGs with background-svg and foreground-svg layers
where the foreground animates between visible and invisible states using ease-in-out timing.
"""

import re
import argparse
from pathlib import Path
from PIL import Image
import cairosvg
import io
import math

def ease_in_out(t):
    """
    Ease-in-out timing function (matches CSS ease-in-out).
    t is a value from 0 to 1
    Returns a smoothed value from 0 to 1
    """
    return 0.5 - math.cos(t * math.pi) / 2

def create_gif_from_svg(svg_path, output_path, duration=1000, num_frames=20):
    """
    Convert SVG with animated layers to animated GIF.
    
    Args:
        svg_path: Path to input SVG file
        output_path: Path to output GIF file
        duration: Duration of each frame in milliseconds (default: 1000ms)
        num_frames: Number of frames for smooth transition (default: 20)
    """
    # Read the original SVG
    with open(svg_path, 'r', encoding='utf-8') as f:
        svg_content = f.read()
    
    frames = []
    
    # Create frames with smooth opacity transition using ease-in-out
    # Go from opacity 1 to 0, then back from 0 to 1 (alternate behavior)
    print(f"Rendering {num_frames * 2} frames with ease-in-out transition...")
    
    # Forward direction: opacity 1 -> 0
    for i in range(num_frames):
        t = i / (num_frames - 1)  # Progress from 0 to 1
        eased_t = ease_in_out(t)
        opacity = 1 - eased_t  # Start at 1, end at 0
        
        svg_frame = re.sub(
            r'<style type="text/css">.*?</style>',
            f'<style type="text/css">.foreground-svg {{ opacity: {opacity:.3f}; }}</style>',
            svg_content,
            flags=re.DOTALL
        )
        
        png_frame = cairosvg.svg2png(bytestring=svg_frame.encode('utf-8'))
        img = Image.open(io.BytesIO(png_frame))
        frames.append(img)
        
        print(f"  Frame {i+1}/{num_frames*2} - opacity: {opacity:.3f}")
    
    # Backward direction: opacity 0 -> 1
    for i in range(num_frames):
        t = i / (num_frames - 1)  # Progress from 0 to 1
        eased_t = ease_in_out(t)
        opacity = eased_t  # Start at 0, end at 1
        
        svg_frame = re.sub(
            r'<style type="text/css">.*?</style>',
            f'<style type="text/css">.foreground-svg {{ opacity: {opacity:.3f}; }}</style>',
            svg_content,
            flags=re.DOTALL
        )
        
        png_frame = cairosvg.svg2png(bytestring=svg_frame.encode('utf-8'))
        img = Image.open(io.BytesIO(png_frame))
        frames.append(img)
        
        print(f"  Frame {num_frames+i+1}/{num_frames*2} - opacity: {opacity:.3f}")
    
    # Create animated GIF
    print(f"\nCreating animated GIF: {output_path}")
    frames[0].save(
        output_path,
        save_all=True,
        append_images=frames[1:],
        duration=duration,
        loop=0,  # Loop forever
        optimize=False
    )
    
    print(f"✓ GIF created successfully!")
    print(f"  Size: {frames[0].size}")
    print(f"  Frame duration: {duration}ms")
    print(f"  Total frames: {len(frames)}")
    print(f"  Total animation time: {len(frames) * duration / 1000:.1f}s")

def main():
    """Main entry point for the script."""
    parser = argparse.ArgumentParser(
        description='Convert fMRIPrep QC SVG files with animated layers to animated GIFs.',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    
    parser.add_argument(
        'svg_file',
        help='Path to input SVG file'
    )
    
    parser.add_argument(
        '-o', '--output',
        help='Path to output GIF file (defaults to same path/name as input with .gif extension)'
    )
    
    parser.add_argument(
        '-d', '--duration',
        type=int,
        default=100,
        help='Duration of each frame in milliseconds'
    )
    
    parser.add_argument(
        '-f', '--frames',
        type=int,
        default=15,
        help='Number of frames for each direction (total frames will be 2x this)'
    )
    
    args = parser.parse_args()
    
    # Set default output path if not provided
    if args.output:
        output_file = args.output
    else:
        svg_path = Path(args.svg_file)
        output_file = str(svg_path.with_suffix('.gif'))
    
    print(f"Converting SVG to GIF with ease-in-out animation...")
    print(f"  Input: {args.svg_file}")
    print(f"  Output: {output_file}")
    print(f"  Frame duration: {args.duration}ms")
    print(f"  Frames per direction: {args.frames} (total: {args.frames*2})")
    print(f"  Estimated render time: ~{args.frames * 2 * 3}s")
    print()
    
    create_gif_from_svg(args.svg_file, output_file, args.duration, args.frames)

if __name__ == "__main__":
    main()
