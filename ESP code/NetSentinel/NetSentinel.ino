/*
 * ═══════════════════════════════════════════════════════════
 *  NetSentinel v2.1 - WiFi Security Guardian
 *  Graduation Project - Cybersecurity Defense & Research Tool
 *  (Minor fixes: channel count calculation + beacon channel sync)
 * ═══════════════════════════════════════════════════════════
 */

#include <ESP8266WiFi.h>
#include <Adafruit_NeoPixel.h>

extern "C" {
#include "user_interface.h"
}

// HARDWARE CONFIGURATION
#define LED_PIN 2           // NeoPixel LED - GPIO2 (D4)
#define LED_NUM 1           // Number of LEDs
#define BUZZER_PIN 5        // Active Buzzer - GPIO5 (D1)

// SYSTEM SETTINGS
#define SERIAL_BAUD 115200
#define CH_TIME 140         // Channel scan time (ms)
#define PKT_RATE 5          // Min packets for attack detection
#define PKT_TIME 1          // Confirmation threshold
#define ALARM_SPEED 1.5     // Alarm song speed multiplier

// WiFi Channels (Egypt/MENA region: 1-13)
const short channels[] = { 1,2,3,4,5,6,7,8,9,10,11,12,13 };

// FIX: compute channel count correctly (avoid sizeof(channels) confusion)
#define CHANNEL_COUNT (sizeof(channels) / sizeof(channels[0]))

// DEVICE MODE & ATTACK TYPE ENUMS
enum DeviceMode {
  DEFENSE,              // Monitor WiFi for attacks
  ATTACK                // Controlled simulation mode
};

enum AttackType {
  NONE,                 // No attack running
  DEAUTH_SIMULATION,    // Deauth frame simulation
  BEACON_FLOOD_SIMULATION  // Beacon flood simulation
};

// GLOBAL STATE VARIABLES
DeviceMode currentMode = DEFENSE;      // Start in DEFENSE mode
AttackType currentAttack = NONE;       // No attack by default
// ===== GUI / Recon Extensions =====
uint8_t selected_attack_channel = 6;   // Controlled by GUI
bool channel_locked = false;           // Prevent hopping during attack

Adafruit_NeoPixel pixels(LED_NUM, LED_PIN, NEO_GRB + NEO_KHZ800);

// Defense Mode Variables
int packet_rate = 0;
int attack_counter = 0;
unsigned long total_attacks = 0;
bool alarm_active = false;

// Attack Mode Variables
unsigned long attack_packet_count = 0;
unsigned long attack_start_time = 0;
uint8_t target_mac[6] = {0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF};  // Broadcast by default
uint8_t ap_mac[6];  // AP MAC for targeted attacks

// Timing & Channel Variables
int ch_index = 0;
unsigned long update_time = 0;
unsigned long ch_time = 0;
unsigned long led_blink_time = 0;
bool led_blink_state = false;

// Alarm Sound Variables
int note_index = 0;
unsigned long song_time = 0;

// MUSICAL NOTES & ALARM MELODY
#define NOTE_C4  262
#define NOTE_D4  294
#define NOTE_E4  330
#define NOTE_F4  349
#define NOTE_G4  392
#define NOTE_A4  440
#define NOTE_B4  494
#define NOTE_C5  523
#define NOTE_D5  587
#define NOTE_E5  659
#define NOTE_F5  698
#define NOTE_G5  784
#define NOTE_A5  880
#define NOTE_B5  988

int alarm_notes[] = {
   NOTE_E4, NOTE_G4, NOTE_A4, NOTE_A4, 0,
   NOTE_A4, NOTE_B4, NOTE_C5, NOTE_C5, 0,
   NOTE_C5, NOTE_D5, NOTE_B4, NOTE_B4, 0,
   NOTE_A4, NOTE_G4, NOTE_A4, 0,
   NOTE_E5, 0, 0, NOTE_F5, 0, 0,
   NOTE_E5, NOTE_E5, 0, NOTE_G5, 0, NOTE_E5, NOTE_D5, 0, 0,
   NOTE_D5, 0, 0, NOTE_C5, 0, 0,
   NOTE_B4, NOTE_C5, 0, NOTE_B4, 0, NOTE_A4
};

int alarm_duration[] = {
  125, 125, 250, 125, 125,
  125, 125, 250, 125, 125,
  125, 125, 250, 125, 125,
  125, 125, 375, 125,
  250, 125, 375, 250, 125, 375,
  125, 125, 125, 125, 125, 125, 125, 125, 375,
  250, 125, 375, 250, 125, 375,
  125, 125, 125, 125, 125, 500
};

// PACKET SNIFFER CALLBACK (DEFENSE MODE)
void sniffer(uint8_t *buf, uint16_t len) {
  if (!buf || len < 28) return;
  if (currentMode != DEFENSE) return;  // Only analyze in DEFENSE mode

  byte pkt_type = buf[12];
  
  // 0xA0 = Disassociation, 0xC0 = Deauthentication
  if (pkt_type == 0xA0 || pkt_type == 0xC0) {
    ++packet_rate;
  }
}

// LED CONTROL FUNCTIONS
void setLED(uint8_t r, uint8_t g, uint8_t b) {
  for(int i=0; i<LED_NUM; ++i)
    pixels.setPixelColor(i, pixels.Color(r, g, b));
  pixels.show();
}

void setLEDDefenseNormal() {
  setLED(0, 100, 0);  // Green - Safe
}

void setLEDDefenseAlert() {
  setLED(120, 0, 0);  // Red - Attack detected
}

void setLEDAttackIdle() {
  setLED(0, 50, 150);  // Blue - Attack mode idle
}

void setLEDAttackRunning(bool blinkState) {
  if (blinkState) {
    setLED(150, 0, 150);  // Purple - Attack active
  } else {
    setLED(0, 0, 0);  // Off
  }
}

// ALARM SOUND SYSTEM
void startAlarm() {
  alarm_active = true;
  note_index = 0;
  song_time = millis();
}

void stopAlarm() {
  alarm_active = false;
  noTone(BUZZER_PIN);
}

void updateAlarm() {
  if (!alarm_active) return;
  
  unsigned long current_time = millis();
  int note_duration = alarm_duration[note_index] * ALARM_SPEED;
  
  if (current_time - song_time >= (unsigned long)note_duration) {
    song_time = current_time;
    note_index = (note_index + 1) % (sizeof(alarm_notes) / sizeof(alarm_notes[0]));
    tone(BUZZER_PIN, alarm_notes[note_index], alarm_duration[note_index] * ALARM_SPEED);
  }
}

// DEFENSE MODE FUNCTIONS
void startDefenseMode() {
  Serial.println("🛡️ Starting DEFENSE MODE...");
  
  currentMode = DEFENSE;
  packet_rate = 0;
  attack_counter = 0;
  
  // Initialize WiFi sniffer
  WiFi.disconnect();
  wifi_set_opmode(STATION_MODE);
  wifi_set_promiscuous_rx_cb(sniffer);
  wifi_set_channel(channels[0]);
  wifi_promiscuous_enable(true);
  
  setLEDDefenseNormal();
  stopAlarm();
  
  Serial.println("✓ Defense mode active");
  Serial.println("✓ Monitoring WiFi traffic...");
}

void stopDefenseMode() {
  wifi_promiscuous_enable(false);
  stopAlarm();
  Serial.println("✓ Defense mode stopped");
}

/*
 * Main defense loop - analyzes packet rates and triggers alerts
 * Non-blocking design using millis() for timing
 */
void handleDefenseLoop() {
  unsigned long current_time = millis();

  // FIX: use CHANNEL_COUNT (number of channels) instead of sizeof(channels) (bytes)
  if (current_time - update_time >= (CHANNEL_COUNT * CH_TIME)) {
    update_time = current_time;

    // Analyze packet rate
    if (packet_rate >= PKT_RATE) {
      ++attack_counter;
    } else {
      if (attack_counter >= PKT_TIME) {
        // Attack ended
        stopAlarm();
        setLEDDefenseNormal();
        Serial.println("✅ ATTACK STOPPED");
      }
      attack_counter = 0;
    }

    // Confirm attack detection
    if (attack_counter == PKT_TIME) {
      startAlarm();
      setLEDDefenseAlert();
      total_attacks++;
      Serial.println("⚠️  ATTACK DETECTED!");
    }

    // Status logging
    Serial.print("📊 Ch");
    Serial.print(channels[ch_index]);
    Serial.print(" | Pkts/s: ");
    Serial.print(packet_rate);
    Serial.print(" | Attacks: ");
    Serial.println(total_attacks);

    packet_rate = 0;
  }

  // Channel hopping (use count)
  if (CHANNEL_COUNT > 1 && current_time - ch_time >= CH_TIME) {
    ch_time = current_time;
    ch_index = (ch_index + 1) % CHANNEL_COUNT;
    // only hop if not locked for an attack
    if (!channel_locked) {
      wifi_set_channel(channels[ch_index]);
    }
  }

  // Update alarm sound
  updateAlarm();
}

// ATTACK MODE FUNCTIONS
void startAttackMode() {
  Serial.println("⚔️  Starting ATTACK MODE...");
  
  currentMode = ATTACK;
  currentAttack = NONE;
  
  // Stop defense operations
  wifi_promiscuous_enable(false);
  stopAlarm();
  
  setLEDAttackIdle();
  
  Serial.println("✓ Attack mode active (IDLE)");
  Serial.println("ℹ️  Waiting for attack command...");
}

void stopAttackMode() {
  stopAttack();
  Serial.println("✓ Attack mode stopped");
}

/*
 * Starts specific attack simulation
 * Called by GUI control commands
 */
void startAttack(AttackType type) {
  if (currentMode != ATTACK) {
    Serial.println("❌ Error: Not in ATTACK mode");
    return;
  }
  
  currentAttack = type;
  attack_packet_count = 0;
  attack_start_time = millis();
  led_blink_time = millis();
  led_blink_state = false;
  
  // Initialize WiFi for packet injection
  WiFi.disconnect();
  WiFi.mode(WIFI_OFF);
  delay(100);
  wifi_set_opmode(STATION_MODE);
  wifi_promiscuous_enable(0);
  
  // lock hopping while an attack is running
  channel_locked = true;
  
  switch(type) {
    case DEAUTH_SIMULATION:
      Serial.println("🚀 Starting DEAUTH SIMULATION...");
      Serial.println("📡 Broadcasting deauthentication frames...");
      Serial.println("⚡ Using multi-directional attack pattern");
      
      // Generate random AP MAC for this session
      ap_mac[0] = 0x00 | (random(0, 16) << 1);  // Valid unicast MAC
      for(int i = 1; i < 6; i++) {
        ap_mac[i] = random(256);
      }
      Serial.print("🎯 Simulated AP MAC: ");
      for(int i = 0; i < 6; i++) {
        if (ap_mac[i] < 16) Serial.print("0");
        Serial.print(ap_mac[i], HEX);
        if (i < 5) Serial.print(":");
      }
      Serial.println();
      
      // Enable promiscuous mode for packet injection
      wifi_promiscuous_enable(1);
      
      // Use selected_attack_channel instead of hardcoded 6
      wifi_set_channel(selected_attack_channel);
      Serial.print("📻 Channel: ");
      Serial.println(selected_attack_channel);
      break;
      
    case BEACON_FLOOD_SIMULATION:
      Serial.println("🚀 Starting BEACON FLOOD SIMULATION...");
      Serial.println("📡 Creating fake WiFi networks...");
      // Enable promiscuous mode for packet injection
      wifi_promiscuous_enable(1);
      // Use selected channel if valid
      if (selected_attack_channel >= 1 && selected_attack_channel <= 13) {
        wifi_set_channel(selected_attack_channel);
        Serial.print("📻 Beacon flood using selected channel: ");
        Serial.println(selected_attack_channel);
      } else {
        uint8_t rch = random(1,14);
        wifi_set_channel(rch);
        Serial.print("📻 Beacon flood using random channel: ");
        Serial.println(rch);
      }
      break;
      
    default:
      Serial.println("❌ Unknown attack type");
      currentAttack = NONE;
      channel_locked = false;
      return;
  }
  
  Serial.println("✓ Attack simulation running");
  Serial.println("ℹ️  Send STOP_ATTACK to terminate");
}

void stopAttack() {
  if (currentAttack != NONE) {
    Serial.println("⏹️  Stopping attack simulation...");
    
    unsigned long duration = (millis() - attack_start_time) / 1000;
    Serial.print("📊 Attack duration: ");
    Serial.print(duration);
    Serial.println(" seconds");
    Serial.print("📊 Packets sent: ");
    Serial.println(attack_packet_count);
    
    // Calculate packets per second
    if (duration > 0) {
      Serial.print("📊 Average rate: ");
      Serial.print(attack_packet_count / duration);
      Serial.println(" packets/sec");
    }
    
    currentAttack = NONE;
    setLEDAttackIdle();
    
    // Disable promiscuous mode
    wifi_promiscuous_enable(0);
    WiFi.disconnect();
    WiFi.mode(WIFI_OFF);
    
    // unlock channel hopping
    channel_locked = false;
    
    Serial.println("✓ Attack stopped successfully");
  }
}

/*
 * Main attack loop - executes selected attack simulation
 * Non-blocking design with LED blinking indicator
 */
void handleAttackLoop() {
  if (currentAttack == NONE) return;
  
  unsigned long current_time = millis();
  
  // LED blink effect (300ms interval for faster indication)
  if (current_time - led_blink_time >= 300) {
    led_blink_time = current_time;
    led_blink_state = !led_blink_state;
    setLEDAttackRunning(led_blink_state);
  }
  
  // Status update every 5 seconds
  static unsigned long last_status = 0;
  if (current_time - last_status >= 5000) {
    last_status = current_time;
    unsigned long duration = (current_time - attack_start_time) / 1000;
    Serial.print("⚡ Active | Duration: ");
    Serial.print(duration);
    Serial.print("s | Packets: ");
    Serial.print(attack_packet_count);
    if (duration > 0) {
      Serial.print(" | Rate: ");
      Serial.print(attack_packet_count / duration);
      Serial.print(" pkt/s");
    }
    Serial.println();
  }
  
  // Execute attack based on type
  switch(currentAttack) {
    case DEAUTH_SIMULATION:
      handleDeauthSimulation();
      break;
      
    case BEACON_FLOOD_SIMULATION:
      handleBeaconFloodSimulation();
      break;
      
    default:
      break;
  }
}

/*
 * Deauthentication frame simulation
 * Sends deauth packets to test defense systems
 */
void handleDeauthSimulation() {
  // Complete Deauth packet structure (IEEE 802.11)
  uint8_t deauth_packet[26];
  
  // === FRAME CONTROL (2 bytes) ===
  deauth_packet[0] = 0xC0;  // Type: Management (0b11), Subtype: Deauth (0b1100)
  deauth_packet[1] = 0x00;  // Flags
  
  // === DURATION (2 bytes) ===
  deauth_packet[2] = 0x00;
  deauth_packet[3] = 0x00;
  
  // === DESTINATION MAC (6 bytes) - Broadcast ===
  deauth_packet[4] = 0xFF;
  deauth_packet[5] = 0xFF;
  deauth_packet[6] = 0xFF;
  deauth_packet[7] = 0xFF;
  deauth_packet[8] = 0xFF;
  deauth_packet[9] = 0xFF;
  
  // === SOURCE MAC (6 bytes) - Random AP MAC ===
  deauth_packet[10] = 0x00;  // First byte even
  deauth_packet[11] = random(256);
  deauth_packet[12] = random(256);
  deauth_packet[13] = random(256);
  deauth_packet[14] = random(256);
  deauth_packet[15] = random(256);
  
  // === BSSID (6 bytes) - Same as Source ===
  deauth_packet[16] = deauth_packet[10];
  deauth_packet[17] = deauth_packet[11];
  deauth_packet[18] = deauth_packet[12];
  deauth_packet[19] = deauth_packet[13];
  deauth_packet[20] = deauth_packet[14];
  deauth_packet[21] = deauth_packet[15];
  
  // === SEQUENCE NUMBER (2 bytes) ===
  static uint16_t seq_num_deauth = 0;
  deauth_packet[22] = (seq_num_deauth & 0x0F) << 4;
  deauth_packet[23] = (seq_num_deauth & 0xFF0) >> 4;
  seq_num_deauth++;
  
  // === REASON CODE (2 bytes) ===
  deauth_packet[24] = 0x07;  // Reason: Class 3 frame from non-associated STA
  deauth_packet[25] = 0x00;
  
  // Send deauth packet
  wifi_send_pkt_freedom(deauth_packet, sizeof(deauth_packet), 0);
  attack_packet_count++;
  
  // Realistic deauth timing (20-50ms between packets)
  delay(random(20, 50));
}

/*
 * Beacon flood simulation
 * Sends fake AP beacons to test detection systems
 */
void handleBeaconFloodSimulation() {
  // Complete Beacon frame structure (IEEE 802.11)
  uint8_t beacon_packet[109];
  
  // === FRAME CONTROL (2 bytes) ===
  beacon_packet[0] = 0x80;  // Type: Management (0b10), Subtype: Beacon (0b1000)
  beacon_packet[1] = 0x00;  // Flags
  
  // === DURATION (2 bytes) ===
  beacon_packet[2] = 0x00;
  beacon_packet[3] = 0x00;
  
  // === DESTINATION MAC (6 bytes) - Broadcast ===
  beacon_packet[4] = 0xFF;
  beacon_packet[5] = 0xFF;
  beacon_packet[6] = 0xFF;
  beacon_packet[7] = 0xFF;
  beacon_packet[8] = 0xFF;
  beacon_packet[9] = 0xFF;
  
  // === SOURCE MAC (6 bytes) - Random AP MAC ===
  beacon_packet[10] = 0x00;  // First byte should be even for unicast
  beacon_packet[11] = random(256);
  beacon_packet[12] = random(256);
  beacon_packet[13] = random(256);
  beacon_packet[14] = random(256);
  beacon_packet[15] = random(256);
  
  // === BSSID (6 bytes) - Same as Source ===
  beacon_packet[16] = beacon_packet[10];
  beacon_packet[17] = beacon_packet[11];
  beacon_packet[18] = beacon_packet[12];
  beacon_packet[19] = beacon_packet[13];
  beacon_packet[20] = beacon_packet[14];
  beacon_packet[21] = beacon_packet[15];
  
  // === SEQUENCE NUMBER (2 bytes) ===
  static uint16_t seq_num = 0;
  beacon_packet[22] = (seq_num & 0x0F) << 4;
  beacon_packet[23] = (seq_num & 0xFF0) >> 4;
  seq_num++;
  
  // === BEACON FRAME BODY ===
  unsigned long timestamp = micros();
  beacon_packet[24] = (timestamp >> 0) & 0xFF;
  beacon_packet[25] = (timestamp >> 8) & 0xFF;
  beacon_packet[26] = (timestamp >> 16) & 0xFF;
  beacon_packet[27] = (timestamp >> 24) & 0xFF;
  beacon_packet[28] = 0x00;
  beacon_packet[29] = 0x00;
  beacon_packet[30] = 0x00;
  beacon_packet[31] = 0x00;
  
  // Beacon Interval (2 bytes) - 100 TU (102.4ms)
  beacon_packet[32] = 0x64;  // 100 TU
  beacon_packet[33] = 0x00;
  
  // Capability Info (2 bytes) - ESS, Privacy
  beacon_packet[34] = 0x31;  // ESS + Privacy
  beacon_packet[35] = 0x04;
  
  // === SSID ELEMENT ===
  beacon_packet[36] = 0x00;
  static int ssid_counter = 0;
  char fake_ssid[32];
  sprintf(fake_ssid, "Home-WiFi-%d", ssid_counter % 100);
  int ssid_len = strlen(fake_ssid);
  beacon_packet[37] = ssid_len;
  for(int i = 0; i < ssid_len; i++) {
    beacon_packet[38 + i] = fake_ssid[i];
  }
  int offset = 38 + ssid_len;
  
  // === SUPPORTED RATES (8 bytes) ===
  beacon_packet[offset++] = 0x01;  // Tag: Supported Rates
  beacon_packet[offset++] = 0x08;  // Length
  beacon_packet[offset++] = 0x82;  // 1 Mbps (basic)
  beacon_packet[offset++] = 0x84;  // 2 Mbps (basic)
  beacon_packet[offset++] = 0x8B;  // 5.5 Mbps (basic)
  beacon_packet[offset++] = 0x96;  // 11 Mbps (basic)
  beacon_packet[offset++] = 0x24;  // 18 Mbps
  beacon_packet[offset++] = 0x30;  // 24 Mbps
  beacon_packet[offset++] = 0x48;  // 36 Mbps
  beacon_packet[offset++] = 0x6C;  // 54 Mbps
  
  // === DS PARAMETER SET (3 bytes) ===
  beacon_packet[offset++] = 0x03;  // Tag: DS Parameter
  beacon_packet[offset++] = 0x01;  // Length
  // FIX: use selected_attack_channel so DS parameter matches the actual channel in use
  beacon_packet[offset++] = (selected_attack_channel >= 1 && selected_attack_channel <= 13) ? selected_attack_channel : random(1,14);
  
  // === EXTENDED SUPPORTED RATES (optional) ===
  beacon_packet[offset++] = 0x32;  // Tag: Extended Rates
  beacon_packet[offset++] = 0x04;  // Length
  beacon_packet[offset++] = 0x0C;  // 6 Mbps
  beacon_packet[offset++] = 0x12;  // 9 Mbps
  beacon_packet[offset++] = 0x18;  // 12 Mbps
  beacon_packet[offset++] = 0x60;  // 48 Mbps
  
  // Send the complete beacon packet
  wifi_send_pkt_freedom(beacon_packet, offset, 0);
  attack_packet_count++;
  ssid_counter++;
  
  // Beacon interval (realistic timing: 100ms)
  delay(100);
}

// PASSIVE WIFI SCAN (GUI RECON)
void scanNearbyNetworks() {
  Serial.println("📡 SCANNING NEARBY WIFI NETWORKS...");
  Serial.println("SSID | RSSI | CHANNEL | ENCRYPTION");
  Serial.println("--------------------------------");

  WiFi.mode(WIFI_STA);
  WiFi.disconnect();
  delay(100);

  int n = WiFi.scanNetworks(false, true);

  if (n == 0) {
    Serial.println("❌ No networks found");
    return;
  }

  for (int i = 0; i < n; i++) {
    Serial.print(WiFi.SSID(i));
    Serial.print(" | ");
    Serial.print(WiFi.RSSI(i));
    Serial.print(" dBm | ");
    Serial.print(WiFi.channel(i));
    Serial.print(" | ");
    Serial.println(WiFi.encryptionType(i));
  }

  Serial.println("--------------------------------");
  Serial.println("Use command: SET_CHANNEL <1-13>");
}

// SERIAL COMMAND INTERFACE (GUI CONTROL)
void handleSerialCommands() {
  if (!Serial.available()) return;
  
  String command = Serial.readStringUntil('\n');
  command.trim();
  
  if (command == "") return;
  
  Serial.print("🔧 Command received: ");
  Serial.println(command);
  
  // Parse command
  if (command.startsWith("SET_MODE")) {
    if (command.indexOf("DEFENSE") > 0) {
      stopAttackMode();
      startDefenseMode();
      Serial.println("✓ MODE: DEFENSE");
    }
    else if (command.indexOf("ATTACK") > 0) {
      stopDefenseMode();
      startAttackMode();
      Serial.println("✓ MODE: ATTACK");
    }
    else {
      Serial.println("❌ Invalid mode. Use: SET_MODE DEFENSE or SET_MODE ATTACK");
    }
  }
  else if (command.startsWith("START_ATTACK")) {
    if (currentMode != ATTACK) {
      Serial.println("❌ Error: Not in ATTACK mode");
      return;
    }
    
    if (command.indexOf("DEAUTH") > 0) {
      startAttack(DEAUTH_SIMULATION);
    }
    else if (command.indexOf("BEACON") > 0) {
      startAttack(BEACON_FLOOD_SIMULATION);
    }
    else {
      Serial.println("❌ Invalid attack. Use: START_ATTACK DEAUTH or START_ATTACK BEACON");
    }
  }
  else if (command == "STOP_ATTACK") {
    stopAttack();
    Serial.println("✓ Attack stopped");
  }
  else if (command == "STATUS") {
    Serial.println("═══════════════════════════");
    Serial.println("📊 DEVICE STATUS");
    Serial.println("═══════════════════════════");
    Serial.print("Mode: ");
    Serial.println(currentMode == DEFENSE ? "DEFENSE" : "ATTACK");
    
    if (currentMode == DEFENSE) {
      Serial.print("Total Attacks Detected: ");
      Serial.println(total_attacks);
      Serial.print("Current Channel: ");
      Serial.println(channels[ch_index]);
    } else {
      Serial.print("Attack Type: ");
      if (currentAttack == NONE) Serial.println("NONE (Idle)");
      else if (currentAttack == DEAUTH_SIMULATION) Serial.println("DEAUTH");
      else if (currentAttack == BEACON_FLOOD_SIMULATION) Serial.println("BEACON");
      
      if (currentAttack != NONE) {
        Serial.print("Packets Sent: ");
        Serial.println(attack_packet_count);
      }
    }
    Serial.print("Selected attack channel: ");
    Serial.println(selected_attack_channel);
    Serial.println("═══════════════════════════");
  }
  else if (command == "SCAN") {
    scanNearbyNetworks();
  }
  else if (command.startsWith("SET_CHANNEL")) {
    int idx = command.indexOf(' ');
    if (idx > 0 && idx + 1 < command.length()) {
      int ch = command.substring(idx + 1).toInt();
      if (ch >= 1 && ch <= 13) {
        selected_attack_channel = ch;
        Serial.print("✓ Attack channel set to: ");
        Serial.println(selected_attack_channel);
      } else {
        Serial.println("❌ Invalid channel (1–13)");
      }
    } else {
      Serial.println("❌ Usage: SET_CHANNEL <1-13>");
    }
  }
  else {
    Serial.println("❌ Unknown command");
    Serial.println("Available commands:");
    Serial.println("  SET_MODE DEFENSE");
    Serial.println("  SET_MODE ATTACK");
    Serial.println("  START_ATTACK DEAUTH");
    Serial.println("  START_ATTACK BEACON");
    Serial.println("  STOP_ATTACK");
    Serial.println("  STATUS");
    Serial.println("  SCAN");
    Serial.println("  SET_CHANNEL <1-13>");
  }
}

// SETUP
void setup() {
  Serial.begin(SERIAL_BAUD);
  delay(100);
  
  Serial.println();
  Serial.println("╔════════════════════════════════════╗");
  Serial.println("║      🛡️  NetSentinel v2.1 🛡️       ║");
  Serial.println("║  WiFi Security Guardian Platform   ║");
  Serial.println("╚════════════════════════════════════╝");
  Serial.println();
  
  // Initialize hardware
  pixels.begin();
  pixels.show();
  pinMode(BUZZER_PIN, OUTPUT);
  
  Serial.println("✓ Hardware initialized");
  Serial.print("  LED: GPIO");
  Serial.println(LED_PIN);
  Serial.print("  Buzzer: GPIO");
  Serial.println(BUZZER_PIN);
  Serial.println();
  
  // Start in DEFENSE mode
  startDefenseMode();
  
  Serial.println();
  Serial.println("═══════════════════════════════════");
  Serial.println("GUI CONTROL INTERFACE");
  Serial.println("═══════════════════════════════════");
  Serial.println("Send commands via Serial:");
  Serial.println("  SET_MODE [DEFENSE|ATTACK]");
  Serial.println("  START_ATTACK [DEAUTH|BEACON]");
  Serial.println("  STOP_ATTACK");
  Serial.println("  STATUS");
  Serial.println("  SCAN");
  Serial.println("  SET_CHANNEL <1-13>");
  Serial.println("═══════════════════════════════════");
  Serial.println();
}

// MAIN LOOP
void loop() {
  // Process GUI commands
  handleSerialCommands();
  
  // Execute mode-specific logic
  if (currentMode == DEFENSE) {
    handleDefenseLoop();
  } else if (currentMode == ATTACK) {
    handleAttackLoop();
  }
}
