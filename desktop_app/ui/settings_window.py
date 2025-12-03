"""
Settings Window UI
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QComboBox, QSpinBox,
    QFileDialog, QCheckBox, QGroupBox
)
from PyQt6.QtCore import Qt
from pathlib import Path
import sys
import os

# Add parent directories to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from config.config_manager import ConfigManager


class SettingsWindow(QDialog):
    """
    Settings dialog for configuring the application.
    """
    
    def __init__(self, parent=None, config_manager: ConfigManager = None):
        super().__init__(parent)
        self.config_manager = config_manager or ConfigManager()
        self.config = self.config_manager.load_config()
        
        self.setWindowTitle("Settings")
        self.setModal(True)
        self.resize(600, 700)
        
        self._setup_ui()
        self._load_current_config()
    
    def _setup_ui(self):
        """
        Setup the settings UI components.
        """
        layout = QVBoxLayout(self)
        
        # Incoming folder
        incoming_group = QGroupBox("Incoming Folder")
        incoming_layout = QHBoxLayout()
        self.incoming_folder_edit = QLineEdit()
        self.incoming_folder_edit.setReadOnly(True)
        incoming_browse_btn = QPushButton("Browse...")
        incoming_browse_btn.clicked.connect(self.select_incoming_folder)
        incoming_layout.addWidget(self.incoming_folder_edit)
        incoming_layout.addWidget(incoming_browse_btn)
        incoming_group.setLayout(incoming_layout)
        layout.addWidget(incoming_group)
        
        # Archive folder
        archive_group = QGroupBox("Archive Folder")
        archive_layout = QHBoxLayout()
        self.archive_folder_edit = QLineEdit()
        self.archive_folder_edit.setReadOnly(True)
        archive_browse_btn = QPushButton("Browse...")
        archive_browse_btn.clicked.connect(self.select_archive_folder)
        archive_layout.addWidget(self.archive_folder_edit)
        archive_layout.addWidget(archive_browse_btn)
        archive_group.setLayout(archive_layout)
        layout.addWidget(archive_group)
        
        # Printer name
        printer_group = QGroupBox("Printer")
        printer_layout = QVBoxLayout()
        printer_label = QLabel("Printer Name:")
        self.printer_combo = QComboBox()
        # TODO: Populate with actual installed printers on Windows
        # For now, use a line edit as fallback
        self.printer_edit = QLineEdit()
        self.printer_edit.setPlaceholderText("Enter printer name or select from list")
        printer_layout.addWidget(printer_label)
        printer_layout.addWidget(self.printer_combo)
        printer_layout.addWidget(self.printer_edit)
        printer_group.setLayout(printer_layout)
        layout.addWidget(printer_group)
        
        # Default source
        default_source_group = QGroupBox("Default Source")
        default_source_layout = QVBoxLayout()
        default_source_label = QLabel("Default Source Filter:")
        self.default_source_combo = QComboBox()
        self.default_source_combo.addItems(["all", "newbury", "harvard", "online"])
        default_source_layout.addWidget(default_source_label)
        default_source_layout.addWidget(self.default_source_combo)
        default_source_group.setLayout(default_source_layout)
        layout.addWidget(default_source_group)
        
        # Allowed sources
        allowed_sources_group = QGroupBox("Allowed Sources")
        allowed_sources_layout = QVBoxLayout()
        self.newbury_checkbox = QCheckBox("Newbury")
        self.harvard_checkbox = QCheckBox("Harvard")
        self.online_checkbox = QCheckBox("Online")
        allowed_sources_layout.addWidget(self.newbury_checkbox)
        allowed_sources_layout.addWidget(self.harvard_checkbox)
        allowed_sources_layout.addWidget(self.online_checkbox)
        allowed_sources_group.setLayout(allowed_sources_layout)
        layout.addWidget(allowed_sources_group)
        
        # Auto-delete minutes
        auto_delete_group = QGroupBox("Auto-Delete")
        auto_delete_layout = QVBoxLayout()
        auto_delete_label = QLabel("Auto-delete printed files after (minutes):")
        self.auto_delete_spinbox = QSpinBox()
        self.auto_delete_spinbox.setMinimum(0)
        self.auto_delete_spinbox.setMaximum(1440)  # 24 hours max
        self.auto_delete_spinbox.setSuffix(" minutes")
        auto_delete_layout.addWidget(auto_delete_label)
        auto_delete_layout.addWidget(self.auto_delete_spinbox)
        auto_delete_group.setLayout(auto_delete_layout)
        layout.addWidget(auto_delete_group)
        
        layout.addStretch()
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        save_btn = QPushButton("Save")
        save_btn.setDefault(True)
        save_btn.clicked.connect(self.save_settings)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.cancel_settings)
        
        button_layout.addWidget(save_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)
    
    def _load_current_config(self):
        """
        Load current config values into UI fields.
        """
        self.incoming_folder_edit.setText(self.config.get('incoming_folder', 'orders/incoming'))
        self.archive_folder_edit.setText(self.config.get('archive_folder', 'orders/archive'))
        
        printer_name = self.config.get('printer_name', '')
        if printer_name:
            self.printer_edit.setText(printer_name)
            # Try to find in combo box
            index = self.printer_combo.findText(printer_name)
            if index >= 0:
                self.printer_combo.setCurrentIndex(index)
        
        default_source = self.config.get('default_source', 'all')
        index = self.default_source_combo.findText(default_source)
        if index >= 0:
            self.default_source_combo.setCurrentIndex(index)
        
        allowed_sources = self.config.get('allowed_sources', [])
        self.newbury_checkbox.setChecked('newbury' in allowed_sources)
        self.harvard_checkbox.setChecked('harvard' in allowed_sources)
        self.online_checkbox.setChecked('online' in allowed_sources)
        
        auto_delete = self.config.get('auto_delete_minutes', 60)
        self.auto_delete_spinbox.setValue(auto_delete)
    
    def select_incoming_folder(self):
        """
        Open folder dialog for incoming folder.
        """
        current_path = self.incoming_folder_edit.text()
        folder = QFileDialog.getExistingDirectory(
            self,
            "Select Incoming Folder",
            current_path if current_path else str(Path.home())
        )
        if folder:
            self.incoming_folder_edit.setText(folder)
    
    def select_archive_folder(self):
        """
        Open folder dialog for archive folder.
        """
        current_path = self.archive_folder_edit.text()
        folder = QFileDialog.getExistingDirectory(
            self,
            "Select Archive Folder",
            current_path if current_path else str(Path.home())
        )
        if folder:
            self.archive_folder_edit.setText(folder)
    
    def save_settings(self):
        """
        Save settings to config file.
        """
        # Build config dict from UI fields
        config = {
            "incoming_folder": self.incoming_folder_edit.text(),
            "archive_folder": self.archive_folder_edit.text(),
            "default_source": self.default_source_combo.currentText(),
            "allowed_sources": [],
            "printer_name": "",
            "printer_mappings": self.config.get('printer_mappings', {}),
            "auto_delete_minutes": self.auto_delete_spinbox.value()
        }
        
        # Get printer name (prefer combo, fallback to edit)
        if self.printer_combo.currentText():
            config["printer_name"] = self.printer_combo.currentText()
        else:
            config["printer_name"] = self.printer_edit.text()
        
        # Get allowed sources from checkboxes
        if self.newbury_checkbox.isChecked():
            config["allowed_sources"].append("newbury")
        if self.harvard_checkbox.isChecked():
            config["allowed_sources"].append("harvard")
        if self.online_checkbox.isChecked():
            config["allowed_sources"].append("online")
        
        # Validate required fields
        if not config["incoming_folder"]:
            # Show error message
            return
        
        if not config["archive_folder"]:
            # Show error message
            return
        
        # Save config
        try:
            self.config_manager.save_config(config)
            self.accept()
        except Exception as e:
            # TODO: Show error dialog
            print(f"Error saving settings: {e}")
    
    def cancel_settings(self):
        """
        Cancel and close settings without saving.
        """
        self.reject()
