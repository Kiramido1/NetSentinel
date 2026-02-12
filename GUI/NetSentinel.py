import customtkinter as ctk # type: ignore
import tkinter as tk
from tkinter import messagebox, filedialog
import threading
import time
import math
import os
import re
import matplotlib.pyplot as plt # type: ignore
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg # type: ignore
from matplotlib.figure import Figure # type: ignore
from datetime import datetime
from typing import Optional
from tkinter import ttk

from config import config, Config
from serial_handler import SerialHandler, MockSerialHandler
from data_logger import DataLogger

# ============================================================================
# PROFESSIONAL COLOR PALETTE
# ============================================================================
class Colors:
    """Professional hacker-themed dark color palette - Eye-friendly."""
    # PRIMARY
    BG_DEEP_BLACK = "#0a0a0a"
    BG_SURFACE_DARK = "#0d0d0d"
    BG_SURFACE_ELEVATED = "#121212"
    BG_SURFACE_SUBTLE = "#0f0f0f"
    
    # ACCENTS - Dark hacker theme (Blue & Green)
    CYAN_PRIMARY = "#00aa99"      # Dark teal - main accent
    CYAN_GLOW = "#008877"         # Darker teal
    CYAN_DIM = "#005544"          # Even darker teal
    
    # STATUS - Dark hacker colors
    SUCCESS_GREEN = "#0aa12d"     # Bright dark green - success/defense
    SUCCESS_GLOW = "rgba(0, 221, 51, 0.15)"
    ALERT_RED = "#ff3333"         # Dark red - alerts/attacks
    ALERT_GLOW = "rgba(255, 51, 51, 0.15)"
    WARNING_ORANGE = "#ffaa00"    # Dark orange - warnings
    INFO_BLUE = "#0099ff"         # Dark blue - info messages
    PURPLE_ATTACK = "#7118ca"     # Dark purple - attack mode
    
    # TEXT
    TEXT_PRIMARY = "#e8e8e8"
    TEXT_SECONDARY = "#a0a0a0"
    TEXT_DISABLED = "#505050"
    TEXT_ACCENT = "#00aa99"       # Match teal
    
    # BORDERS
    BORDER_DARK = "#1a1a1a"
    BORDER_LIGHT = "#2a2a2a"


class PremiumAnimatedIndicator(ctk.CTkFrame):
    """Premium animated connection status indicator with glow effects."""
    
    def __init__(self, parent, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)
        self.is_connected = False
        self.pulse_time = 0
        self.canvas = tk.Canvas(
            self,
            width=36,
            height=36,
            bg=Colors.BG_DEEP_BLACK,
            highlightthickness=0,
            relief=tk.FLAT
        )
        self.canvas.pack()
        self.update_animation()
    
    def set_connected(self, connected: bool) -> None:
        """Set connection state."""
        self.is_connected = connected
    
    def update_animation(self) -> None:
        """Update animation frame with glow effect."""
        self.canvas.delete("all")
        self.pulse_time += 0.05
        
        if self.is_connected:
            # Calculate pulse effect (0 to 1 to 0)
            pulse = 0.5 + 0.5 * math.sin(self.pulse_time * 3.14159 / 1.5)
            
            # Outer glow circle (pulsing)
            glow_radius = 16 + (pulse * 6)
            self.canvas.create_oval(
                18 - glow_radius, 18 - glow_radius,
                18 + glow_radius, 18 + glow_radius,
                fill="", outline=Colors.SUCCESS_GREEN,
                width=int(pulse * 2)
            )
            
            # Middle glow
            self.canvas.create_oval(
                18 - 12, 18 - 12,
                18 + 12, 18 + 12,
                fill="", outline=Colors.SUCCESS_GREEN,
                width=2
            )
            
            # Center dot
            self.canvas.create_oval(
                18 - 8, 18 - 8,
                18 + 8, 18 + 8,
                fill=Colors.SUCCESS_GREEN, outline=Colors.SUCCESS_GREEN
            )
        else:
            # Disconnected: static red dot with glow
            self.canvas.create_oval(
                18 - 14, 18 - 14,
                18 + 14, 18 + 14,
                fill="", outline=Colors.ALERT_RED,
                width=1
            )
            self.canvas.create_oval(
                18 - 10, 18 - 10,
                18 + 10, 18 + 10,
                fill=Colors.ALERT_RED, outline=Colors.ALERT_RED
            )
        
        self.after(30, self.update_animation)


class PremiumStatusCard(ctk.CTkFrame):
    """Premium styled status card with gradient and glow effects."""
    
    def __init__(self, parent, title: str, value: str = "0", icon: str = "📊", **kwargs):
        super().__init__(
            parent,
            fg_color=Colors.BG_SURFACE_DARK,
            corner_radius=16,
            border_width=1,
            border_color=Colors.BORDER_DARK,
            **kwargs
        )
        
        # Container
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=12, pady=12)
        
        # Icon and title row
        header = ctk.CTkFrame(container, fg_color="transparent")
        header.pack(fill="x", pady=(0, 8))
        
        ctk.CTkLabel(
            header, text=icon, font=("Arial", 18)
        ).pack(side="left", padx=(0, 8))
        
        ctk.CTkLabel(
            header, text=title, font=("Segoe UI", 10, "bold"),
            text_color=Colors.TEXT_SECONDARY
        ).pack(side="left")
        
        # Value
        self.value_label = ctk.CTkLabel(
            container, text=value, font=("Segoe UI", 28, "bold"),
            text_color=Colors.CYAN_PRIMARY
        )
        self.value_label.pack(pady=(4, 0))
    
    def update_value(self, value: str) -> None:
        """Update displayed value with smooth transition."""
        self.value_label.configure(text=value)


class NetSentinelGUI(ctk.CTk):
    """Premium NetSentinel application window."""
    
    def __init__(self):
        """Initialize the application with premium styling."""
        super().__init__()
        
        # Configure window
        self.title("NetSentinel - WiFi Security Monitor")
        width = config.get("window_width", 1400)
        height = config.get("window_height", 900)
        self.geometry(f"{width}x{height}")
        self.minsize(1200, 700)
        
        # Set application icon
        try:
            icon_path = "netsential_icon.ico"
            if os.path.exists(icon_path):
                self.iconbitmap(icon_path)
            else:
                # Fallback to PNG if ICO doesn't exist
                png_path = "netsential_icon.png"
                if os.path.exists(png_path):
                    from PIL import Image  # type: ignore
                    icon_img = Image.open(png_path)
                    self.photo = ctk.CTkImage(light_image=icon_img, size=(32, 32))
        except Exception as e:
            print(f"Icon loading note: {e}")
        
        # Set appearance
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        # Premium background
        self.configure(fg_color=Colors.BG_DEEP_BLACK)
        
        # Initialize handlers
        self.serial_handler = SerialHandler()
        self.data_logger = DataLogger()
        
        # Callbacks
        self.serial_handler.on_data_received = self._on_serial_data
        self.serial_handler.on_connected = self._on_connected
        self.serial_handler.on_disconnected = self._on_disconnected
        
        # State variables
        self.current_mode = "DEFENSE"
        self.attack_running = False
        self.receiving_data = True
        self.mock_mode = False
        # Scan state
        self.scan_in_progress = False
        self.scan_results = []  # list of dicts: {'ssid':..., 'rssi':..., 'channel':...}
        self.channel_var = tk.StringVar(value="1")
        
        # Build premium UI
        self._build_ui()
        
        # Start data processing thread
        self.processing_thread = threading.Thread(target=self._process_data, daemon=True)
        self.processing_thread.start()
        
        # Bind close event
        self.protocol("WM_DELETE_WINDOW", self._on_closing)
    
    def _build_ui(self) -> None:
        """Build the user interface."""
        # Configure grid
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Header
        self._build_header()
        
        # Main content frame
        content_frame = ctk.CTkFrame(self, fg_color="transparent")
        content_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        content_frame.grid_rowconfigure(0, weight=1)
        content_frame.grid_columnconfigure(0, weight=0)
        content_frame.grid_columnconfigure(1, weight=1)
        content_frame.grid_columnconfigure(2, weight=0)
        
        # Left panel
        self._build_left_panel(content_frame)
        
        # Center panel
        self._build_center_panel(content_frame)
        
        # Right panel
        self._build_right_panel(content_frame)
        
        # Status bar
        self._build_status_bar()
    
    def _build_header(self) -> None:
        """Build premium header section with glassmorphism."""
        header = ctk.CTkFrame(
            self, fg_color=Colors.BG_SURFACE_ELEVATED, height=80,
            border_width=0
        )
        header.grid(row=0, column=0, sticky="ew", padx=16, pady=12)
        header.grid_columnconfigure(1, weight=1)
        
        # Logo and title with glow effect
        logo_frame = ctk.CTkFrame(header, fg_color="transparent")
        logo_frame.grid(row=0, column=0, sticky="w", padx=20, pady=20)
        
        ctk.CTkLabel(
            logo_frame, text="🛡️", font=("Arial", 32)
        ).pack(side="left", padx=(0, 12))
        
        title = ctk.CTkLabel(
            logo_frame, text="NetSentinel",
            font=("Segoe UI", 28, "bold"),
            text_color=Colors.CYAN_PRIMARY
        )
        title.pack(side="left")
        
        # Control frame
        control_frame = ctk.CTkFrame(header, fg_color="transparent")
        control_frame.grid(row=0, column=1, sticky="ew", padx=20, pady=20)
        
        # COM port selection
        ctk.CTkLabel(
            control_frame, text="COM Port",
            font=("Segoe UI", 11, "bold"),
            text_color=Colors.TEXT_SECONDARY
        ).pack(side="left", padx=(0, 8))
        
        self.com_port_var = tk.StringVar(value=config.get("last_com_port", "COM3"))
        self.port_dropdown = ctk.CTkComboBox(
            control_frame,
            values=SerialHandler.get_available_ports() or ["COM1", "COM3"],
            variable=self.com_port_var,
            width=110,
            font=("Segoe UI", 11),
            fg_color=Colors.BG_SURFACE_DARK,
            border_color=Colors.BORDER_DARK
        )
        self.port_dropdown.pack(side="left", padx=6)
        
        # Refresh button
        refresh_btn = ctk.CTkButton(
            control_frame, text="🔄", width=40, height=40,
            command=self._refresh_ports,
            fg_color=Colors.CYAN_GLOW,
            hover_color=Colors.CYAN_PRIMARY,
            corner_radius=10
        )
        refresh_btn.pack(side="left", padx=6)
        
        # Connect button
        self.connect_btn = ctk.CTkButton(
            control_frame, text="Connect", width=120,
            command=self._on_connect_clicked,
            fg_color=Colors.SUCCESS_GREEN,
            hover_color=Colors.CYAN_PRIMARY,
            corner_radius=10,
            font=("Segoe UI", 11, "bold")
        )
        self.connect_btn.pack(side="left", padx=6)
        
        # Status indicator
        self.status_indicator = PremiumAnimatedIndicator(control_frame, width=40, height=40)
        self.status_indicator.pack(side="left", padx=12)
        
        # Mode badge
        mode_frame = ctk.CTkFrame(header, fg_color="transparent")
        mode_frame.grid(row=0, column=2, sticky="e", padx=20, pady=20)
        
        ctk.CTkLabel(
            mode_frame, text="MODE",
            font=("Segoe UI", 10, "bold"),
            text_color=Colors.TEXT_SECONDARY
        ).pack(side="left", padx=(0, 8))
        
        self.mode_badge = ctk.CTkLabel(
            mode_frame, text="🛡️ DEFENSE",
            font=("Segoe UI", 16, "bold"),
            text_color=Colors.SUCCESS_GREEN
        )
        self.mode_badge.pack(side="left")
    
    def _build_left_panel(self, parent) -> None:
        """Build premium left control panel with glassmorphism."""
        left_panel = ctk.CTkFrame(
            parent, fg_color=Colors.BG_SURFACE_ELEVATED, width=250,
            corner_radius=16, border_width=1, border_color=Colors.BORDER_DARK
        )
        left_panel.grid(row=0, column=0, sticky="ns", padx=(0, 12))
        left_panel.grid_propagate(False)
        
        # Mode selection header
        ctk.CTkLabel(
            left_panel, text="MODE SELECTION",
            font=("Segoe UI", 12, "bold"),
            text_color=Colors.CYAN_PRIMARY
        ).pack(pady=(16, 12), padx=16)
        
        # Mode toggle frame
        mode_toggle_frame = ctk.CTkFrame(
            left_panel, fg_color=Colors.BG_SURFACE_DARK,
            corner_radius=12, border_width=0
        )
        mode_toggle_frame.pack(pady=12, padx=16, fill="x")
        mode_toggle_frame.grid_columnconfigure((0, 1), weight=1)
        
        self.defense_btn = ctk.CTkButton(
            mode_toggle_frame, text="🛡️ DEFENSE",
            command=self._set_defense_mode,
            fg_color=Colors.SUCCESS_GREEN,
            hover_color=Colors.CYAN_PRIMARY,
            corner_radius=10,
            font=("Segoe UI", 11, "bold")
        )
        self.defense_btn.grid(row=0, column=0, sticky="ew", padx=2, pady=6)
        
        self.attack_btn = ctk.CTkButton(
            mode_toggle_frame, text="⚔️ ATTACK",
            command=self._set_attack_mode,
            fg_color=Colors.BG_SURFACE_ELEVATED,
            hover_color=Colors.PURPLE_ATTACK,
            border_width=2,
            border_color=Colors.BORDER_DARK,
            corner_radius=10,
            font=("Segoe UI", 11, "bold")
        )
        self.attack_btn.grid(row=0, column=1, sticky="ew", padx=2, pady=6)
        
        # Separator
        sep1 = ctk.CTkLabel(
            left_panel, text="", fg_color=Colors.BORDER_DARK, height=1
        )
        sep1.pack(pady=12, padx=16, fill="x")
        
        # Attack controls frame
        self.attack_controls_frame = ctk.CTkFrame(left_panel, fg_color="transparent")
        self.attack_controls_frame.pack(pady=12, padx=16, fill="x")
        
        ctk.CTkLabel(
            self.attack_controls_frame, text="ATTACK CONTROLS",
            font=("Segoe UI", 11, "bold"),
            text_color=Colors.PURPLE_ATTACK
        ).pack(pady=(0, 10))
        
        # Attack type selector
        ctk.CTkLabel(
            self.attack_controls_frame, text="Attack Type",
            font=("Segoe UI", 10, "bold"),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w", padx=4)
        
        self.attack_type_var = tk.StringVar(value="DEAUTH")
        self.attack_type_dropdown = ctk.CTkComboBox(
            self.attack_controls_frame,
            values=["Deauthentication", "Beacon Flood"],
            variable=self.attack_type_var,
            font=("Segoe UI", 10),
            fg_color=Colors.BG_SURFACE_SUBTLE,
            border_color=Colors.BORDER_DARK
        )
        self.attack_type_dropdown.pack(fill="x", pady=(4, 10), padx=4)
        self.attack_type_var.trace_add('write', lambda *a: self._on_attack_type_changed())

        # Attack-specific channel selector (visible when DEAUTH selected)
        self.attack_channel_var = tk.StringVar(value=self.channel_var.get())
        self.attack_channel_dropdown = ctk.CTkComboBox(
            self.attack_controls_frame,
            values=[],
            variable=self.attack_channel_var,
            font=("Segoe UI", 10),
            fg_color=Colors.BG_SURFACE_SUBTLE,
            border_color=Colors.BORDER_DARK
        )
        self.attack_channel_dropdown.pack(fill="x", pady=(0, 10), padx=4)
        self.attack_channel_dropdown.configure(state="normal")
        # Update dashboard when attack channel changes
        try:
            self.attack_channel_var.trace_add('write', lambda *a: self._on_attack_channel_changed())
        except Exception:
            pass
        
        # Attack buttons frame
        buttons_frame = ctk.CTkFrame(self.attack_controls_frame, fg_color="transparent")
        buttons_frame.pack(fill="x", pady=6)
        buttons_frame.grid_columnconfigure((0, 1), weight=1)
        
        self.start_attack_btn = ctk.CTkButton(
            buttons_frame, text="▶ START",
            command=self._on_start_attack,
            fg_color=Colors.SUCCESS_GREEN,
            hover_color=Colors.WARNING_ORANGE,
            corner_radius=10,
            font=("Segoe UI", 10, "bold")
        )
        self.start_attack_btn.grid(row=0, column=0, sticky="ew", padx=(0, 3))
        
        self.stop_attack_btn = ctk.CTkButton(
            buttons_frame, text="⬛ STOP",
            command=self._on_stop_attack,
            fg_color=Colors.ALERT_RED,
            hover_color=Colors.WARNING_ORANGE,
            corner_radius=10,
            font=("Segoe UI", 10, "bold")
        )
        self.stop_attack_btn.grid(row=0, column=1, sticky="ew", padx=(3, 0))
        
        # Attack status
        ctk.CTkLabel(
            self.attack_controls_frame, text="Status",
            font=("Segoe UI", 10, "bold"),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w", padx=4, pady=(8, 4))
        
        self.attack_status_label = ctk.CTkLabel(
            self.attack_controls_frame, text="🟢 IDLE",
            font=("Segoe UI", 11, "bold"),
            text_color=Colors.SUCCESS_GREEN
        )
        self.attack_status_label.pack(anchor="w", padx=12)
        
        # Hide attack controls initially
        self.attack_controls_frame.pack_forget()
        
        # Separator
        sep2 = ctk.CTkLabel(left_panel, text="", fg_color=Colors.BORDER_DARK, height=1)
        sep2.pack(pady=12, padx=16, fill="x")
        
        # Quick actions
        ctk.CTkLabel(
            left_panel, text="QUICK ACTIONS",
            font=("Segoe UI", 12, "bold"),
            text_color=Colors.CYAN_PRIMARY
        ).pack(pady=(0, 10), padx=16)
        
        self.status_btn = ctk.CTkButton(
            left_panel, text="🔍 STATUS",
            command=self._on_status_clicked,
            fg_color=Colors.CYAN_GLOW,
            hover_color=Colors.CYAN_PRIMARY,
            corner_radius=10
        )
        self.status_btn.pack(fill="x", padx=16, pady=4)
        
        clear_btn = ctk.CTkButton(
            left_panel, text="🗑️ CLEAR LOGS",
            command=self._on_clear_logs,
            fg_color=Colors.CYAN_GLOW,
            hover_color=Colors.WARNING_ORANGE,
            corner_radius=10
        )
        clear_btn.pack(fill="x", padx=16, pady=4)
        
        export_btn = ctk.CTkButton(
            left_panel, text="💾 EXPORT",
            command=self._on_export_logs,
            fg_color=Colors.CYAN_GLOW,
            hover_color=Colors.SUCCESS_GREEN,
            corner_radius=10
        )
        export_btn.pack(fill="x", padx=16, pady=4)
        
        # Mock mode toggle
        mock_btn = ctk.CTkButton(
            left_panel, text="⚙️ MOCK MODE",
            command=self._toggle_mock_mode,
            fg_color=Colors.BG_SURFACE_DARK,
            hover_color=Colors.CYAN_GLOW,
            border_width=1,
            border_color=Colors.BORDER_LIGHT,
            corner_radius=10
        )
        mock_btn.pack(fill="x", padx=16, pady=(10, 4))
        
        # Help button
        help_btn = ctk.CTkButton(
            left_panel, text="❓ HELP",
            command=self._show_help,
            fg_color=Colors.BG_SURFACE_DARK,
            hover_color=Colors.CYAN_GLOW,
            border_width=1,
            border_color=Colors.BORDER_LIGHT,
            corner_radius=10
        )
        help_btn.pack(fill="x", padx=16, pady=4)
    
    def _build_center_panel(self, parent) -> None:
        """Build premium center monitoring panel with glassmorphism."""
        center_panel = ctk.CTkFrame(
            parent, fg_color=Colors.BG_SURFACE_ELEVATED,
            corner_radius=16, border_width=1, border_color=Colors.BORDER_DARK
        )
        center_panel.grid(row=0, column=1, sticky="nsew", padx=(0, 12))
        center_panel.grid_rowconfigure(1, weight=1)
        center_panel.grid_columnconfigure(0, weight=1)
        
        # Header
        header_frame = ctk.CTkFrame(center_panel, fg_color="transparent")
        header_frame.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 10))
        header_frame.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(
            header_frame, text="LIVE MONITOR",
            font=("Segoe UI", 13, "bold"),
            text_color=Colors.CYAN_PRIMARY
        ).grid(row=0, column=0, sticky="w")
        
        # Console controls
        controls_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        controls_frame.grid(row=0, column=1, sticky="e")
        
        self.auto_scroll_var = tk.BooleanVar(value=True)
        auto_scroll_check = ctk.CTkCheckBox(
            controls_frame, text="Auto-scroll",
            variable=self.auto_scroll_var,
            font=("Segoe UI", 10)
        )
        auto_scroll_check.pack(side="left", padx=6)
        
        # Search frame
        search_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        search_frame.grid(row=0, column=2, sticky="e", padx=(12, 0))
        
        ctk.CTkLabel(
            search_frame, text="Filter",
            font=("Segoe UI", 10, "bold"),
            text_color=Colors.TEXT_SECONDARY
        ).pack(side="left", padx=(0, 6))
        
        self.search_var = tk.StringVar()
        self.search_entry = ctk.CTkEntry(
            search_frame, textvariable=self.search_var,
            placeholder_text="Search logs...",
            font=("Segoe UI", 10),
            width=160,
            fg_color=Colors.BG_SURFACE_DARK,
            border_color=Colors.BORDER_DARK
        )
        self.search_entry.pack(side="left", padx=6)
        self.search_var.trace("w", self._on_search_logs)
        
        # Console
        console_frame = ctk.CTkFrame(
            center_panel, fg_color=Colors.BG_SURFACE_SUBTLE,
            corner_radius=12, border_width=1, border_color=Colors.BORDER_DARK
        )
        console_frame.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 12))
        console_frame.grid_rowconfigure(0, weight=1)
        console_frame.grid_columnconfigure(0, weight=1)
        
        self.console_text = tk.Text(
            console_frame,
            bg=Colors.BG_DEEP_BLACK,
            fg=Colors.TEXT_PRIMARY,
            font=("Consolas", 11),
            insertbackground=Colors.CYAN_PRIMARY,
            selectbackground=Colors.CYAN_GLOW,
            relief=tk.FLAT,
            padx=12,
            pady=10,
            wrap=tk.WORD
        )
        self.console_text.grid(row=0, column=0, sticky="nsew")
        
        # Configure color tags
        self.console_text.tag_config("info", foreground=Colors.INFO_BLUE)
        self.console_text.tag_config("success", foreground=Colors.SUCCESS_GREEN)
        self.console_text.tag_config("warning", foreground=Colors.WARNING_ORANGE)
        self.console_text.tag_config("alert", foreground=Colors.ALERT_RED)
        self.console_text.tag_config("error", foreground=Colors.ALERT_RED)
        
        # Scrollbar
        scrollbar = ctk.CTkScrollbar(console_frame, command=self.console_text.yview)
        scrollbar.grid(row=0, column=1, sticky="ns", padx=(0, 6))
        self.console_text.config(yscrollcommand=scrollbar.set)
        
        # Status cards
        cards_frame = ctk.CTkFrame(center_panel, fg_color="transparent")
        cards_frame.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 16))
        cards_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)
        
        self.attacks_card = PremiumStatusCard(cards_frame, "Attacks", "0", "🔴")
        self.attacks_card.grid(row=0, column=0, sticky="ew", padx=4)
        
        self.channel_card = PremiumStatusCard(cards_frame, "Channel", "1", "📡")
        self.channel_card.grid(row=0, column=1, sticky="ew", padx=4)
        
        self.packets_card = PremiumStatusCard(cards_frame, "Packets", "0", "📊")
        self.packets_card.grid(row=0, column=2, sticky="ew", padx=4)
        
        self.uptime_card = PremiumStatusCard(cards_frame, "Uptime", "00:00:00", "⏱️")
        self.uptime_card.grid(row=0, column=3, sticky="ew", padx=4)

        # --- Scan UI: placed above the status cards (compact) ---
        scan_frame = ctk.CTkFrame(center_panel, fg_color=Colors.BG_SURFACE_SUBTLE,
                     corner_radius=12, border_width=1, border_color=Colors.BORDER_DARK)
        scan_frame.grid(row=3, column=0, sticky="ew", padx=16, pady=(0, 12))
        scan_frame.grid_columnconfigure(0, weight=1)

        # Scan controls row
        controls = ctk.CTkFrame(scan_frame, fg_color="transparent")
        controls.pack(fill="x", padx=8, pady=(8, 4))

        self.scan_btn = ctk.CTkButton(controls, text="Scan WiFi Networks",
                          command=self._on_scan_clicked,
                          fg_color=Colors.CYAN_GLOW, hover_color=Colors.CYAN_PRIMARY,
                          corner_radius=8)
        self.scan_btn.pack(side="left", padx=(0, 8))

        ctk.CTkLabel(controls, text="Select Channel:", text_color=Colors.TEXT_SECONDARY,
                 font=("Segoe UI", 10, "bold")).pack(side="left", padx=(6, 4))

        self.channel_dropdown = ctk.CTkComboBox(controls, values=[], variable=self.channel_var,
                            width=120, font=("Segoe UI", 10),
                            fg_color=Colors.BG_SURFACE_DARK, border_color=Colors.BORDER_DARK,
                            command=self._on_channel_selected)
        self.channel_dropdown.pack(side="left", padx=(0, 8))

        # Currently selected channel label
        self.selected_channel_label = ctk.CTkLabel(controls, text="Channel: -",
                               text_color=Colors.TEXT_PRIMARY,
                               font=("Segoe UI", 10, "bold"))
        self.selected_channel_label.pack(side="left", padx=(8, 0))

        # Treeview for scan results
        table_frame = ctk.CTkFrame(scan_frame, fg_color=Colors.BG_SURFACE_SUBTLE)
        table_frame.pack(fill="both", expand=True, padx=8, pady=(4, 12))

        self.scan_tree = ttk.Treeview(table_frame, columns=("ssid", "rssi", "channel"), show="headings", height=6)
        self.scan_tree.heading("ssid", text="SSID")
        self.scan_tree.heading("rssi", text="RSSI")
        self.scan_tree.heading("channel", text="Channel")
        self.scan_tree.column("ssid", width=300, anchor="w")
        self.scan_tree.column("rssi", width=80, anchor="center")
        self.scan_tree.column("channel", width=80, anchor="center")

        # Embed the Treeview using a regular Tkinter Scrollbar
        table_scroll = tk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.scan_tree.yview)
        self.scan_tree.configure(yscrollcommand=table_scroll.set)
        self.scan_tree.pack(side="left", fill="both", expand=True)
        table_scroll.pack(side="right", fill="y")
        # Style Treeview to match app theme
        try:
            style = ttk.Style()
            style.theme_use('clam')
            style.configure('Treeview',
                            background=Colors.BG_SURFACE_SUBTLE,
                            foreground=Colors.TEXT_PRIMARY,
                            fieldbackground=Colors.BG_SURFACE_SUBTLE,
                            bordercolor=Colors.BORDER_DARK,
                            rowheight=22)
            style.configure('Treeview.Heading',
                            background=Colors.BG_SURFACE_DARK,
                            foreground=Colors.CYAN_PRIMARY,
                            relief='flat')
        except Exception:
            pass
    
    def _build_right_panel(self, parent) -> None:
        """Build premium right statistics panel with beautiful graphs."""
        right_panel = ctk.CTkFrame(
            parent, fg_color=Colors.BG_SURFACE_ELEVATED, width=280,
            corner_radius=16, border_width=1, border_color=Colors.BORDER_DARK
        )
        right_panel.grid(row=0, column=2, sticky="ns")
        right_panel.grid_propagate(False)
        
        # Header
        ctk.CTkLabel(
            right_panel, text="STATISTICS",
            font=("Segoe UI", 13, "bold"),
            text_color=Colors.CYAN_PRIMARY
        ).pack(pady=(16, 12), padx=16)
        
        # Graph frame with glassmorphism
        graph_frame = ctk.CTkFrame(
            right_panel, fg_color=Colors.BG_SURFACE_SUBTLE,
            corner_radius=12, border_width=1, border_color=Colors.BORDER_DARK
        )
        graph_frame.pack(pady=12, padx=16, fill="both", expand=True)
        
        # Initialize matplotlib with premium styling
        self.fig = Figure(figsize=(4, 3), dpi=80, facecolor=Colors.BG_SURFACE_SUBTLE)
        self.ax = self.fig.add_subplot(111, facecolor=Colors.BG_SURFACE_SUBTLE)
        self.ax.set_title("Packet Rate (packets/s)", color=Colors.TEXT_PRIMARY, fontsize=11, pad=10)
        self.ax.tick_params(colors=Colors.TEXT_SECONDARY, labelsize=9)
        self.ax.spines['bottom'].set_color(Colors.BORDER_DARK)
        self.ax.spines['left'].set_color(Colors.BORDER_DARK)
        self.ax.spines['top'].set_visible(False)
        self.ax.spines['right'].set_visible(False)
        self.ax.grid(True, alpha=0.1, color=Colors.BORDER_DARK, linestyle='--')
        
        self.canvas = FigureCanvasTkAgg(self.fig, master=graph_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=8, pady=8)
        
        # Device status frame
        status_frame = ctk.CTkFrame(right_panel, fg_color="transparent")
        status_frame.pack(pady=12, padx=16, fill="x")
        
        ctk.CTkLabel(
            status_frame, text="DEVICE STATUS",
            font=("Segoe UI", 11, "bold"),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w", pady=(0, 10))
        
        # LED indicator
        led_frame = ctk.CTkFrame(status_frame, fg_color="transparent")
        led_frame.pack(fill="x", pady=4)
        
        self.led_canvas = tk.Canvas(
            led_frame, width=22, height=22,
            bg=Colors.BG_SURFACE_ELEVATED,
            highlightthickness=0
        )
        self.led_canvas.pack(side="left", padx=(4, 10))
        self.led_canvas.create_oval(2, 2, 20, 20, fill=Colors.SUCCESS_GREEN,
                                   outline=Colors.SUCCESS_GREEN)
        
        ctk.CTkLabel(
            led_frame, text="LED: READY",
            font=("Segoe UI", 10),
            text_color=Colors.TEXT_PRIMARY
        ).pack(side="left")
        
        # Buzzer status
        buzzer_frame = ctk.CTkFrame(status_frame, fg_color="transparent")
        buzzer_frame.pack(fill="x", pady=4)
        
        ctk.CTkLabel(
            buzzer_frame, text="🔔 Buzzer: OFF",
            font=("Segoe UI", 10),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", padx=4)
        
        # Operation status
        operation_frame = ctk.CTkFrame(status_frame, fg_color="transparent")
        operation_frame.pack(fill="x", pady=4)
        
        ctk.CTkLabel(
            operation_frame, text="Operation: IDLE",
            font=("Segoe UI", 10),
            text_color=Colors.TEXT_PRIMARY
        ).pack(anchor="w", padx=4)
        
        # Stats summary
        sep = ctk.CTkLabel(right_panel, text="", fg_color=Colors.BORDER_DARK, height=1)
        sep.pack(pady=12, padx=16, fill="x")
        
        summary_frame = ctk.CTkFrame(right_panel, fg_color="transparent")
        summary_frame.pack(pady=12, padx=16, fill="x")
        
        ctk.CTkLabel(
            summary_frame, text="SESSION SUMMARY",
            font=("Segoe UI", 11, "bold"),
            text_color=Colors.TEXT_SECONDARY
        ).pack(anchor="w", pady=(0, 8))
        
        self.summary_text = tk.Text(
            summary_frame, height=8, width=30,
            bg=Colors.BG_SURFACE_SUBTLE,
            fg=Colors.TEXT_PRIMARY,
            font=("Consolas", 10),
            relief=tk.FLAT,
            padx=8,
            pady=8,
            border=0
        )
        self.summary_text.pack(fill="both", expand=True)
        self.summary_text.insert("1.0", "Start time: -\nDuration: 00:00:00\nAttacks: 0\nMax Rate: 0/s\nLogs: 0\n")
        self.summary_text.config(state=tk.DISABLED)
    
    def _build_status_bar(self) -> None:
        """Build premium status bar with modern design."""
        status_bar = ctk.CTkFrame(
            self, fg_color=Colors.BG_SURFACE_ELEVATED, height=50,
            border_width=1, border_color=Colors.BORDER_DARK
        )
        status_bar.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 12))
        status_bar.grid_columnconfigure(1, weight=1)
        
        self.connection_status_label = ctk.CTkLabel(
            status_bar, text="Status: DISCONNECTED",
            font=("Segoe UI", 10),
            text_color=Colors.ALERT_RED
        )
        self.connection_status_label.grid(row=0, column=0, sticky="w", padx=16, pady=12)
        
        self.last_command_label = ctk.CTkLabel(
            status_bar, text="Last Command: -",
            font=("Segoe UI", 10),
            text_color=Colors.TEXT_SECONDARY
        )
        self.last_command_label.grid(row=0, column=1, sticky="ew", padx=16, pady=12)
        
        self.response_time_label = ctk.CTkLabel(
            status_bar, text="Response: -",
            font=("Segoe UI", 10),
            text_color=Colors.TEXT_SECONDARY
        )
        self.response_time_label.grid(row=0, column=2, sticky="e", padx=16, pady=12)
    
    # ===== Event Handlers =====
    
    def _refresh_ports(self) -> None:
        """Refresh available COM ports."""
        ports = SerialHandler.get_available_ports() or ["COM1", "COM3", "COM4"]
        self.port_dropdown.configure(values=ports)
    
    def _on_connect_clicked(self) -> None:
        """Handle connect button click with retry logic."""
        if self.serial_handler.is_connected:
            self.serial_handler.disconnect()
        else:
            port = self.com_port_var.get()
            
            if not port or port == "No ports available":
                self._add_log("ERROR: No COM port selected", "alert")
                messagebox.showerror("Connection Error", "Please select a valid COM port")
                return
            
            config.set("last_com_port", port)
            
            # Disable button during connection
            self.connect_btn.configure(state="disabled", text="Connecting...")
            
            def connect_thread():
                """Background thread for connection attempts with retry logic."""
                try:
                    # Retry logic
                    max_retries = 3
                    for attempt in range(1, max_retries + 1):
                        self._add_log(f"Connection attempt {attempt}/{max_retries}...", "info")
                        
                        if self.mock_mode:
                            handler = MockSerialHandler()
                            if handler.connect(port):
                                self.serial_handler = handler
                                self.serial_handler.on_data_received = self._on_serial_data
                                self.serial_handler.on_connected = self._on_connected
                                self.serial_handler.on_disconnected = self._on_disconnected
                                self.after(100, lambda: self.connect_btn.configure(state="normal"))
                                return
                        else:
                            # Real device connection
                            if self.serial_handler.connect(port, verify=True):
                                self._add_log(f"Connected successfully on attempt {attempt}", "success")
                                self.after(100, lambda: self.connect_btn.configure(state="normal"))
                                return
                        
                        # Wait before retry (but not after last attempt)
                        if attempt < max_retries:
                            self._add_log(f"Retrying in 1 second...", "warning")
                            time.sleep(1)
                    
                    # All retries failed
                    self._add_log("Connection failed after all retries", "alert")
                    self.after(100, lambda: self.connect_btn.configure(state="normal", text="Connect"))
                    self.after(100, lambda: messagebox.showerror(
                        "Connection Failed",
                        f"Failed to connect to {port}\n\n"
                        "Troubleshooting tips:\n"
                        "• Verify USB cable is connected\n"
                        "• Verify COM port is correct (check Arduino IDE)\n"
                        "• Try a different USB cable\n"
                        "• Close Arduino Serial Monitor if open\n"
                        "• Check that ESP8266 firmware is loaded"
                    ))
                
                except Exception as e:
                    self._add_log(f"Connection error: {e}", "alert")
                    self.after(100, lambda: self.connect_btn.configure(state="normal", text="Connect"))
                    self.after(100, lambda: messagebox.showerror("Connection Error", str(e)))
            
            # Start connection in background thread
            thread = threading.Thread(target=connect_thread, daemon=True)
            thread.start()
    
    def _on_connected(self) -> None:
        """Handle device connection."""
        self.connect_btn.configure(text="Disconnect")
        self.status_indicator.set_connected(True)
        self.connection_status_label.configure(
            text="Status: CONNECTED", text_color=Colors.SUCCESS_GREEN
        )
        self._add_log("Device connected successfully", "success")
    
    def _on_disconnected(self) -> None:
        """Handle device disconnection."""
        self.connect_btn.configure(text="Connect")
        self.status_indicator.set_connected(False)
        self.connection_status_label.configure(
            text="Status: DISCONNECTED", text_color=Colors.ALERT_RED
        )
        self._add_log("Device disconnected", "warning")
    
    def _on_serial_data(self, data: str) -> None:
        """Handle received serial data.
        
        Args:
            data: Received data string
        """
        # If a scan is in progress, attempt to parse scan lines first
        if getattr(self, "scan_in_progress", False):
            line = data.strip()
            # Detect explicit end marker
            if any(k in line.upper() for k in ("SCAN_DONE", "SCAN_COMPLETE", "END_SCAN")):
                self.scan_in_progress = False
                self._add_log("WiFi scan completed", "success")
                self._update_scan_table()
                return

            parsed = self._parse_scan_line(line)
            if parsed:
                self.scan_results.append(parsed)
                # show incremental row
                self.scan_tree.insert("", tk.END, values=(parsed['ssid'], parsed['rssi'], parsed['channel']))
                return

        # Parse and categorize data (non-scan)
        if "DEAUTH" in data.upper():
            self._add_log(data, "alert")
            self.data_logger.record_attack_detected(data)
        elif "MODE_CHANGED" in data.upper():
            self._add_log(f"Mode changed: {data}", "info")
        elif "ERROR" in data.upper():
            self._add_log(data, "error")
        else:
            self._add_log(data, "info")
        
        # Update response time
        if self.serial_handler.last_response_time > 0:
            self.response_time_label.configure(
                text=f"Response: {self.serial_handler.last_response_time*1000:.1f}ms"
            )

    # ---- Scan helpers ----
    def _on_scan_clicked(self) -> None:
        """Initiate WiFi scan by sending SCAN command to device."""
        if not self.serial_handler.is_connected:
            messagebox.showwarning("Not Connected", "Please connect to device first")
            return

        # Clear previous results
        for row in self.scan_tree.get_children():
            self.scan_tree.delete(row)
        self.scan_results = []
        self.scan_in_progress = True
        self._add_log("Starting WiFi scan...", "info")
        try:
            self.serial_handler.send_command("SCAN")
        except Exception as e:
            self._add_log(f"Failed to start scan: {e}", "error")
            self.scan_in_progress = False

    def _on_attack_type_changed(self) -> None:
        """Enable channel selector when Deauthentication is chosen."""
        val = self.attack_type_var.get() or ""
        if 'Deauth' in val or 'AUTH' in val.upper():
            # populate values from latest scan results and enable
            try:
                self._update_scan_table()
                self.attack_channel_dropdown.configure(state="normal")
            except Exception:
                pass
        else:
            try:
                self.attack_channel_dropdown.configure(state="disabled")
            except Exception:
                pass

    def _parse_scan_line(self, line: str) -> Optional[dict]:
        """Parse a single scan result line into ssid, rssi, channel.

        This uses heuristics to handle common formats like:
        "MySSID,-60,6" or "SSID: MySSID, RSSI: -60, CH: 6".
        Returns dict or None if parsing failed.
        """
        if not line or len(line) < 3:
            return None

        # Try CSV style first
        parts = [p.strip() for p in re.split(r'[;,|]', line) if p.strip()]
        ssid = None
        rssi = None
        channel = None

        # If the first token looks like an SSID and others are numeric
        if len(parts) >= 3 and re.search(r"\d", parts[1]):
            # guess order: ssid, rssi, channel
            ssid = parts[0]
            m_rssi = re.search(r"-?\d+", parts[1])
            if m_rssi:
                rssi = m_rssi.group(0)
            m_ch = re.search(r"\d+", parts[2])
            if m_ch:
                channel = m_ch.group(0)

        # Fallback: look for labeled tokens
        if not ssid:
            m_ssid = re.search(r"SSID[:=]\s*\"?([^\",]+)\"?", line, re.IGNORECASE)
            if m_ssid:
                ssid = m_ssid.group(1).strip()

        if not rssi:
            m_rssi = re.search(r"RSSI[:=]?\s*(-?\d+)", line, re.IGNORECASE)
            if m_rssi:
                rssi = m_rssi.group(1)

        if not channel:
            m_ch = re.search(r"CH(?:ANNEL)?[:=]?\s*(\d{1,2})", line, re.IGNORECASE)
            if m_ch:
                channel = m_ch.group(1)

        # Last resort: find any numbers and assign
        if not channel:
            nums = re.findall(r"-?\d+", line)
            if len(nums) >= 1:
                # assume last number is channel if small
                for n in reversed(nums):
                    ni = int(n)
                    if 1 <= ni <= 165:
                        channel = str(ni)
                        break

        if not ssid:
            # maybe line starts with SSID without label
            tokens = line.split()
            if tokens:
                ssid = tokens[0]

        if ssid and (rssi is not None) and (channel is not None):
            return {"ssid": ssid, "rssi": rssi, "channel": channel}

        return None

    def _update_scan_table(self) -> None:
        """Populate channel dropdown from unique channels and update UI."""
        # Populate unique channels
        channels = sorted({int(r['channel']) for r in self.scan_results if r.get('channel')}, key=int)
        channel_vals = [str(c) for c in channels]
        if channel_vals:
            self.channel_dropdown.configure(values=channel_vals)
            # also populate attack channel selector
            try:
                self.attack_channel_dropdown.configure(values=channel_vals)
                if not self.attack_channel_var.get() or self.attack_channel_var.get() not in channel_vals:
                    self.attack_channel_var.set(channel_vals[0])
            except Exception:
                pass
            # Set default selected channel if not set
            sel = self.channel_var.get()
            if not sel or sel not in channel_vals:
                self.channel_var.set(channel_vals[0])
                self.selected_channel_label.configure(text=f"Channel: {channel_vals[0]}")
                # Update channel card
                self.channel_card.update_value(channel_vals[0])
        else:
            self.channel_dropdown.configure(values=[])
            self.selected_channel_label.configure(text="Channel: -")

    def _on_channel_selected(self, value: str) -> None:
        """Handle channel selection from dropdown and send SET_CHANNEL command."""
        if not value:
            return
        try:
            self.serial_handler.send_command(f"SET_CHANNEL {value}")
            self.selected_channel_label.configure(text=f"Channel: {value}")
            self.channel_card.update_value(value)
            self._add_log(f"Set channel to {value}", "info")
        except Exception as e:
            self._add_log(f"Failed to set channel: {e}", "error")

    def _on_attack_channel_changed(self) -> None:
        """When user selects attack channel, update dashboard and send SET_CHANNEL."""
        val = self.attack_channel_var.get()
        if not val:
            return
        # Update visible channel and card
        try:
            self.selected_channel_label.configure(text=f"Channel: {val}")
            self.channel_card.update_value(val)
        except Exception:
            pass

        # Send SET_CHANNEL to device when connected
        try:
            if self.serial_handler and self.serial_handler.is_connected:
                self.serial_handler.send_command(f"SET_CHANNEL {val}")
                self._add_log(f"Set channel to {val} (attack selector)", "info")
        except Exception as e:
            self._add_log(f"Failed to set channel from attack selector: {e}", "error")
    
    def _set_defense_mode(self) -> None:
        """Set device to defense mode."""
        if not self.serial_handler.is_connected:
            messagebox.showwarning("Not Connected", "Please connect to device first")
            return
        
        self.current_mode = "DEFENSE"
        self.mode_badge.configure(text="🛡️ DEFENSE", text_color=Colors.SUCCESS_GREEN)
        self.defense_btn.configure(
            fg_color=Colors.SUCCESS_GREEN,
            border_color=Colors.SUCCESS_GREEN
        )
        self.attack_btn.configure(
            fg_color=Colors.BG_SURFACE_ELEVATED,
            border_color=Colors.BORDER_DARK
        )
        self.attack_controls_frame.pack_forget()
        
        self.serial_handler.send_command("SET_MODE DEFENSE")
        self._add_log("Defense mode activated", "success")
    
    def _set_attack_mode(self) -> None:
        """Set device to attack mode."""
        if not self.serial_handler.is_connected:
            messagebox.showwarning("Not Connected", "Please connect to device first")
            return
        
        if not messagebox.askyesno("Attack Mode", 
                                   "Activate ATTACK MODE?\n\nThis is for controlled "
                                   "penetration testing only."):
            return
        
        self.current_mode = "ATTACK"
        self.mode_badge.configure(text="⚔️ ATTACK", text_color=Colors.PURPLE_ATTACK)
        self.attack_btn.configure(
            fg_color=Colors.PURPLE_ATTACK,
            border_color=Colors.PURPLE_ATTACK
        )
        self.defense_btn.configure(
            fg_color=Colors.BG_SURFACE_ELEVATED,
            border_color=Colors.BORDER_DARK
        )
        self.attack_controls_frame.pack(pady=12, padx=16, fill="x")
        # Populate attack channel selector from latest scan results
        try:
            self._update_scan_table()
            self.attack_channel_dropdown.configure(state="normal")
        except Exception:
            pass

        self.serial_handler.send_command("SET_MODE ATTACK")
        self._add_log("Attack mode activated", "warning")
    
    def _on_start_attack(self) -> None:
        """Start attack."""
        if not self.serial_handler.is_connected:
            messagebox.showwarning("Not Connected", "Please connect to device first")
            return
        
        if not messagebox.askyesno("Start Attack",
                                   "Start attack simulation?\n\n"
                                   "Ensure you have authorization!"):
            return
        
        attack_type = self.attack_type_var.get()
        is_deauth = 'Deauth' in attack_type or 'AUTH' in attack_type.upper()
        if is_deauth:
            # prefer attack-specific channel selection, fallback to global channel_var
            ch = self.attack_channel_var.get() or self.channel_var.get()
            if not ch:
                messagebox.showwarning("No Channel", "Please select a channel to attack on.")
                return
            cmd = f"START_ATTACK DEAUTH {ch}"
        else:
            cmd = "START_ATTACK BEACON"

        self.serial_handler.send_command(cmd)
        self.attack_running = True
        self.attack_status_label.configure(text="🔴 RUNNING", text_color=Colors.ALERT_RED)
        self._add_log(f"Attack started: {attack_type}", "alert")
    
    def _on_stop_attack(self) -> None:
        """Stop attack."""
        if not self.serial_handler.is_connected:
            return
        
        self.serial_handler.send_command("STOP_ATTACK")
        self.attack_running = False
        self.attack_status_label.configure(text="🟢 IDLE", text_color=Colors.SUCCESS_GREEN)
        self._add_log("Attack stopped", "info")
    
    def _on_status_clicked(self) -> None:
        """Request device status."""
        if self.serial_handler.is_connected:
            self.serial_handler.send_command("STATUS")
    
    def _on_clear_logs(self) -> None:
        """Clear console logs."""
        if messagebox.askyesno("Clear Logs", "Clear all logs?"):
            self.console_text.config(state=tk.NORMAL)
            self.console_text.delete("1.0", tk.END)
            self.console_text.config(state=tk.DISABLED)
            self.data_logger.clear_logs()
            self._add_log("Logs cleared", "info")
    
    def _on_export_logs(self) -> None:
        """Export logs to file."""
        file_type = messagebox.askyesnocancel("Export Format",
                                              "Yes for CSV, No for TXT, Cancel to abort")
        if file_type is None:
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv" if file_type else ".txt",
            filetypes=[("CSV files", "*.csv"), ("Text files", "*.txt")]
        )
        
        if filename:
            if file_type:
                path = self.data_logger.export_logs_csv(filename)
            else:
                path = self.data_logger.export_logs_txt(filename)
            
            if path:
                messagebox.showinfo("Export Successful", f"Logs exported to:\n{path}")
                self._add_log(f"Logs exported: {path}", "success")
    
    def _on_search_logs(self, *args) -> None:
        """Handle log search."""
        keyword = self.search_var.get()
        
        self.console_text.config(state=tk.NORMAL)
        self.console_text.delete("1.0", tk.END)
        
        if keyword:
            logs = self.data_logger.filter_logs(keyword)
        else:
            logs = self.data_logger.get_logs()
        
        for log in logs:
            self._display_log(log)
        
        self.console_text.config(state=tk.DISABLED)
    
    def _toggle_mock_mode(self) -> None:
        """Toggle mock mode for testing."""
        self.mock_mode = not self.mock_mode
        mode_text = "MOCK MODE: ON" if self.mock_mode else "MOCK MODE: OFF"
        self._add_log(mode_text, "info" if self.mock_mode else "warning")
    
    def _show_help(self) -> None:
        """Show help dialog."""
        help_text = """NetSentinel - WiFi Security Monitor

DEFENSE MODE:
  • Monitors for WiFi deauthentication attacks
  • Real-time threat detection
  • Tracks attack frequency and patterns

ATTACK MODE:
  • Controlled penetration testing simulations
  • Test network resilience
  • Educational security testing
  
  ⚠️  LEGAL NOTICE:
  • Ensure you have proper authorization
  • Only test on networks you own or have permission
  • Unauthorized access is illegal

KEYBOARD SHORTCUTS:
  • F1: Help
  • F5: Refresh port list
  • Ctrl+L: Clear logs

FEATURES:
  • Real-time serial communication
  • Color-coded log messages
  • Attack statistics and graphs
  • Session export (CSV/TXT)
  • Device status monitoring"""
        
        messagebox.showinfo("Help", help_text)
    
    def _add_log(self, message: str, level: str = "info") -> None:
        """Add log entry to console.
        
        Args:
            message: Log message
            level: Log level (info, success, warning, alert, error)
        """
        self.data_logger.add_log(message, level.upper())
        self._display_log(self.data_logger.get_logs()[-1])
    
    def _display_log(self, log) -> None:
        """Display log entry in console with color coding.
        
        Args:
            log: LogEntry object
        """
        self.console_text.config(state=tk.NORMAL)
        
        # Determine tag based on level
        tag_map = {
            "INFO": "info",
            "SUCCESS": "success",
            "WARNING": "warning",
            "ALERT": "alert",
            "ERROR": "error"
        }
        tag = tag_map.get(log.level, "info")
        
        # Add log line with premium formatting
        self.console_text.insert(tk.END, f"{log}\n", tag)
        
        # Auto-scroll if enabled
        if self.auto_scroll_var.get():
            self.console_text.see(tk.END)
        
        self.console_text.config(state=tk.DISABLED)
    
    def _process_data(self) -> None:
        """Background thread for processing serial data and updating UI."""
        while True:
            try:
                # Update statistics
                stats = self.data_logger.get_statistics()
                self.attacks_card.update_value(str(stats["attacks_detected"]))
                self.uptime_card.update_value(stats["session_duration"])
                
                # Update summary
                self.summary_text.config(state=tk.NORMAL)
                self.summary_text.delete("1.0", tk.END)
                summary = (
                    f"Start: {stats['start_time']}\n"
                    f"Duration: {stats['session_duration']}\n"
                    f"Attacks: {stats['attacks_detected']}\n"
                    f"Max Rate: {stats['max_packet_rate']}/s\n"
                    f"Logs: {stats['total_logs']}\n"
                )
                self.summary_text.insert("1.0", summary)
                self.summary_text.config(state=tk.DISABLED)
                
                # Update graph with premium styling
                history = self.data_logger.get_packet_history(limit=20)
                if history:
                    times = [t[0] for t in history]
                    packets = [p[1] for p in history]
                    
                    self.ax.clear()
                    self.ax.plot(packets, color=Colors.CYAN_PRIMARY, marker='o', 
                               linewidth=2.5, markersize=6)
                    self.ax.set_title("Packet Rate (packets/s)",
                                    color=Colors.TEXT_PRIMARY, fontsize=11)
                    self.ax.tick_params(colors=Colors.TEXT_SECONDARY, labelsize=9)
                    self.ax.spines['bottom'].set_color(Colors.BORDER_DARK)
                    self.ax.spines['left'].set_color(Colors.BORDER_DARK)
                    self.ax.spines['top'].set_visible(False)
                    self.ax.spines['right'].set_visible(False)
                    self.ax.fill_between(range(len(packets)), packets, 
                                        alpha=0.2, color=Colors.CYAN_PRIMARY)
                    self.ax.grid(True, alpha=0.1, color=Colors.BORDER_DARK, linestyle='--')
                    self.ax.set_facecolor(Colors.BG_SURFACE_SUBTLE)
                    
                    self.canvas.draw()
                
                # Update last command
                if self.serial_handler.last_command:
                    self.last_command_label.configure(
                        text=f"Last Command: {self.serial_handler.last_command}"
                    )
                
                time.sleep(1)
            except Exception as e:
                print(f"Data processing error: {e}")
                time.sleep(1)
    
    def _on_closing(self) -> None:
        """Handle window closing."""
        if self.serial_handler.is_connected:
            self.serial_handler.disconnect()
        
        # Save window size
        geometry = self.geometry()
        if geometry:
            width, height = geometry.split('x')[:2]
            height = height.split('+')[0]
            config.set("window_width", int(width))
            config.set("window_height", int(height))
        
        self.destroy()


def main():
    """Main entry point."""
    app = NetSentinelGUI()
    app.mainloop()


if __name__ == "__main__":
    main()
