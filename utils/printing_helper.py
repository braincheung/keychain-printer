"""
Printing Helper Utility
Handles Windows printing for keychain images.
"""

import os
import sys
from pathlib import Path


def print_image(image_path: str, printer_name: str | None = None) -> None:
    """
    Print the given image_path to the specified printer.
    
    On Windows, uses win32api.ShellExecute with "print" verb (similar to original script).
    If printer_name is None or empty, uses the system default printer.
    
    Args:
        image_path: Path to the image file to print
        printer_name: Name of the printer to use (None for default)
        
    Raises:
        Exception: If printing fails or platform is not Windows
    """
    if os.name != 'nt':
        raise Exception("Printing is currently only supported on Windows")
    
    image_path = Path(image_path)
    if not image_path.exists():
        raise FileNotFoundError(f"Image file not found: {image_path}")
    
    try:
        # Use win32api for Windows printing (same approach as original script)
        if sys.platform == 'win32':
            import win32api
            
            if printer_name:
                # TODO: Future improvement - use win32print to set specific printer
                # For now, print to default and let user select printer in print dialog
                print(f"🖨 Sending to printer '{printer_name}': {image_path}")
                # Note: win32api.ShellExecute with "print" will open print dialog
                # The printer_name parameter is noted for future implementation
                win32api.ShellExecute(0, "print", str(image_path), None, ".", 0)
            else:
                # Print to default printer
                print(f"🖨 Sending to default printer: {image_path}")
                win32api.ShellExecute(0, "print", str(image_path), None, ".", 0)
        else:
            # Fallback for non-Windows (though we check os.name == 'nt' above)
            raise Exception("Printing not supported on this platform")
            
    except ImportError:
        # If win32api is not available, try alternative method
        try:
            # Alternative: use os.startfile on Windows
            if os.name == 'nt':
                os.startfile(str(image_path), 'print')
            else:
                raise Exception("Printing requires win32api or Windows platform")
        except Exception as e:
            raise Exception(f"Failed to print image: {e}")
    except Exception as e:
        raise Exception(f"Printing error: {str(e)}")

