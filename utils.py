"""
Utility functions for PUREFXAI Watermarks
"""

import os
from typing import List, Tuple

def get_available_fonts(fonts_dir: str) -> List[str]:
    """
    Get list of available font files from directory
    
    Args:
        fonts_dir: Path to fonts directory
        
    Returns:
        List of font filenames
    """
    if not os.path.exists(fonts_dir):
        os.makedirs(fonts_dir, exist_ok=True)
        return ["default"]
    
    font_files = []
    for f in os.listdir(fonts_dir):
        if f.lower().endswith(('.ttf', '.otf', '.ttc')):
            font_files.append(f)
    
    return font_files if font_files else ["default"]


def hex_to_rgba(hex_color: str, alpha: int = 255) -> Tuple[int, int, int, int]:
    """
    Convert hex color to RGBA tuple
    
    Args:
        hex_color: Hex color string (e.g., "#FFFFFF")
        alpha: Alpha value (0-255)
        
    Returns:
        RGBA tuple
    """
    hex_color = hex_color.lstrip('#')
    rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    return rgb + (alpha,)


def validate_color(color: str) -> bool:
    """
    Validate hex color string
    
    Args:
        color: Hex color string
        
    Returns:
        True if valid, False otherwise
    """
    color = color.lstrip('#')
    if len(color) != 6:
        return False
    
    try:
        int(color, 16)
        return True
    except ValueError:
        return False