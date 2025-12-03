"""
Staff Desktop App - Main Entry Point
PyQt6 application for managing and printing keychain orders.
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from PyQt6.QtWidgets import QApplication
from config.config_manager import ConfigManager
from desktop_app.ui.main_window import MainWindow
from desktop_app.ui.location_dialog import LocationDialog


def main():
    """
    Main entry point for the desktop application.
    """
    app = QApplication(sys.argv)
    
    # Load configuration
    config_manager = ConfigManager()
    config = config_manager.load_config()
    
    # Show location selection dialog at startup
    location_dialog = LocationDialog()
    if location_dialog.exec() != LocationDialog.DialogCode.Accepted:
        # User cancelled or closed dialog - exit gracefully
        sys.exit(0)
    
    # Get selected location
    location_code = location_dialog.get_location()
    if not location_code:
        # No location selected - exit
        sys.exit(0)
    
    # Map location code to display name
    location_names = {
        "newbury": "Newbury",
        "harvard": "Harvard",
        "online": "Online"
    }
    location_name = location_names.get(location_code, "Online")
    
    # Update config with selected location
    config["default_source"] = location_code
    config["allowed_sources"] = [location_code]  # For now, only allow this one location
    config["location_name"] = location_name  # Store display name
    
    # Save updated config
    try:
        config_manager.save_config(config)
    except Exception as e:
        print(f"Warning: Could not save location to config: {e}")
        # Continue anyway - config is updated in memory
    
    # Ensure web_port is in config
    if "web_port" not in config:
        config["web_port"] = 5001
    
    # Start embedded Flask server in background
    port = config.get("web_port", 5001)
    try:
        from web_app.embedded_server import start_server_in_background
        start_server_in_background(port=port)
    except Exception as e:
        print(f"Warning: Could not start embedded web server on port {port}: {e}")
        # Continue anyway - desktop app can still work without web server
    
    # TODO: Initialize file watcher (for future auto-refresh)
    # TODO: Setup printer connection (for future printing)
    
    # Create and show main window with updated config
    window = MainWindow(config_manager, config)
    window.show()
    
    sys.exit(app.exec())


if __name__ == '__main__':
    main()

