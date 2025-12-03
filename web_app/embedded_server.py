"""
Embedded Flask Server Helper
Starts the Flask upload server in a background thread for the desktop app.
"""

from threading import Thread
from typing import Optional
import sys
from pathlib import Path

# Add project root to path for imports (in case called from desktop_app)
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import the Flask app from server.py
from web_app.server import app

# Track if server is already running
_server_thread: Optional[Thread] = None


def start_server_in_background(port: int = 5001) -> Optional[Thread]:
    """
    Starts the Flask app from web_app.server in a background thread.
    
    Args:
        port: Port number to run the server on (default: 5001)
        
    Returns:
        Thread object if started successfully, None if already running or if start fails.
        
    Note:
        Uses debug=False and use_reloader=False to prevent auto-restart issues
        when running in a background thread.
    """
    global _server_thread
    
    # Check if server is already running
    if _server_thread is not None and _server_thread.is_alive():
        print(f"Web server is already running on port {port}")
        return None
    
    def run_server():
        """Run the Flask app in this thread."""
        try:
            app.run(
                debug=False,
                host='0.0.0.0',
                port=port,
                use_reloader=False,
                threaded=True
            )
        except Exception as e:
            print(f"Error in Flask server thread: {e}")
    
    try:
        # Create and start the thread
        _server_thread = Thread(target=run_server, daemon=True, name="FlaskServerThread")
        _server_thread.start()
        
        print(f"✓ Flask upload server started in background on port {port}")
        return _server_thread
        
    except Exception as e:
        print(f"Failed to start Flask server: {e}")
        _server_thread = None
        return None

