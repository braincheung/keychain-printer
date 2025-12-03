"""
Image Processing Module for Keychain Photos
Refactored from auto_resize.py
"""

from PIL import Image, ImageDraw, ImageFont
import os
from pathlib import Path

# === Constants (preserved from original script) ===
JP_CANVAS_SIZE = (1181, 1748)  # 4x6 canvas size for Selphy
JP_STRIP_SIZE = (708, 841)
JP_HALF_STRIP_SIZE = (354, 841)  # Final strip size
FULLCUT_SIZE = (465, 675)
TOP_TRIM_BUFFER = 50
GUIDE_WIDTH = 3
GUIDE_LENGTH = 150


def _draw_guideline(draw, start, end, number=None, label_offset=(0, -12)):
    """
    Draw guideline with optional label number.
    Preserved from original draw_guideline function.
    """
    draw.line([start, end], fill="black", width=GUIDE_WIDTH)
    if number:
        try:
            font = ImageFont.truetype("arial.ttf", 20) if os.name == "nt" else None
        except:
            font = None
        label_pos = ((start[0] + end[0]) // 2 + label_offset[0], (start[1] + end[1]) // 2 + label_offset[1])
        draw.text(label_pos, str(number), fill="black", font=font)


def process_fullcut(input_path: str, output_path: str) -> None:
    """
    Takes an original uploaded image and produces a single keychain-sized image.
    
    Behavior matches the original 'full cut' behavior:
    - Resizes image to FULLCUT_SIZE (465, 675)
    - Creates 4x6 canvas (1181, 1748)
    - Places image centered with TOP_TRIM_BUFFER offset
    - Draws guide lines with numbers
    - Saves as JPEG quality 95
    
    Args:
        input_path: Path to input image
        output_path: Path to save final composed image (4x6 canvas with keychain image)
    """
    with Image.open(input_path) as img:
        img = img.convert("RGB")
        # Resize to fullcut size
        img_resized = img.resize(FULLCUT_SIZE, Image.LANCZOS)
        
        # Create 4x6 canvas
        canvas = Image.new("RGB", JP_CANVAS_SIZE, (255, 255, 255))
        draw = ImageDraw.Draw(canvas)
        
        # Calculate offsets (preserved from original)
        x_offset_1 = (JP_CANVAS_SIZE[0] - (FULLCUT_SIZE[0] * 2)) // 2
        x_offset_2 = x_offset_1 + FULLCUT_SIZE[0]
        y_offset = ((JP_CANVAS_SIZE[1] - FULLCUT_SIZE[1]) // 2) + TOP_TRIM_BUFFER
        
        # Paste the resized image (only one copy, as in original)
        canvas.paste(img_resized, (x_offset_1, y_offset))
        
        # Draw guidelines with numbers (preserved from original)
        _draw_guideline(draw, (0, y_offset), (GUIDE_LENGTH, y_offset), 1)
        _draw_guideline(draw, (JP_CANVAS_SIZE[0] - GUIDE_LENGTH, y_offset), (JP_CANVAS_SIZE[0], y_offset), 2)
        _draw_guideline(draw, (0, y_offset + FULLCUT_SIZE[1]), (GUIDE_LENGTH, y_offset + FULLCUT_SIZE[1]), 3)
        _draw_guideline(draw, (JP_CANVAS_SIZE[0] - GUIDE_LENGTH, y_offset + FULLCUT_SIZE[1]), (JP_CANVAS_SIZE[0], y_offset + FULLCUT_SIZE[1]), 4)
        
        _draw_guideline(draw, (x_offset_2, 0), (x_offset_2, GUIDE_LENGTH), 5)
        _draw_guideline(draw, (x_offset_2, JP_CANVAS_SIZE[1] - GUIDE_LENGTH), (x_offset_2, JP_CANVAS_SIZE[1]), 6)
        _draw_guideline(draw, (x_offset_1, 0), (x_offset_1, GUIDE_LENGTH), 7)
        _draw_guideline(draw, (x_offset_1, JP_CANVAS_SIZE[1] - GUIDE_LENGTH), (x_offset_1, JP_CANVAS_SIZE[1]), 8)
        _draw_guideline(draw, (x_offset_2 + FULLCUT_SIZE[0], 0), (x_offset_2 + FULLCUT_SIZE[0], GUIDE_LENGTH), 9)
        _draw_guideline(draw, (x_offset_2 + FULLCUT_SIZE[0], JP_CANVAS_SIZE[1] - GUIDE_LENGTH), (x_offset_2 + FULLCUT_SIZE[0], JP_CANVAS_SIZE[1]), 10)
        
        # Save as JPEG quality 95 (preserved from original)
        canvas.save(output_path, "JPEG", quality=95)


def process_strips(input_path: str, output_path: str) -> None:
    """
    Takes an original uploaded image and produces the keychain strip image.
    
    Behavior matches the original 'strip' behavior:
    - Takes left half of image
    - Resizes to JP_HALF_STRIP_SIZE (354, 841) - exact dimensions preserved
    - Creates 4x6 canvas (1181, 1748)
    - Places image centered with TOP_TRIM_BUFFER offset
    - Draws guide lines
    - Saves as JPEG quality 95
    
    Args:
        input_path: Path to input image
        output_path: Path to save final composed image (4x6 canvas with strip image)
    """
    with Image.open(input_path) as img:
        img = img.convert("RGB")
        # Keep left half (preserved from original)
        img = img.crop((0, 0, img.width // 2, img.height))
        
        # Resize to half strip size (354, 841) - exact dimensions preserved
        img_resized = img.resize(JP_HALF_STRIP_SIZE, Image.LANCZOS)
        
        # Create 4x6 canvas
        canvas = Image.new("RGB", JP_CANVAS_SIZE, (255, 255, 255))
        draw = ImageDraw.Draw(canvas)
        
        # Calculate offsets (preserved from original)
        x_offset = (JP_CANVAS_SIZE[0] - JP_STRIP_SIZE[0]) // 2
        y_offset = ((JP_CANVAS_SIZE[1] - JP_STRIP_SIZE[1]) // 2) + TOP_TRIM_BUFFER
        
        # Paste the resized image
        canvas.paste(img_resized, (x_offset, y_offset))
        
        # Draw guide lines (preserved from original)
        guide_width = 3
        guide_length = 150
        
        # Top and bottom horizontal guides
        draw.line([(0, y_offset), (guide_length, y_offset)], fill="black", width=guide_width)
        draw.line([(JP_CANVAS_SIZE[0] - guide_length, y_offset), (JP_CANVAS_SIZE[0], y_offset)], fill="black", width=guide_width)
        draw.line([(0, y_offset + JP_STRIP_SIZE[1]), (guide_length, y_offset + JP_STRIP_SIZE[1])], fill="black", width=guide_width)
        draw.line([(JP_CANVAS_SIZE[0] - guide_length, y_offset + JP_STRIP_SIZE[1]), (JP_CANVAS_SIZE[0], y_offset + JP_STRIP_SIZE[1])], fill="black", width=guide_width)
        
        # Vertical guides
        middle_x = x_offset + JP_HALF_STRIP_SIZE[0]
        draw.line([(middle_x, 0), (middle_x, guide_length)], fill="black", width=guide_width)
        draw.line([(middle_x, JP_CANVAS_SIZE[1] - guide_length), (middle_x, JP_CANVAS_SIZE[1])], fill="black", width=guide_width)
        draw.line([(x_offset, 0), (x_offset, guide_length)], fill="black", width=guide_width)
        draw.line([(x_offset, JP_CANVAS_SIZE[1] - guide_length), (x_offset, JP_CANVAS_SIZE[1])], fill="black", width=guide_width)
        draw.line([(x_offset + JP_STRIP_SIZE[0], 0), (x_offset + JP_STRIP_SIZE[0], guide_length)], fill="black", width=guide_width)
        draw.line([(x_offset + JP_STRIP_SIZE[0], JP_CANVAS_SIZE[1] - guide_length), (x_offset + JP_STRIP_SIZE[0], JP_CANVAS_SIZE[1])], fill="black", width=guide_width)
        
        # Save as JPEG quality 95 (preserved from original)
        canvas.save(output_path, "JPEG", quality=95)


def compose_for_selphy(processed_image_path: str, final_output_path: str) -> None:
    """
    Takes the processed keychain image and arranges it onto a 4x6 canvas suitable for Canon Selphy CP1500 printing.
    
    Note: In the original script, the canvas composition was done within process_fullcut and process_strips.
    This function is provided for future flexibility, but currently process_fullcut and process_strips
    already produce the final 4x6 canvas output.
    
    If you have a pre-processed keychain image (without canvas), this function can compose it onto the canvas.
    For now, this is a pass-through since the processing functions already handle composition.
    
    Args:
        processed_image_path: Path to processed keychain image
        final_output_path: Path to save final 4x6 image
    """
    # In the original script, composition happens within process_fullcut and process_strips.
    # If you need to compose a pre-processed image onto canvas, implement that here.
    # For now, if the processed image is already a 4x6 canvas, just copy it.
    with Image.open(processed_image_path) as img:
        img = img.convert("RGB")
        img.save(final_output_path, "JPEG", quality=95)
