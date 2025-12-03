"""
File Watcher Utility
Watches the orders/incoming folder for new orders.
"""

from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from typing import Callable, Optional


class OrderFileHandler(FileSystemEventHandler):
    """
    Handles file system events for order files.
    """
    
    def __init__(self, callback: Optional[Callable] = None):
        self.callback = callback
    
    def on_created(self, event):
        """
        Called when a new file is created.
        """
        if not event.is_directory:
            # TODO: Check if it's a .json or .jpg file
            # TODO: Trigger callback if both files exist
            if self.callback:
                self.callback(event.src_path)


class FileWatcher:
    """
    Watches a directory for new order files.
    """
    
    def __init__(self, watch_path: Path, callback: Optional[Callable] = None):
        self.watch_path = Path(watch_path)
        self.callback = callback
        self.observer = None
        self.handler = OrderFileHandler(callback)
    
    def start(self):
        """
        Start watching the directory.
        """
        # TODO: Initialize Observer
        # TODO: Schedule handler
        # TODO: Start observer
        if not self.observer:
            self.observer = Observer()
            self.observer.schedule(self.handler, str(self.watch_path), recursive=False)
            self.observer.start()
    
    def stop(self):
        """
        Stop watching the directory.
        """
        # TODO: Stop observer
        if self.observer:
            self.observer.stop()
            self.observer.join()
            self.observer = None

