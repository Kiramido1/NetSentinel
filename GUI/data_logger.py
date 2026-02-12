"""
Data logging and statistics management for NetSentinel.
Handles log persistence, statistics tracking, and data export.
"""

import csv
import os
from datetime import datetime
from typing import List, Dict, Tuple
from collections import deque


class LogEntry:
    """Represents a single log entry."""
    
    def __init__(self, timestamp: str, level: str, message: str):
        """Initialize log entry.
        
        Args:
            timestamp: Timestamp string
            level: Log level (INFO, WARNING, ALERT, ERROR)
            message: Log message
        """
        self.timestamp = timestamp
        self.level = level
        self.message = message
    
    def __str__(self) -> str:
        """Return formatted log entry."""
        return f"[{self.timestamp}] {self.level}: {self.message}"


class DataLogger:
    """Manages application logging and statistics."""
    
    def __init__(self, max_entries: int = 1000, log_dir: str = "./logs"):
        """Initialize data logger.
        
        Args:
            max_entries: Maximum log entries to keep in memory
            log_dir: Directory for log files
        """
        self.max_entries = max_entries
        self.log_dir = log_dir
        self.logs: deque = deque(maxlen=max_entries)
        
        # Statistics
        self.attacks_detected = 0
        self.start_time = datetime.now()
        self.session_name = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Packet tracking
        self.packet_history: List[Tuple[str, int]] = []
        self.max_packet_rate = 0
        
        # Create log directory
        os.makedirs(log_dir, exist_ok=True)
    
    def add_log(self, message: str, level: str = "INFO") -> None:
        """Add log entry.
        
        Args:
            message: Log message
            level: Log level (INFO, WARNING, ALERT, ERROR)
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        entry = LogEntry(timestamp, level, message)
        self.logs.append(entry)
        
        # Track attack count
        if level == "ALERT" and "ATTACK" in message.upper():
            self.attacks_detected += 1
    
    def get_logs(self, limit: int = None) -> List[LogEntry]:
        """Get logs.
        
        Args:
            limit: Maximum number of recent logs to return
            
        Returns:
            List of log entries
        """
        logs = list(self.logs)
        if limit:
            return logs[-limit:]
        return logs
    
    def clear_logs(self) -> None:
        """Clear all logs."""
        self.logs.clear()
        self.attacks_detected = 0
        self.packet_history.clear()
    
    def filter_logs(self, keyword: str) -> List[LogEntry]:
        """Filter logs by keyword.
        
        Args:
            keyword: Search keyword
            
        Returns:
            Filtered log entries
        """
        keyword = keyword.lower()
        return [
            log for log in self.logs
            if keyword in log.message.lower()
        ]
    
    def record_attack_detected(self, details: str = "") -> None:
        """Record attack detection event.
        
        Args:
            details: Attack details
        """
        self.attacks_detected += 1
        self.add_log(f"ATTACK DETECTED: {details}", "ALERT")
    
    def record_packet_data(self, packet_count: int) -> None:
        """Record packet rate.
        
        Args:
            packet_count: Number of packets
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.packet_history.append((timestamp, packet_count))
        self.max_packet_rate = max(self.max_packet_rate, packet_count)
    
    def get_uptime(self) -> str:
        """Get session uptime.
        
        Returns:
            Formatted uptime string
        """
        delta = datetime.now() - self.start_time
        hours, remainder = divmod(int(delta.total_seconds()), 3600)
        minutes, seconds = divmod(remainder, 60)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    
    def get_statistics(self) -> Dict:
        """Get current statistics.
        
        Returns:
            Dictionary of statistics
        """
        return {
            "session_duration": self.get_uptime(),
            "attacks_detected": self.attacks_detected,
            "total_logs": len(self.logs),
            "max_packet_rate": self.max_packet_rate,
            "start_time": self.start_time.strftime("%Y-%m-%d %H:%M:%S"),
        }
    
    def export_logs_csv(self, filename: str = None) -> str:
        """Export logs to CSV file.
        
        Args:
            filename: Output filename (auto-generated if None)
            
        Returns:
            Path to exported file
        """
        if not filename:
            filename = f"{self.log_dir}/netssentinel_{self.session_name}.csv"
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(["Timestamp", "Level", "Message"])
                for log in self.logs:
                    writer.writerow([log.timestamp, log.level, log.message])
            return filename
        except Exception as e:
            print(f"Error exporting logs: {e}")
            return ""
    
    def export_logs_txt(self, filename: str = None) -> str:
        """Export logs to text file.
        
        Args:
            filename: Output filename (auto-generated if None)
            
        Returns:
            Path to exported file
        """
        if not filename:
            filename = f"{self.log_dir}/netssentinel_{self.session_name}.txt"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("NetSentinel - Session Log\n")
                f.write(f"Session: {self.session_name}\n")
                f.write(f"Start Time: {self.start_time.strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Duration: {self.get_uptime()}\n")
                f.write(f"Attacks Detected: {self.attacks_detected}\n")
                f.write("=" * 80 + "\n\n")
                
                for log in self.logs:
                    f.write(str(log) + "\n")
            
            return filename
        except Exception as e:
            print(f"Error exporting logs: {e}")
            return ""
    
    def get_packet_history(self, limit: int = None) -> List[Tuple[str, int]]:
        """Get packet history.
        
        Args:
            limit: Maximum entries to return
            
        Returns:
            List of (timestamp, packet_count) tuples
        """
        history = self.packet_history
        if limit:
            return history[-limit:]
        return history
