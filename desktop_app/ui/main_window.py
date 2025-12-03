"""
Main Window UI for Staff Desktop App
"""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTableWidget, QTableWidgetItem, QPushButton, QComboBox,
    QLabel, QMenuBar, QMenu, QSplitter, QHeaderView, QDialog, QMessageBox
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QPixmap, QImage
from pathlib import Path
import sys
import os
import shutil
import json
from datetime import datetime, timedelta

# Add parent directories to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from utils.order_loader import load_orders, Order
from utils.printing_helper import print_image
from image_processing.keychain import process_fullcut, process_strips
from desktop_app.ui.settings_window import SettingsWindow


class MainWindow(QMainWindow):
    """
    Main window showing order queue and controls.
    """
    
    def __init__(self, config_manager, config):
        super().__init__()
        self.config_manager = config_manager
        self.config = config
        self.all_orders = []  # All loaded orders
        self.filtered_orders = []  # Orders after filtering
        self.current_source_filter = "all"
        
        self.setWindowTitle("Memory Shop - Keychain Printer")
        self.setGeometry(100, 100, 1400, 900)
        
        self._setup_ui()
        self._load_orders()
        self._cleanup_old_archives()
    
    def _setup_ui(self):
        """
        Setup the main UI components.
        """
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        # Menu bar
        menubar = self.menuBar()
        settings_menu = menubar.addMenu("Settings")
        settings_action = settings_menu.addAction("Settings...")
        settings_action.triggered.connect(self.open_settings)
        
        # Top row: Source filter
        filter_layout = QHBoxLayout()
        filter_label = QLabel("Filter by Source:")
        filter_label.setStyleSheet("font-weight: bold;")
        self.source_filter = QComboBox()
        self.source_filter.addItems(["All", "Newbury", "Harvard", "Online"])
        self.source_filter.currentTextChanged.connect(self._on_filter_changed)
        filter_layout.addWidget(filter_label)
        filter_layout.addWidget(self.source_filter)
        filter_layout.addStretch()
        main_layout.addLayout(filter_layout)
        
        # Set initial filter based on default_source from config
        default_source = self.config.get('default_source', 'all')
        if default_source in ['newbury', 'harvard', 'online']:
            # Map code to display name
            source_map = {
                'newbury': 'Newbury',
                'harvard': 'Harvard',
                'online': 'Online'
            }
            display_name = source_map.get(default_source, 'All')
            index = self.source_filter.findText(display_name)
            if index >= 0:
                self.source_filter.setCurrentIndex(index)
        
        # Main content: Splitter for table and preview
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Left: Order table
        self.order_table = QTableWidget()
        self.order_table.setColumnCount(5)
        self.order_table.setHorizontalHeaderLabels(["Source", "Layout", "Name/Note", "Time", "Status"])
        self.order_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.order_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.order_table.setAlternatingRowColors(True)
        self.order_table.horizontalHeader().setStretchLastSection(True)
        self.order_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.order_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.order_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.order_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.order_table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        self.order_table.itemSelectionChanged.connect(self._on_selection_changed)
        splitter.addWidget(self.order_table)
        
        # Right: Preview panel
        preview_widget = QWidget()
        preview_layout = QVBoxLayout(preview_widget)
        preview_label = QLabel("Preview:")
        preview_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        preview_layout.addWidget(preview_label)
        
        self.preview_image = QLabel()
        self.preview_image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_image.setStyleSheet("border: 2px solid #ccc; background: #f5f5f5;")
        self.preview_image.setText("No image selected")
        self.preview_image.setMinimumSize(400, 400)
        preview_layout.addWidget(self.preview_image)
        preview_layout.addStretch()
        
        splitter.addWidget(preview_widget)
        splitter.setSizes([800, 500])  # Initial sizes
        
        main_layout.addWidget(splitter)
        
        # Bottom row: Action buttons
        button_layout = QHBoxLayout()
        
        self.print_complete_btn = QPushButton("Print & Complete")
        self.print_complete_btn.setStyleSheet("font-size: 14px; padding: 8px;")
        self.print_complete_btn.clicked.connect(self.print_and_complete)
        
        self.reprint_btn = QPushButton("Reprint")
        self.reprint_btn.setStyleSheet("font-size: 14px; padding: 8px;")
        self.reprint_btn.clicked.connect(self.reprint)
        
        self.skip_btn = QPushButton("Skip")
        self.skip_btn.setStyleSheet("font-size: 14px; padding: 8px;")
        self.skip_btn.clicked.connect(self.skip)
        
        self.refresh_btn = QPushButton("Refresh")
        self.refresh_btn.setStyleSheet("font-size: 14px; padding: 8px;")
        self.refresh_btn.clicked.connect(self.refresh_queue)
        
        button_layout.addWidget(self.print_complete_btn)
        button_layout.addWidget(self.reprint_btn)
        button_layout.addWidget(self.skip_btn)
        button_layout.addStretch()
        button_layout.addWidget(self.refresh_btn)
        
        main_layout.addLayout(button_layout)
    
    def _load_orders(self):
        """
        Load orders from the incoming folder.
        """
        incoming_folder = self.config.get('incoming_folder', 'orders/incoming')
        incoming_path = Path(incoming_folder)
        
        # Resolve relative paths from project root if needed
        if not incoming_path.is_absolute():
            project_root = Path(__file__).parent.parent.parent
            incoming_path = project_root / incoming_path
        
        self.all_orders = load_orders(incoming_path)
        self._apply_filter()
    
    def _apply_filter(self):
        """
        Apply source filter to orders and update table.
        """
        filter_text = self.source_filter.currentText().lower()
        
        if filter_text == "all":
            self.filtered_orders = self.all_orders.copy()
        else:
            self.filtered_orders = [o for o in self.all_orders if o.source.lower() == filter_text]
        
        self._populate_table()
    
    def _populate_table(self):
        """
        Populate the table with filtered orders.
        """
        self.order_table.setRowCount(len(self.filtered_orders))
        
        for row, order in enumerate(self.filtered_orders):
            # Source
            self.order_table.setItem(row, 0, QTableWidgetItem(order.source.capitalize()))
            
            # Layout
            self.order_table.setItem(row, 1, QTableWidgetItem(order.layout.capitalize()))
            
            # Name/Note
            name_note = order.name if order.name else "(No name)"
            if order.note:
                name_note += f" - {order.note}"
            self.order_table.setItem(row, 2, QTableWidgetItem(name_note))
            
            # Time
            time_str = order.order_created_at.strftime("%Y-%m-%d %H:%M:%S")
            self.order_table.setItem(row, 3, QTableWidgetItem(time_str))
            
            # Status
            self.order_table.setItem(row, 4, QTableWidgetItem(order.status))
        
        # Store order objects in table items for easy retrieval
        for row in range(self.order_table.rowCount()):
            for col in range(self.order_table.columnCount()):
                item = self.order_table.item(row, col)
                if item:
                    item.setData(Qt.ItemDataRole.UserRole, self.filtered_orders[row])
    
    def _on_filter_changed(self, text):
        """
        Handle source filter change.
        """
        # Prevent filter refresh from running before UI is fully initialized
        if not hasattr(self, "order_table"):
            return
        if not hasattr(self, "filtered_orders"):
            return
        
        self._apply_filter()
        # Clear selection when filter changes
        self.order_table.clearSelection()
        self.preview_image.setText("No image selected")
        self.preview_image.setPixmap(QPixmap())
    
    def _on_selection_changed(self):
        """
        Handle table selection change - update preview.
        """
        selected_rows = self.order_table.selectedIndexes()
        if not selected_rows:
            self.preview_image.setText("No image selected")
            self.preview_image.setPixmap(QPixmap())
            return
        
        # Get the order from the first selected item
        row = selected_rows[0].row()
        if row < len(self.filtered_orders):
            order = self.filtered_orders[row]
            self._update_preview(order)
    
    def _update_preview(self, order: Order):
        """
        Update preview panel with order image.
        """
        if not order.image_path.exists():
            self.preview_image.setText("Image file not found")
            return
        
        try:
            pixmap = QPixmap(str(order.image_path))
            if pixmap.isNull():
                self.preview_image.setText("Failed to load image")
                return
            
            # Scale to fit preview panel while maintaining aspect ratio
            scaled_pixmap = pixmap.scaled(
                self.preview_image.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            self.preview_image.setPixmap(scaled_pixmap)
        except Exception as e:
            self.preview_image.setText(f"Error loading image: {str(e)}")
    
    def _get_selected_order(self) -> Order | None:
        """
        Get the currently selected order.
        
        Returns:
            Selected Order object or None
        """
        selected_rows = self.order_table.selectedIndexes()
        if not selected_rows:
            return None
        
        row = selected_rows[0].row()
        if row < len(self.filtered_orders):
            return self.filtered_orders[row]
        return None
    
    def _get_printer_name(self, order: Order) -> str | None:
        """
        Get the printer name for an order based on config.
        
        Args:
            order: Order object
            
        Returns:
            Printer name or None if not configured
        """
        printer_mappings = self.config.get('printer_mappings', {})
        
        # Check if there's a mapping for this source
        if order.source in printer_mappings:
            return printer_mappings[order.source]
        
        # Use default printer
        default_printer = self.config.get('printer_name', '')
        return default_printer if default_printer else None
    
    def _process_and_print(self, order: Order, move_to_archive: bool = False) -> bool:
        """
        Process image and print it.
        
        Args:
            order: Order to process and print
            move_to_archive: Whether to move files to archive after successful print
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Get printer name
            printer_name = self._get_printer_name(order)
            if not printer_name:
                QMessageBox.warning(
                    self,
                    "No Printer Configured",
                    "Please configure a printer in Settings before printing."
                )
                return False
            
            # Get folder paths
            incoming_folder = self.config.get('incoming_folder', 'orders/incoming')
            incoming_path = Path(incoming_folder)
            if not incoming_path.is_absolute():
                project_root = Path(__file__).parent.parent.parent
                incoming_path = project_root / incoming_path
            
            # Create temp directory
            temp_dir = incoming_path / "_temp_print"
            temp_dir.mkdir(exist_ok=True)
            temp_image_path = temp_dir / f"{order.order_id}_print.jpg"
            
            # Process image based on layout
            if order.layout == "fullcut":
                process_fullcut(str(order.image_path), str(temp_image_path))
            elif order.layout == "strips":
                process_strips(str(order.image_path), str(temp_image_path))
            else:
                QMessageBox.warning(
                    self,
                    "Invalid Layout",
                    f"Unknown layout: {order.layout}"
                )
                return False
            
            # Print the image
            print_image(str(temp_image_path), printer_name)
            
            # If moving to archive, do that now
            if move_to_archive:
                self._move_to_archive(order)
            
            # Clean up temp file
            try:
                if temp_image_path.exists():
                    temp_image_path.unlink()
            except Exception as e:
                print(f"Warning: Could not delete temp file: {e}")
            
            return True
            
        except Exception as e:
            QMessageBox.critical(
                self,
                "Print Error",
                f"Failed to print order {order.order_id}:\n{str(e)}"
            )
            return False
    
    def _move_to_archive(self, order: Order):
        """
        Move order files to archive folder and update order paths.
        
        Args:
            order: Order to archive
        """
        try:
            archive_folder = self.config.get('archive_folder', 'orders/archive')
            archive_path = Path(archive_folder)
            if not archive_path.is_absolute():
                project_root = Path(__file__).parent.parent.parent
                archive_path = project_root / archive_path
            
            archive_path.mkdir(parents=True, exist_ok=True)
            
            # Move image file
            if order.image_path.exists():
                archive_image_path = archive_path / order.image_path.name
                shutil.move(str(order.image_path), str(archive_image_path))
                order.image_path = archive_image_path
            
            # Move JSON file
            if order.json_path.exists():
                archive_json_path = archive_path / order.json_path.name
                shutil.move(str(order.json_path), str(archive_json_path))
                order.json_path = archive_json_path
            
            # Update status
            order.status = "Completed"
            
        except Exception as e:
            raise Exception(f"Failed to move files to archive: {str(e)}")
    
    def _cleanup_old_archives(self):
        """
        Clean up old archived files based on auto_delete_minutes setting.
        """
        auto_delete_minutes = self.config.get('auto_delete_minutes', 0)
        if auto_delete_minutes <= 0:
            return
        
        try:
            archive_folder = self.config.get('archive_folder', 'orders/archive')
            archive_path = Path(archive_folder)
            if not archive_path.is_absolute():
                project_root = Path(__file__).parent.parent.parent
                archive_path = project_root / archive_path
            
            if not archive_path.exists():
                return
            
            cutoff_time = datetime.now() - timedelta(minutes=auto_delete_minutes)
            deleted_count = 0
            
            # Scan for JSON files
            for json_file in archive_path.glob('*.json'):
                try:
                    # Try to get order_created_at from JSON
                    with open(json_file, 'r') as f:
                        data = json.load(f)
                        created_at_str = data.get('order_created_at', '')
                        if created_at_str:
                            try:
                                file_time = datetime.fromisoformat(created_at_str)
                            except:
                                file_time = datetime.fromtimestamp(json_file.stat().st_mtime)
                        else:
                            file_time = datetime.fromtimestamp(json_file.stat().st_mtime)
                    
                    # If file is older than cutoff, delete it and its image
                    if file_time < cutoff_time:
                        json_file.unlink()
                        image_file = archive_path / f"{json_file.stem}.jpg"
                        if image_file.exists():
                            image_file.unlink()
                        deleted_count += 1
                except Exception as e:
                    print(f"Error cleaning up {json_file}: {e}")
            
            if deleted_count > 0:
                print(f"🧹 Cleaned up {deleted_count} old archived orders")
                
        except Exception as e:
            print(f"Error during archive cleanup: {e}")
    
    def refresh_queue(self):
        """
        Refresh the order queue from incoming folder.
        """
        self._load_orders()
        self._cleanup_old_archives()
    
    def print_and_complete(self):
        """
        Print selected order and move to archive.
        """
        order = self._get_selected_order()
        if not order:
            QMessageBox.information(
                self,
                "No Selection",
                "Please select an order from the table."
            )
            return
        
        if order.status == "Completed":
            reply = QMessageBox.question(
                self,
                "Order Already Completed",
                f"Order {order.order_id} is already completed. Reprint and move to archive?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply != QMessageBox.StandardButton.Yes:
                return
        
        # Process, print, and move to archive
        if self._process_and_print(order, move_to_archive=True):
            # Update table display
            self._populate_table()
            QMessageBox.information(
                self,
                "Success",
                f"Order {order.order_id} printed and moved to archive."
            )
    
    def reprint(self):
        """
        Reprint selected order without archiving.
        """
        order = self._get_selected_order()
        if not order:
            QMessageBox.information(
                self,
                "No Selection",
                "Please select an order from the table."
            )
            return
        
        # Process and print, but don't move to archive
        # If order is already completed and in archive, we can still print from archive
        if self._process_and_print(order, move_to_archive=False):
            QMessageBox.information(
                self,
                "Reprinted",
                f"Order {order.order_id} has been reprinted."
            )
    
    def skip(self):
        """
        Skip selected order (mark as skipped, but don't move files).
        """
        order = self._get_selected_order()
        if not order:
            QMessageBox.information(
                self,
                "No Selection",
                "Please select an order from the table."
            )
            return
        
        # Just update status to "Skipped"
        order.status = "Skipped"
        self._populate_table()
        QMessageBox.information(
            self,
            "Skipped",
            f"Order {order.order_id} marked as skipped."
        )
    
    def open_settings(self):
        """
        Open settings window and reload config after changes.
        """
        settings_window = SettingsWindow(self, self.config_manager)
        if settings_window.exec() == QDialog.DialogCode.Accepted:
            # Reload config after settings are saved
            self.config = self.config_manager.load_config()
            # Reload orders in case folder paths changed
            self._load_orders()
