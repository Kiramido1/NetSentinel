import serial # type: ignore
import serial.tools.list_ports # type: ignore
import threading
import queue
import time
from typing import Callable, Optional, List
from datetime import datetime



class SerialHandler:
    """Handles serial communication with ESP8266 device with robust connection handling."""
    
    # Connection constants
    BAUD_RATE = 115200
    DTR_RESET_DELAY = 3.0  # Wait after serial open for ESP8266 initialization (increased from 2.5)
    CONNECTION_TIMEOUT = 3.0  # Timeout for device response
    READ_TIMEOUT = 2.0  # Serial read timeout
    WRITE_TIMEOUT = 2.0  # Serial write timeout
    
    def __init__(self, baud_rate: int = 115200):
        """Initialize serial handler.
        
        Args:
            baud_rate: Serial communication baud rate (default: 115200)
        """
        self.baud_rate = baud_rate
        self.port: Optional[serial.Serial] = None
        self.is_connected = False
        self.receive_queue: queue.Queue = queue.Queue()
        self.receive_thread: Optional[threading.Thread] = None
        self.running = False
        
        # Callbacks
        self.on_data_received: Optional[Callable] = None
        self.on_connected: Optional[Callable] = None
        self.on_disconnected: Optional[Callable] = None
        
        # Statistics
        self.last_command: str = ""
        self.last_response_time: float = 0.0
        self.command_timestamp: float = 0.0
        self.connection_attempts: int = 0
    
    @staticmethod
    def get_available_ports() -> List[str]:
        """Get list of available COM ports.
        
        Returns:
            List of COM port names
        """
        ports = []
        for port_info in serial.tools.list_ports.comports():
            ports.append(port_info.device)
        return sorted(ports)
    
    def connect(self, port: str, verify: bool = True) -> bool:
        """Connect to ESP8266 device with verification.
        
        Handles DTR/RTS reset, buffer clearing, and device verification.
        
        Args:
            port: COM port name (e.g., 'COM3', 'COM4')
            verify: Whether to verify connection with STATUS command
            
        Returns:
            True if connection successful and verified, False otherwise
        """
        print("\n" + "╔" + "═"*58 + "╗")
        print("║ " + " "*56 + " ║")
        print("║ " + "CONNECTING TO ESP8266 DEVICE".center(56) + " ║")
        print("║ " + " "*56 + " ║")
        print("╚" + "═"*58 + "╝\n")
        
        try:
            # Close any existing connection
            if self.port and self.port.is_open:
                print(f"[INFO] Closing existing connection on {self.port.port}")
                try:
                    self.port.close()
                    time.sleep(0.5)
                except Exception as e:
                    print(f"[WARNING] Error closing previous port: {e}")
            
            print(f"[INFO] Opening {port} at {self.baud_rate} baud...")
            
            # Open serial port with proper settings
            self.port = serial.Serial(
                port=port,
                baudrate=self.baud_rate,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                timeout=self.READ_TIMEOUT,
                write_timeout=self.WRITE_TIMEOUT,
                xonxoff=False,
                rtscts=False,
                dsrdtr=False
            )
            
            print(f"[✓ SUCCESS] Serial port {port} opened successfully")
            print(f"[INFO] Settings: {self.baud_rate} baud, 8N1")
            
            # CRITICAL: Wait for ESP8266 to initialize after DTR reset
            print(f"\n[INFO] Device initialization delay: {self.DTR_RESET_DELAY}s")
            print("[DEBUG] Waiting for ESP8266 to boot after DTR reset...")
            for i in range(int(self.DTR_RESET_DELAY * 10)):
                time.sleep(0.1)
                remaining = self.DTR_RESET_DELAY - (i * 0.1)
                if i % 10 == 0:
                    print(f"[DEBUG] {remaining:.1f}s remaining...")
            
            print("[DEBUG] Device boot complete")
            
            # Clear input and output buffers
            print("\n[INFO] Clearing serial buffers...")
            initial_waiting = self.port.in_waiting
            if initial_waiting > 0:
                print(f"[DEBUG] Found {initial_waiting} bytes in input buffer, clearing...")
            self.port.reset_input_buffer()
            self.port.reset_output_buffer()
            time.sleep(0.2)
            print("[✓ SUCCESS] Buffers cleared")
            
            # Verify connection with device
            if verify:
                print("\n[INFO] Verifying connection...")
                if not self._verify_device_connection():
                    raise Exception("Device verification failed - no response detected")
            
            # Start receive thread
            print("\n[INFO] Starting receive thread...")
            self.is_connected = True
            self.running = True
            self.receive_thread = threading.Thread(
                target=self._receive_loop,
                daemon=True
            )
            self.receive_thread.start()
            print("[✓ SUCCESS] Receive thread started")
            
            # Trigger callback
            if self.on_connected:
                self.on_connected()
            
            print("\n" + "╔" + "═"*58 + "╗")
            print("║ " + " "*56 + " ║")
            print("║ " + f"✓ CONNECTED TO {port}".ljust(56) + " ║")
            print("║ " + " "*56 + " ║")
            print("╚" + "═"*58 + "╝\n")
            
            return True
            
        except serial.SerialException as e:
            self.is_connected = False
            print(f"\n[✗ ERROR] Serial connection failed: {e}")
            if "Access denied" in str(e) or "Permission denied" in str(e):
                print("[HINT] Port in use - close Arduino IDE, Serial Monitor, or other programs")
            print()
            return False
        except Exception as e:
            self.is_connected = False
            print(f"\n[✗ ERROR] Connection error: {e}")
            print()
            return False
    
    def _verify_device_connection(self) -> bool:
        """Verify device is responding by checking for any output.
        
        The device should be sending data periodically (e.g., packet counts).
        If we receive any data, the connection is working.
        
        Returns:
            True if device responds within timeout, False otherwise
        """
        try:
            print("\n" + "="*60)
            print("[INFO] STARTING CONNECTION VERIFICATION")
            print("="*60)
            
            # First, wait for device to naturally send data (it sends packet counts)
            print("[INFO] Waiting for device to send data (up to 5 seconds)...")
            start_time = time.time()
            max_wait = 5.0  # Wait up to 5 seconds for device to send data
            data_received = False
            
            while time.time() - start_time < max_wait:
                elapsed = time.time() - start_time
                waiting = self.port.in_waiting if self.port else 0
                
                if waiting > 0:
                    print(f"[DEBUG] [{elapsed:.1f}s] Found {waiting} bytes waiting")
                    # Device is sending data - connection is good!
                    response = self.port.readline().decode('utf-8', errors='ignore').strip()
                    print(f"[✓ SUCCESS] Received device data: '{response}'")
                    data_received = True
                    
                    # Clear any queued data
                    time.sleep(0.2)
                    if self.port.in_waiting > 0:
                        print(f"[DEBUG] Clearing {self.port.in_waiting} bytes from buffer")
                        self.port.reset_input_buffer()
                    
                    print("="*60 + "\n")
                    return True
                
                if int(elapsed) % 2 == 0 and elapsed > 0:  # Log every 2 seconds
                    print(f"[DEBUG] [{elapsed:.1f}s] Still waiting for data... ({max_wait - elapsed:.1f}s remaining)")
                
                time.sleep(0.05)
            
            print(f"[WARNING] No automatic data received after {max_wait}s")
            
            # If no automatic data received, try sending STATUS command
            print("[INFO] Attempting STATUS command...")
            self.port.write(b'STATUS\n')
            self.port.flush()
            print("[DEBUG] STATUS command sent")
            
            # Wait for STATUS response
            cmd_start = time.time()
            cmd_timeout = 3.0
            
            while time.time() - cmd_start < cmd_timeout:
                elapsed = time.time() - cmd_start
                waiting = self.port.in_waiting if self.port else 0
                
                if waiting > 0:
                    print(f"[DEBUG] STATUS response received ({waiting} bytes)")
                    response = self.port.readline().decode('utf-8', errors='ignore').strip()
                    print(f"[✓ SUCCESS] Device STATUS response: '{response}'")
                    
                    # Clear any remaining data
                    time.sleep(0.1)
                    if self.port.in_waiting > 0:
                        print(f"[DEBUG] Clearing {self.port.in_waiting} bytes from buffer")
                        self.port.reset_input_buffer()
                    
                    print("="*60 + "\n")
                    return True
                
                time.sleep(0.1)
            
            print(f"[✗ ERROR] Device not responding to STATUS command")
            print("[HINT] Device may not be powered on or firmware may not be loaded")
            print("="*60 + "\n")
            return False
            
        except Exception as e:
            print(f"[✗ ERROR] Verification failed: {e}")
            print("="*60 + "\n")
            return False
    
    def disconnect(self) -> None:
        """Disconnect from device cleanly."""
        try:
            self.running = False
            self.is_connected = False
            
            # Try to stop any running attacks
            if self.port and self.port.is_open:
                try:
                    print("[INFO] Sending STOP_ATTACK command...")
                    self.port.write(b'STOP_ATTACK\n')
                    self.port.flush()
                    time.sleep(0.2)
                except Exception as e:
                    print(f"[WARNING] Error stopping attack: {e}")
            
            # Close port
            if self.port and self.port.is_open:
                self.port.close()
                print("[SUCCESS] Serial port closed")
            
            # Trigger callback
            if self.on_disconnected:
                self.on_disconnected()
            
        except Exception as e:
            print(f"[ERROR] Disconnect error: {e}")
    
    def send_command(self, command: str) -> bool:
        """Send command to device with error handling.
        
        Args:
            command: Command string to send
            
        Returns:
            True if sent successfully, False otherwise
        """
        if not self.is_connected:
            print(f"[ERROR] Cannot send command '{command}' - device not connected")
            return False
        
        if not self.port or not self.port.is_open:
            print(f"[ERROR] Serial port is closed")
            self.is_connected = False
            return False
        
        try:
            self.last_command = command
            self.command_timestamp = time.time()
            
            # Send command with newline
            cmd_bytes = (command + '\n').encode()
            bytes_written = self.port.write(cmd_bytes)
            self.port.flush()
            
            if bytes_written != len(cmd_bytes):
                print(f"[WARNING] Incomplete write: sent {bytes_written}/{len(cmd_bytes)} bytes")
                return False
            
            print(f"[INFO] Command sent: {command}")
            return True
            
        except serial.SerialTimeoutException:
            print(f"[ERROR] Serial write timeout on command: {command}")
            self.is_connected = False
            return False
        except serial.SerialException as e:
            print(f"[ERROR] Serial exception in send_command: {e}")
            self.is_connected = False
            return False
        except Exception as e:
            print(f"[ERROR] Unexpected error sending command '{command}': {e}")
            return False
    
    def _receive_loop(self) -> None:
        """Background thread for receiving data from device.
        
        Handles UTF-8 decoding, line buffering, and data processing.
        Thread-safe queue-based communication with main application.
        """
        buffer = ""
        consecutive_errors = 0
        max_errors = 10
        
        while self.running:
            try:
                if not self.port or not self.port.is_open:
                    print("[ERROR] Serial port closed unexpectedly")
                    self.is_connected = False
                    self.running = False
                    break
                
                # Read available data
                if self.port.in_waiting > 0:
                    try:
                        # Read with error handling for bad UTF-8
                        data = self.port.read(self.port.in_waiting).decode(
                            'utf-8', errors='replace'
                        )
                        buffer += data
                        consecutive_errors = 0
                        
                        # Process complete lines
                        while '\n' in buffer:
                            line, buffer = buffer.split('\n', 1)
                            line = line.strip()
                            
                            if line:  # Skip empty lines
                                # Calculate response time
                                self.last_response_time = (
                                    time.time() - self.command_timestamp
                                    if self.command_timestamp > 0 else 0.0
                                )
                                
                                # Queue data for main thread
                                self.receive_queue.put(line)
                                
                                # Trigger callback (non-blocking)
                                if self.on_data_received:
                                    try:
                                        self.on_data_received(line)
                                    except Exception as cb_err:
                                        print(f"[WARNING] Callback error: {cb_err}")
                    
                    except UnicodeDecodeError as ue:
                        print(f"[WARNING] Unicode decode error: {ue}")
                        consecutive_errors += 1
                else:
                    time.sleep(0.01)
                
                # Detect connection loss
                if consecutive_errors >= max_errors:
                    print(f"[ERROR] Too many decode errors ({consecutive_errors}), disconnecting")
                    self.is_connected = False
                    self.running = False
                    if self.on_disconnected:
                        self.on_disconnected()
                    break
                        
            except serial.SerialException as e:
                print(f"[ERROR] Serial exception in receive loop: {e}")
                self.is_connected = False
                self.running = False
                if self.on_disconnected:
                    self.on_disconnected()
                break
            except Exception as e:
                print(f"[ERROR] Unexpected error in receive loop: {e}")
                consecutive_errors += 1
                time.sleep(0.1)
        
        print("[INFO] Receive loop ended")
    
    def get_data(self, timeout: float = 0.1) -> Optional[str]:
        """Get received data from queue.
        
        Args:
            timeout: Queue timeout in seconds
            
        Returns:
            Received data string or None if queue empty
        """
        try:
            return self.receive_queue.get(timeout=timeout)
        except queue.Empty:
            return None
    
    def clear_queue(self) -> None:
        """Clear all pending data from receive queue."""
        try:
            while True:
                self.receive_queue.get_nowait()
        except queue.Empty:
            pass


class MockSerialHandler(SerialHandler):
    """Mock serial handler for testing without physical device."""
    
    def __init__(self, baud_rate: int = 115200):
        """Initialize mock serial handler."""
        super().__init__(baud_rate)
        self.mock_mode = "DEFENSE"
        self.mock_running = False
    
    def connect(self, port: str) -> bool:
        """Mock connection (always succeeds)."""
        self.is_connected = True
        self.running = True
        self.receive_thread = threading.Thread(
            target=self._mock_receive_loop,
            daemon=True
        )
        self.receive_thread.start()
        if self.on_connected:
            self.on_connected()
        return True
    
    def send_command(self, command: str) -> bool:
        """Mock command sending."""
        if not self.is_connected:
            return False
        
        self.last_command = command
        self.command_timestamp = time.time()
        
        # Simulate responses
        if "SET_MODE DEFENSE" in command:
            self.mock_mode = "DEFENSE"
            self.receive_queue.put("MODE_CHANGED:DEFENSE")
        elif "SET_MODE ATTACK" in command:
            self.mock_mode = "ATTACK"
            self.receive_queue.put("MODE_CHANGED:ATTACK")
        elif "START_ATTACK" in command:
            self.mock_running = True
            self.receive_queue.put("ATTACK_STARTED")
        elif "STOP_ATTACK" in command:
            self.mock_running = False
            self.receive_queue.put("ATTACK_STOPPED")
        elif "STATUS" in command:
            self.receive_queue.put(f"STATUS:MODE={self.mock_mode}:RUNNING={self.mock_running}")
        
        return True
    
    def _mock_receive_loop(self) -> None:
        """Generate mock data for testing."""
        attack_count = 0
        while self.running:
            try:
                if self.mock_mode == "DEFENSE":
                    attack_count += 1
                    msg = f"[{datetime.now().strftime('%H:%M:%S')}] DEAUTH_DETECTED:BSSID=AA:BB:CC:DD:EE:FF:STRENGTH={-50-attack_count%30}"
                    self.receive_queue.put(msg)
                    if self.on_data_received:
                        self.on_data_received(msg)
                
                time.sleep(3)
            except Exception as e:
                print(f"Mock receive error: {e}")
                time.sleep(0.1)
