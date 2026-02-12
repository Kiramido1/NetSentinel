"""
QUICK START GUIDE - NetSentinel WiFi Security Monitor
======================================================

Get up and running in 5 minutes!
"""

# ============================================================================
# QUICK START - 5 MINUTES TO LAUNCH
# ============================================================================

# 1. INSTALL DEPENDENCIES (2 minutes)
# ============================================================================
# Open terminal/command prompt in the NetSentinel/GUI directory and run:
#
#   pip install -r requirements.txt
#
# This installs:
#   - customtkinter (modern GUI)
#   - matplotlib (graphs)
#   - pyserial (serial communication)
#

# 2. CONNECT DEVICE (1 minute)
# ============================================================================
# a) Connect ESP8266 to computer via USB cable
# b) Wait for driver installation (Windows auto-installs most drivers)
# c) If drivers don't auto-install, install CH340 from:
#    https://github.com/nodemcu/ch340g-ch341g-isp-tool
#

# 3. LAUNCH APPLICATION (30 seconds)
# ============================================================================
# Run one of these commands:
#
# Windows:
#   python NetSentinel.py
#   OR double-click launch.bat
#
# Linux/macOS:
#   python3 NetSentinel.py
#   OR bash launch.sh
#

# 4. CONNECT TO DEVICE (1 minute)
# ============================================================================
# a) In the GUI:
#    - Select your COM port from the dropdown (e.g., COM3, COM4)
#    - Click the "Refresh" button if port not visible
#    - Click "Connect" button
#
# b) Look for success indicators:
#    ✓ Status indicator turns green
#    ✓ "Connect" button changes to "Disconnect"
#    ✓ Console shows "Device connected successfully"
#    ✓ Status bar shows "Status: CONNECTED"
#

# 5. START MONITORING (30 seconds)
# ============================================================================
# a) Defense Mode (default):
#    - Device automatically monitors for deauth attacks
#    - Red alerts appear when attacks detected
#    - View statistics in the right panel
#
# b) Attack Mode (with authorization):
#    - Click "💣 ATTACK" button
#    - Select attack type: Deauthentication or Beacon Flood
#    - Click "▶ START" to begin simulation
#    - Watch packet rate graph update in real-time
#    - Click "⬛ STOP" to end attack
#

# ============================================================================
# FIRST TIME SETUP - DETAILED STEPS
# ============================================================================

SETUP_STEPS = """
Step 1: Verify Python Installation
   Command: python --version
   Should show: Python 3.8 or higher

Step 2: Install Dependencies
   Command: pip install -r requirements.txt
   Wait for: "Successfully installed..." message

Step 3: Prepare Device
   - Connect ESP8266 via USB to computer
   - Verify USB cable is working
   - Device should power on (check LED)
   - Wait 2-3 seconds for driver initialization

Step 4: Identify COM Port
   Windows:
     - Open Device Manager (Win+R, devmgmt.msc)
     - Look under "Ports (COM & LPT)"
     - Note the COM port (e.g., COM3, COM4)
   
   Linux:
     - Open terminal
     - Type: ls /dev/tty.usb* (macOS) or ls /dev/ttyUSB* (Linux)
     - Note the port name

Step 5: Launch Application
   Command: python NetSentinel.py
   Wait for: GUI window to appear

Step 6: Connect in GUI
   - Locate COM port dropdown (top of window)
   - Select correct COM port
   - Click "Refresh" button if unsure
   - Click "Connect" button
   - Wait for status indicator to turn green

Step 7: Verify Connection
   Look for these success indicators:
   ✓ Green pulsing dot (status indicator)
   ✓ "Disconnect" button (was "Connect")
   ✓ "Status: CONNECTED" in status bar
   ✓ Console messages from device

Step 8: Test Features
   - Click "🔍 STATUS" to query device
   - Select "DEFENSE" mode (default)
   - View console for device messages
   - Check statistics cards for updates
"""

# ============================================================================
# COMMON SCENARIOS
# ============================================================================

SCENARIOS = {
    "Scenario 1: Testing Without Device (Mock Mode)":
    """
    Use case: Test application features without ESP8266
    
    Steps:
    1. Launch NetSentinel.py
    2. Click "⚙️ MOCK MODE" button
    3. Message appears: "MOCK MODE: ON"
    4. Select any COM port (not used in mock mode)
    5. Click "Connect"
    6. Connection succeeds, mock data appears
    7. All features work with simulated data
    
    Benefits:
    - Test GUI and features immediately
    - No hardware required
    - Verify app functionality before device testing
    """,
    
    "Scenario 2: Monitor for WiFi Attacks (Defense Mode)":
    """
    Use case: Real-time detection of deauthentication attacks
    
    Steps:
    1. Connect device as described above
    2. Device defaults to DEFENSE mode
    3. Leave application running
    4. Monitor console for attack alerts
    5. Red "ALERT" messages indicate attacks detected
    6. Statistics update automatically
    7. Export logs when done: Click "💾 EXPORT"
    
    Expected output:
    [14:32:15] ALERT: DEAUTH_DETECTED:BSSID=AA:BB:CC:DD:EE:FF
    [14:32:20] ALERT: DEAUTH_DETECTED:BSSID=11:22:33:44:55:66
    [14:32:25] INFO: Attacks detected counter increases
    """,
    
    "Scenario 3: Run Attack Simulation (Attack Mode)":
    """
    Use case: Test network resilience with controlled attacks
    
    ⚠️  REQUIRES AUTHORIZATION - ONLY TEST AUTHORIZED NETWORKS!
    
    Steps:
    1. Connect device in DEFENSE mode first
    2. Click "💣 ATTACK" button
    3. Confirmation dialog appears - click "Yes"
    4. Attack controls appear on left panel
    5. Select attack type:
       - Deauthentication (disconnect clients)
       - Beacon Flood (broadcast fake networks)
    6. Click "▶ START"
    7. Confirmation dialog - click "Yes"
    8. Console shows: "ATTACK_STARTED"
    9. Packet rate graph updates in real-time
    10. Right panel shows increasing packet count
    11. Click "⬛ STOP" when done
    12. Console shows: "ATTACK_STOPPED"
    13. View statistics of attack
    
    Safety Features:
    - Confirmation dialogs prevent accidental activation
    - Legal warning displayed
    - Only works when authorized (in attack mode)
    - Status clearly indicates ongoing attack
    """,
    
    "Scenario 4: Export and Analyze Data":
    """
    Use case: Save session data for analysis or reporting
    
    Steps:
    1. Let application run and collect data
    2. Click "💾 EXPORT" button
    3. Format selection dialog:
       - "Yes" for CSV (spreadsheet format)
       - "No" for TXT (plain text format)
    4. Choose save location in file dialog
    5. Click "Save"
    6. Success message shows file path
    7. Exported file contains:
       - Timestamps
       - Log levels (INFO, ALERT, WARNING, ERROR)
       - Complete message text
    
    File naming: netssentinel_YYYYMMDD_HHMMSS.csv/txt
    Example: netssentinel_20240115_143215.csv
    """,
}

# ============================================================================
# KEYBOARD SHORTCUTS (HIDDEN FEATURES)
# ============================================================================

SHORTCUTS = """
F1 ..................... Show help dialog
F5 ..................... Refresh COM port list
Ctrl+L ................. Clear all logs
"""

# ============================================================================
# TROUBLESHOOTING QUICK REFERENCE
# ============================================================================

QUICK_FIXES = {
    "Port not showing": [
        "→ Click Refresh button",
        "→ Check Device Manager (Windows) or lsusb (Linux)",
        "→ Power cycle device",
        "→ Try different USB port",
    ],
    
    "Connection fails": [
        "→ Verify COM port number",
        "→ Close serial monitor (only one app can use port)",
        "→ Restart application",
        "→ Use Mock Mode to test app",
    ],
    
    "No data in console": [
        "→ Click STATUS button to test",
        "→ Check device is powered on",
        "→ Verify firmware is uploaded",
        "→ Check USB cable connection",
    ],
    
    "Application crashes": [
        "→ Update Python: python -m pip install --upgrade pip",
        "→ Reinstall dependencies: pip install -r requirements.txt",
        "→ Restart computer",
        "→ Use Mock Mode",
    ],
    
    "Graph not updating": [
        "→ Check if device sending data",
        "→ Give application 5 seconds after connecting",
        "→ Click STATUS button",
        "→ Check console for errors",
    ],
}

# ============================================================================
# WHAT TO EXPECT
# ============================================================================

WHAT_TO_EXPECT = """
GUI Layout:
┌─────────────────────────────────────────────────────────────────┐
│ Header: NetSentinel Logo | COM Port | Status Indicator | Mode   │
├──────────┬───────────────────────────┬──────────────────────────┤
│  Left    │       Center              │      Right              │
│ Control  │    Live Monitor           │   Statistics            │
│ Panel    │    (Console)              │   (Graph & Summary)     │
│          │                           │                        │
│ • Mode   │ • Color-coded logs        │ • Packet rate graph    │
│ • Attack │ • Timestamps              │ • Device status        │
│ • Quick  │ • Auto-scroll             │ • Session stats        │
│   Actions│ • Status cards            │                        │
└──────────┴───────────────────────────┴──────────────────────────┘
│ Status Bar: Connection Status | Last Command | Response Time    │
└─────────────────────────────────────────────────────────────────┘

Colors:
🟢 Green  = Success, Defense mode, Ready
🔴 Red    = Alert, Danger, Attack mode
🟠 Orange = Warning, Attacking
🔵 Blue   = Info, Normal operation
⚪ Gray   = Disabled, Offline
"""

# ============================================================================
# BEFORE YOU START
# ============================================================================

REQUIREMENTS = """
Hardware:
✓ Computer with USB port
✓ ESP8266 device (NodeMCU recommended)
✓ USB cable (should be included)
✓ Power supply (USB provides power)

Software:
✓ Python 3.8 or higher
✓ pip package manager
✓ Virtual environment (optional but recommended)
✓ USB drivers (auto-install on most systems)

Network:
✓ WiFi network to monitor (own network for testing)
✓ For attack mode: EXPLICIT AUTHORIZATION REQUIRED
  (Unauthorized network testing is illegal)

System:
✓ 4 GB RAM minimum
✓ 100 MB free disk space
✓ 1280x720 minimum screen resolution
"""

# ============================================================================
# NEXT STEPS AFTER INSTALLATION
# ============================================================================

NEXT_STEPS = """
1. Read README.md for complete feature documentation
2. Try Mock Mode first to understand UI
3. Test device connection with STATUS command
4. Explore Defense Mode with actual data
5. Review security considerations before using Attack Mode
6. Export sample logs to verify export functionality
7. Customize settings in netssentinel_config.json
8. Set up keyboard shortcuts for efficiency
9. Plan your security testing strategy
10. Document your testing results
"""

# ============================================================================
# GETTING HELP
# ============================================================================

HELP_RESOURCES = """
In Application:
  - Press F1 for built-in help dialog
  - Click "❓ HELP" button in left panel
  - Hover over buttons for tooltips

Documentation:
  - README.md: Feature documentation
  - INSTALL.py: Installation guide
  - FIRMWARE_REFERENCE.py: Device implementation

When Something Goes Wrong:
  1. Check console for error messages
  2. Review troubleshooting section
  3. Test with Mock Mode
  4. Check device connection with STATUS
  5. Review system requirements
  6. Try restarting application
"""

# ============================================================================
# DEMO/PRESENTATION MODE
# ============================================================================

PRESENTATION_MODE = """
For showing the application to others:

1. Use Mock Mode (no device needed)
   - Click "⚙️ MOCK MODE" button
   - All features work with simulated data
   - Perfect for demos without hardware

2. Recommended Demo Flow:
   - Show connection indicator
   - Demonstrate mode switching
   - Show defense mode with alerts
   - Show attack mode features
   - Show graph and statistics
   - Export sample data

3. Impress Features:
   - Modern UI with animations
   - Real-time data updates
   - Professional color scheme
   - Responsive controls
   - Smooth transitions
"""

# ============================================================================
# SUMMARY - THREE WAYS TO GET STARTED
# ============================================================================

print("""
╔════════════════════════════════════════════════════════════════╗
║           NetSentinel - Quick Start Summary                   ║
╚════════════════════════════════════════════════════════════════╝

┌─ FASTEST (5 minutes with Mock Mode) ───────────────────────────┐
│ 1. pip install -r requirements.txt                             │
│ 2. python NetSentinel.py                                       │
│ 3. Click "⚙️ MOCK MODE"                                        │
│ 4. Click "Connect"                                             │
│ 5. All features work immediately!                              │
└────────────────────────────────────────────────────────────────┘

┌─ RECOMMENDED (Device + Testing) ───────────────────────────────┐
│ 1. pip install -r requirements.txt                             │
│ 2. Connect ESP8266 to USB                                      │
│ 3. python NetSentinel.py                                       │
│ 4. Select COM port and click "Connect"                         │
│ 5. Watch for green status indicator                            │
│ 6. Click "STATUS" to verify communication                      │
│ 7. Explore Defense and Attack modes                            │
│ 8. Export data when done                                       │
└────────────────────────────────────────────────────────────────┘

┌─ COMPREHENSIVE (Full Setup) ───────────────────────────────────┐
│ 1. Read README.md completely                                   │
│ 2. Check FIRMWARE_REFERENCE.py for device implementation       │
│ 3. Follow INSTALL.py step-by-step                              │
│ 4. Set up virtual environment                                  │
│ 5. Configure device firmware                                   │
│ 6. Complete all testing scenarios                              │
│ 7. Set up custom configuration                                 │
│ 8. Plan security testing strategy                              │
└────────────────────────────────────────────────────────────────┘

Good luck! 🚀
""")
