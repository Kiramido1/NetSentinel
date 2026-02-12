#!/usr/bin/env python3
"""
Create a professional icon for NetSentinel application
"""

from PIL import Image, ImageDraw, ImageFont # type: ignore
import os

def create_icon():
    """Create a high-quality icon for NetSentinel."""
    
    # Icon size
    size = 256
    
    # Create image with dark background
    img = Image.new('RGBA', (size, size), color=(10, 10, 10, 255))
    draw = ImageDraw.Draw(img)
    
    # Colors matching theme
    cyan = (77, 184, 212, 255)      # CYAN_PRIMARY
    cyan_glow = (58, 143, 168, 255) # CYAN_GLOW
    green = (102, 187, 106, 255)    # SUCCESS_GREEN
    
    # Draw outer circle border (cyan)
    border_width = 8
    draw.ellipse(
        [(border_width//2, border_width//2), 
         (size - border_width//2, size - border_width//2)],
        outline=cyan, width=border_width
    )
    
    # Draw middle circle (semi-transparent)
    margin = 35
    draw.ellipse(
        [(margin, margin), (size - margin, size - margin)],
        outline=cyan_glow, width=3
    )
    
    # Draw shield shape (approximate using polygons)
    shield_left = size // 2 - 60
    shield_right = size // 2 + 60
    shield_top = 50
    shield_bottom = 180
    
    # Shield outline with cyan color
    shield_points = [
        (shield_left, shield_top),
        (shield_right, shield_top),
        (shield_right, shield_bottom - 40),
        (size // 2, shield_bottom),
        (shield_left, shield_bottom - 40)
    ]
    draw.polygon(shield_points, outline=cyan, width=4)
    draw.polygon(shield_points, fill=(10, 10, 20, 200))
    
    # Draw checkmark inside shield (green color)
    check_x = size // 2 - 15
    check_y = 110
    check_size = 40
    
    # Draw checkmark (stylized)
    # Left part of checkmark
    draw.line(
        [(check_x, check_y + check_size//3),
         (check_x + check_size//2, check_y + check_size)],
        fill=green, width=6
    )
    # Right part of checkmark
    draw.line(
        [(check_x + check_size//2, check_y + check_size),
         (check_x + check_size + 5, check_y - 5)],
        fill=green, width=6
    )
    
    # Draw corner dots for modern look
    dot_radius = 4
    corners = [
        (20, 20),
        (size - 20, 20),
        (20, size - 20),
        (size - 20, size - 20)
    ]
    for cx, cy in corners:
        draw.ellipse(
            [(cx - dot_radius, cy - dot_radius),
             (cx + dot_radius, cy + dot_radius)],
            fill=cyan
        )
    
    # Save icon
    icon_path = 'netsential_icon.png'
    img.save(icon_path, 'PNG')
    print(f"✓ Icon created: {icon_path}")
    
    # Also create ICO version for Windows
    ico_path = 'netsential_icon.ico'
    img_ico = img.resize((256, 256), Image.Resampling.LANCZOS)
    img_ico.save(ico_path, 'ICO')
    print(f"✓ ICO file created: {ico_path}")
    
    return icon_path, ico_path

if __name__ == "__main__":
    create_icon()
