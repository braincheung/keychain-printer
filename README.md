# Keychain Photo Printing System

Complete system for Memory Shop keychain photo printing with customer upload web app and staff desktop management application.

## Project Structure

```
keychain-printer/
├── web_app/              # Customer upload web application
│   ├── server.py        # Flask/FastAPI server
│   ├── templates/       # HTML templates
│   └── static/          # Static assets
├── desktop_app/         # Staff desktop application (PyQt6)
│   ├── main.py         # Main entry point
│   └── ui/             # UI modules
│       ├── main_window.py
│       └── settings_window.py
├── image_processing/    # Image processing module
│   └── keychain.py     # Processing functions
├── config/             # Configuration management
│   └── config_manager.py
├── utils/              # Utility modules
│   ├── file_watcher.py
│   └── order_loader.py
└── orders/             # Order storage
    ├── incoming/       # New orders
    └── archive/        # Completed orders
```

## Features

### Part 1: Customer Upload Web App
- Mobile-friendly upload interface
- Layout selection (fullcut or strips)
- Photo upload from camera or gallery
- Optional name/note fields
- Order saved to `orders/incoming/`

### Part 2: Staff Desktop App
- Order queue management
- Source filtering (Newbury/Harvard/Online)
- Image preview
- Print & Complete workflow
- Reprint and Skip functionality
- Configurable settings

### Part 3: Image Processing
- Fullcut layout processing
- Strips layout processing (354 x 841)
- 4x6 composition for Canon Selphy CP1500

### Part 4: Printing Flow
- Automatic image processing
- Windows printer integration
- Archive management
- Auto-delete functionality

## Installation

### Web App Dependencies
```bash
pip install flask
```

### Desktop App Dependencies
```bash
pip install PyQt6 watchdog
```

### Image Processing Dependencies
```bash
pip install Pillow
```

## Configuration

Configuration is stored at:
- Windows: `%APPDATA%/MemoryShopKeychain/config.json`
- macOS/Linux: `~/.config/MemoryShopKeychain/config.json`

## Usage

### Starting the Web App
```bash
cd web_app
python server.py
```

### Starting the Desktop App
```bash
cd desktop_app
python main.py
```

## Next Steps

The project structure has been created with placeholder functions. Next steps:
1. Implement web app upload functionality
2. Implement desktop app UI and order management
3. Implement image processing functions
4. Implement printing workflow

