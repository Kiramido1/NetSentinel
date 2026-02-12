"""
NetSentinel Setup and Installation Guide

This file provides step-by-step instructions for setting up the NetSentinel application.
"""

# ============================================================================
# INSTALLATION GUIDE FOR NETSSENTINEL
# ============================================================================

# STEP 1: INSTALL PYTHON
# ============================================================================
# Download Python 3.8+ from https://www.python.org
# 
# On Windows:
#   1. Run installer
#   2. CHECK "Add Python to PATH"
#   3. Click "Install Now"
# 
# Verify installation:
#   python --version


# STEP 2: SETUP VIRTUAL ENVIRONMENT (OPTIONAL BUT RECOMMENDED)
# ============================================================================
# Navigate to project directory and create virtual environment:
# 
#   cd "path/to/NetSentinel/GUI"
#   python -m venv venv
# 
# Activate virtual environment:
# 
# Windows:
#   venv\Scripts\activate
# 
# Linux/macOS:
#   source venv/bin/activate


# STEP 3: INSTALL DEPENDENCIES
# ============================================================================
# Install required packages:
# 
#   pip install -r requirements.txt
# 
# Required packages:
#   - customtkinter: Modern GUI framework
#   - matplotlib: Graph plotting
#   - pyserial: Serial communication
# 
# Installation may take 1-2 minutes depending on internet speed.


# STEP 4: USB DRIVER SETUP
# ============================================================================
# Windows:
#   1. Connect ESP8266 via USB
#   2. Windows will auto-detect most drivers
#   3. If not detected, install CH340 driver from:
#      https://github.com/nodemcu/ch340g-ch341g-isp-tool
#   4. Check Device Manager for COM port
# 
# Linux:
#   # Give user access to serial ports:
#   sudo usermod -a -G dialout $USER
#   sudo usermod -a -G uucp $USER
#   # Logout and login for changes to take effect
# 
# macOS:
#   # No additional drivers needed for most boards
#   # Check /dev/tty.usbserial* for port


# STEP 5: RUN APPLICATION
# ============================================================================
# 
# From project directory:
#   python NetSentinel.py
# 
# Or if using venv:
#   venv\Scripts\python.exe NetSentinel.py  (Windows)
#   source venv/bin/activate && python NetSentinel.py  (Linux/macOS)


# STEP 6: INITIAL CONFIGURATION
# ============================================================================
# 
# First time setup:
#   1. Application creates netssentinel_config.json automatically
#   2. Select COM port from dropdown (e.g., COM3, COM4)
#   3. Click "Refresh" button to scan for ports
#   4. Click "Connect" button
#   5. Status indicator should turn green when connected
# 
# If connection fails:
#   - Verify COM port is correct (check Device Manager)
#   - Check device is powered on and USB cable connected
#   - Verify device firmware is updated
#   - Try different USB port
#   - Use Mock Mode for testing


# STEP 7: FIRST TIME USE
# ============================================================================
# 
# 1. Select Defense Mode (default)
# 2. Wait for device to be ready (check LED status)
# 3. View test data using Mock Mode if device not available
# 4. Export logs to verify functionality
# 5. Read README.md for detailed feature documentation


# TROUBLESHOOTING
# ============================================================================

COMMON_ISSUES = {
    "Port not showing in dropdown": [
        "Restart application",
        "Check USB cable connection",
        "Check Device Manager for COM port",
        "Install CH340 driver if needed",
        "Try different USB port",
    ],
    
    "Connection refused": [
        "Verify COM port number",
        "Ensure device is powered on",
        "Check baud rate (should be 115200)",
        "Reset device with power cycle",
        "Try Mock Mode for testing",
    ],
    
    "No data appearing in console": [
        "Check device is in correct mode",
        "Verify serial communication works",
        "Try sending STATUS command",
        "Check if device is transmitting data",
        "Use Mock Mode to verify GUI",
    ],
    
    "Application crashes": [
        "Check Python version (3.8+)",
        "Verify all dependencies installed: pip install -r requirements.txt",
        "Check logs for error messages",
        "Try Mock Mode first",
        "Restart computer and try again",
    ],
    
    "Slow or laggy UI": [
        "Reduce console log limit in config",
        "Close other resource-heavy apps",
        "Check system resources",
        "Disable graph updates if needed",
        "Reduce max_log_entries in config.json",
    ],
}


# CONFIGURATION FILE
# ============================================================================
# 
# File: netssentinel_config.json
# Location: Same directory as NetSentinel.py
# 
# Customize these settings:
# {
#     "last_com_port": "COM3",           # Default COM port
#     "baud_rate": 115200,               # Serial baud rate
#     "theme": "dark",                   # UI theme
#     "auto_connect": false,             # Auto-connect on startup
#     "log_file_path": "./logs",         # Export log directory
#     "max_log_entries": 1000,           # Max logs in memory
#     "enable_sound_alerts": true,       # Sound on alerts
#     "window_width": 1400,              # Window width
#     "window_height": 900,              # Window height
#     "enable_stats": true               # Enable statistics
# }


# SYSTEM REQUIREMENTS
# ============================================================================

SYSTEM_REQUIREMENTS = {
    "Operating System": ["Windows 7+", "Linux (Ubuntu 18.04+)", "macOS 10.12+"],
    "Python": "3.8 or higher",
    "RAM": "4 GB minimum",
    "Storage": "100 MB (with dependencies)",
    "Display": "1280x720 minimum resolution",
    "USB": "USB 2.0 or higher",
}


# FEATURES VERIFICATION CHECKLIST
# ============================================================================

VERIFICATION_CHECKLIST = [
    ("Device Connection", "Can connect/disconnect successfully"),
    ("Mode Switching", "Can toggle between Defense and Attack modes"),
    ("Defense Mode", "Displays deauth attack alerts"),
    ("Attack Mode", "Can start/stop attacks with confirmation"),
    ("Console Logging", "Messages appear with timestamps and colors"),
    ("Log Filtering", "Search functionality filters logs correctly"),
    ("Statistics", "Cards update with current metrics"),
    ("Graph Display", "Packet rate graph shows live data"),
    ("Data Export", "Can export logs in CSV and TXT formats"),
    ("Mock Mode", "Testing works without device"),
    ("Configuration", "Settings persist between sessions"),
    ("Error Handling", "Graceful handling of disconnections"),
]


# ESP8266 DEVICE SETUP
# ============================================================================
# 
# Ensure your ESP8266 device:
# 1. Has firmware flashed with NetSentinel code
# 2. Is configured to run at 115200 baud rate
# 3. Sends properly formatted serial messages
# 4. Listens for commands starting with "SET_MODE", "START_ATTACK", etc.
# 5. Sends status updates when requested
# 
# Device command format examples:
#   - Input:  "SET_MODE DEFENSE"
#   - Output: "MODE_CHANGED:DEFENSE"
#   
#   - Input:  "START_ATTACK DEAUTH"
#   - Output: "ATTACK_STARTED"
#   
#   - Input:  "STATUS"
#   - Output: "STATUS:MODE=DEFENSE:RUNNING=false"


# PERFORMANCE OPTIMIZATION
# ============================================================================

OPTIMIZATION_TIPS = [
    "Reduce max_log_entries if application is slow (1000 is default)",
    "Disable graph updates if not needed (modify GUI code)",
    "Close unnecessary background applications",
    "Ensure adequate system RAM available",
    "Update to latest Python version",
    "Keep customtkinter updated: pip install --upgrade customtkinter",
]


# SECURITY CONSIDERATIONS
# ============================================================================
# 
# • Only run attack mode on networks you own or have explicit permission
# • Unauthorized network access is illegal in most jurisdictions
# • Keep device firmware updated
# • Don't modify serial commands without understanding impact
# • Secure physical access to device
# • Review all logs before sharing
# • Use strong WiFi passwords on test networks


# FILE STRUCTURE AFTER INSTALLATION
# ============================================================================
# 
# NetSentinel/
# ├── GUI/
# │   ├── NetSentinel.py          (Main application - RUN THIS)
# │   ├── config.py               (Configuration and colors)
# │   ├── serial_handler.py       (Device communication)
# │   ├── data_logger.py          (Logging and statistics)
# │   ├── requirements.txt        (Python dependencies)
# │   ├── README.md               (User documentation)
# │   ├── INSTALL.py              (This file)
# │   ├── netssentinel_config.json (Auto-created on first run)
# │   ├── logs/                   (Auto-created for exports)
# │   └── .venv/                  (Virtual environment - optional)
# 
# Total size: ~150 MB with dependencies


# GETTING HELP
# ============================================================================
# 
# 1. Read README.md for feature documentation
# 2. Press F1 in application for built-in help
# 3. Check troubleshooting section above
# 4. Verify device firmware matches expected format
# 5. Test with Mock Mode to isolate issues
# 6. Check system logs for Python errors


# SUCCESS INDICATORS
# ============================================================================
# 
# When running successfully:
# ✓ Application window opens without errors
# ✓ Status indicator animates (pulsing green when connected)
# ✓ COM port dropdown shows available ports
# ✓ Console displays welcome/status messages
# ✓ Mode badge displays current mode
# ✓ Statistics cards show values
# ✓ Graph area is visible and ready
# ✓ All buttons are clickable
# 
# Connection successful:
# ✓ Green indicator (connected)
# ✓ Connect button changes to "Disconnect"
# ✓ Console shows "Device connected successfully"
# ✓ Status bar shows "Status: CONNECTED"


# NEXT STEPS AFTER INSTALLATION
# ============================================================================
# 
# 1. Complete system requirements check
# 2. Install all dependencies
# 3. Set up USB drivers
# 4. Verify device connection
# 5. Test with Mock Mode
# 6. Read feature documentation
# 7. Test actual device connection
# 8. Verify all features working
# 9. Customize configuration as needed
# 10. Review security and legal considerations


print(__doc__)
