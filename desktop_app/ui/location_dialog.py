"""
Location Selection Dialog
Shown at startup to select the store location.
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QComboBox, QPushButton
)
from PyQt6.QtCore import Qt


class LocationDialog(QDialog):
    """
    Dialog for selecting store location at startup.
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.selected_location = None
        
        self.setWindowTitle("Select Location")
        self.setModal(True)
        self.resize(350, 150)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.MSWindowsFixedSizeDialogHint)
        
        self._setup_ui()
    
    def _setup_ui(self):
        """
        Setup the location selection UI.
        """
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        
        # Label
        label = QLabel("Select your location:")
        label.setStyleSheet("font-size: 14px; font-weight: bold;")
        layout.addWidget(label)
        
        # Combo box
        self.location_combo = QComboBox()
        self.location_combo.addItems(["Newbury", "Harvard", "Online"])
        self.location_combo.setStyleSheet("font-size: 14px; padding: 8px;")
        layout.addWidget(self.location_combo)
        
        layout.addStretch()
        
        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        ok_btn = QPushButton("OK")
        ok_btn.setDefault(True)
        ok_btn.setStyleSheet("font-size: 14px; padding: 8px 20px;")
        ok_btn.clicked.connect(self.accept_location)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setStyleSheet("font-size: 14px; padding: 8px 20px;")
        cancel_btn.clicked.connect(self.reject)
        
        button_layout.addWidget(ok_btn)
        button_layout.addWidget(cancel_btn)
        layout.addLayout(button_layout)
    
    def accept_location(self):
        """
        Handle OK button click - set selected location and accept dialog.
        """
        location_text = self.location_combo.currentText()
        
        # Map display name to code
        location_map = {
            "Newbury": "newbury",
            "Harvard": "harvard",
            "Online": "online"
        }
        
        self.selected_location = location_map.get(location_text, "online")
        self.accept()
    
    def get_location(self) -> str | None:
        """
        Get the selected location code.
        
        Returns:
            Location code ("newbury", "harvard", "online") or None if cancelled
        """
        return self.selected_location

