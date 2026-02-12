# NetSentinel GUI - WiFi Security Monitoring Platform

Professional cybersecurity tool for WiFi security monitoring and controlled penetration testing.

## Overview

NetSentinel is a modern, professional GUI application for monitoring and testing WiFi security using an ESP8266-based device. It features two operational modes:

- **DEFENSE MODE**: Real-time detection of WiFi deauthentication attacks
- **ATTACK MODE**: Controlled penetration testing simulations for network resilience testing

## Features

### Core Features
- ✅ Real-time serial communication with ESP8266 (115200 baud)
- ✅ Dual-mode operation (Defense/Attack)
- ✅ Professional dark theme with cyan accent colors
- ✅ Live monitoring console with color-coded messages
- ✅ Non-blocking GUI with async operations
- ✅ Connection status indicator (animated)
- ✅ Session statistics and analytics
- ✅ Data export (CSV and TXT formats)

### Advanced Features
- 📊 Live packet rate graph using matplotlib
- 🔍 Log filtering and search functionality
- 💾 Automatic session logging
- 🎨 Modern UI with rounded corners and smooth animations
- 🔌 Auto-detect available COM ports
- ⚙️ Mock mode for testing without device
- 📈 Attack statistics and trend tracking
- 🎯 Quick action buttons
- ⌨️ Keyboard shortcuts (F1=Help, F5=Refresh, Ctrl+L=Clear)

## Installation

### Prerequisites
- Python 3.8 or higher
- Windows/Linux/macOS with USB serial drivers

### Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the application:**
   ```bash
   python NetSentinel.py
   ```

3. **Connect to device:**
   - Select COM port from dropdown
   - Click "Connect" button
   - Indicator will turn green when connected

## Usage

### Defense Mode
1. Select "DEFENSE" mode from the mode toggle
2. Monitor incoming deauthentication attacks in real-time
3. View attack statistics in the status cards
4. Export session logs for analysis

### Attack Mode
1. Select "ATTACK" mode (requires confirmation)
2. Choose attack type:
   - **Deauthentication**: Disconnect clients from networks
   - **Beacon Flood**: Broadcast fake WiFi networks
3. Click "START" to begin attack simulation
4. View real-time packet rate on the graph
5. Click "STOP" to end simulation

### Export Logs
1. Click "EXPORT" button
2. Choose format (CSV or TXT)
3. Select save location
4. Exported file contains timestamps, levels, and messages

## Project Structure

```
NetSentinel/GUI/
├── NetSentinel.py          # Main GUI application
├── config.py               # Configuration and constants
├── serial_handler.py       # Serial communication handler
├── data_logger.py          # Logging and statistics
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## File Descriptions

### NetSentinel.py
Main application file containing the GUI implementation:
- `NetSentinelGUI`: Main application window class
- `AnimatedIndicator`: Animated connection status indicator
- `StatusCard`: Reusable metric card widget
- Complete event handlers and UI building methods

### config.py
Configuration management:
- `Config` class for settings persistence
- Color scheme constants
- Typography settings
- Default values

### serial_handler.py
Serial communication:
- `SerialHandler`: Real device communication
- `MockSerialHandler`: Testing without device
- Port enumeration
- Command transmission and data reception
- Threading for non-blocking operation

### data_logger.py
Logging and statistics:
- `LogEntry`: Individual log entry
- `DataLogger`: Session management
- Statistics tracking
- CSV/TXT export functionality
- Attack detection recording

## Color Scheme

| Element | Color | Usage |
|---------|-------|-------|
| Primary BG | #1a1a1a | Main background |
| Secondary BG | #252525 | Panels |
| Tertiary BG | #303030 | Nested elements |
| Accent Primary | #00d4ff | Active elements |
| Success | #00ff88 | Defense mode, OK status |
| Danger | #ff4444 | Alerts, Attack mode |
| Warning | #ffaa00 | Warnings |
| Text Primary | #e0e0e0 | Main text |
| Text Secondary | #a0a0a0 | Disabled/secondary text |

## Serial Commands

### Device Commands
```
SET_MODE DEFENSE          # Switch to defense mode
SET_MODE ATTACK           # Switch to attack mode
START_ATTACK DEAUTH       # Start deauthentication attack
START_ATTACK BEACON       # Start beacon flood attack
STOP_ATTACK              # Stop current attack
STATUS                   # Request device status
```

### Device Responses
```
MODE_CHANGED:DEFENSE     # Mode changed to defense
MODE_CHANGED:ATTACK      # Mode changed to attack
ATTACK_STARTED          # Attack simulation started
ATTACK_STOPPED          # Attack simulation stopped
DEAUTH_DETECTED:...     # Deauth attack detected (with details)
STATUS:...              # Device status information
```

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| F1 | Show help dialog |
| F5 | Refresh COM port list |
| Ctrl+L | Clear all logs |

## Statistics Tracked

- **Session Duration**: Real-time uptime counter
- **Attacks Detected**: Total attack count
- **Current Channel**: WiFi channel (defense mode)
- **Packets Sent**: Total packets (attack mode)
- **Packet Rate**: Real-time graph of packets/second
- **Max Rate**: Peak packet rate observed
- **Log Entries**: Total messages logged

## Error Handling

- Non-blocking GUI prevents freezing
- Graceful handling of connection loss
- User-friendly error messages
- Automatic port detection
- Thread-safe operations
- Exception catching with logging

## Testing

### Mock Mode
Click the "⚙️ MOCK MODE" button to toggle mock mode for testing without a physical device. Mock mode simulates:
- Periodic deauthentication attacks
- Mode switching
- Attack simulation
- Status responses

### Features to Test
1. Connect/Disconnect functionality
2. Mode switching (Defense ↔ Attack)
3. Log filtering and search
4. Data export (CSV/TXT)
5. Graph updates
6. Statistics tracking

## Security Features

### User Authorization
- Confirmation dialogs for attack mode activation
- Confirmation required before starting attacks
- Legal warnings displayed

### Data Protection
- Secure serial communication
- Local data storage only
- No external network communication
- Session-based logging

## Performance

- Efficient threading prevents GUI blocking
- Non-blocking serial reads with queue
- Limited log retention (1000 entries default)
- Optimized graph rendering
- Minimal memory footprint

## Troubleshooting

### Connection Issues
1. Verify USB cable and COM port
2. Check device drivers installed
3. Click "Refresh" button to rescan ports
4. Try different COM port if multiple available
5. Use Mock Mode for testing

### Display Issues
1. Restart application
2. Check screen resolution compatibility
3. Verify customtkinter installation

### Data Not Showing
1. Verify device is sending data
2. Check serial connection
3. Monitor log output for errors
4. Use Mock Mode to test UI

## Advanced Configuration

Edit `netssentinel_config.json` to customize:
```json
{
    "last_com_port": "COM3",
    "baud_rate": 115200,
    "theme": "dark",
    "auto_connect": false,
    "log_file_path": "./logs",
    "max_log_entries": 1000,
    "enable_sound_alerts": true,
    "window_width": 1400,
    "window_height": 900
}
```

## License

Educational and authorized testing only.

## Legal Disclaimer

NetSentinel is designed for **authorized security testing and educational purposes only**. 

Unauthorized access to computer networks is illegal. Ensure you have explicit permission before:
- Testing any WiFi network
- Running attack simulations
- Transmitting deauthentication frames
- Conducting penetration tests

Users assume all responsibility for legal compliance.

## Support

For issues or improvements:
1. Check troubleshooting section
2. Verify device firmware compatibility
3. Test with Mock Mode
4. Review serial communication logs

## Development

### Code Standards
- Object-oriented design
- Comprehensive docstrings
- Type hints on functions
- Error handling throughout
- Comments for complex logic

### Future Enhancements
- Historical data analysis
- Multi-device support
- Custom attack patterns
- Advanced filtering
- Network topology visualization
- Real-time alerts
- Remote monitoring capability
