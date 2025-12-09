import sqlite3
import http.server
import socketserver
import json
import os
import datetime

PORT = 5003
DB_FILE = "iser_history.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    
    # --- TABLE 1: SYSTEM GLOBAL ---
    c.execute('''CREATE TABLE IF NOT EXISTS logs_system (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp DATETIME,
        global_status TEXT
    )''')
    
    # --- TABLE 2: CHAMBER 1 (ACID DIGESTER) ---
    c.execute('''CREATE TABLE IF NOT EXISTS logs_c1 (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp DATETIME,
        temperature REAL,
        pressure REAL,
        ph_level REAL,
        FOREIGN KEY(timestamp) REFERENCES logs_system(timestamp)
    )''')
    
    # --- TABLE 3: CHAMBER 2 (ELECTROLYSIS) ---
    c.execute('''CREATE TABLE IF NOT EXISTS logs_c2 (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp DATETIME,
        voltage REAL,
        current REAL,
        ph_level REAL,
        temperature REAL
    )''')
    
    # --- TABLE 4: CHAMBER 3 (PLASMA) ---
    c.execute('''CREATE TABLE IF NOT EXISTS logs_c3 (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp DATETIME,
        input_power REAL,
        voltage REAL,
        current REAL,
        pressure REAL,
        vacuum_level REAL,
        gas_flow REAL,
        ion_energy REAL
    )''')
    
    # --- TABLE 5: CHAMBER 4 (CRYO) ---
    c.execute('''CREATE TABLE IF NOT EXISTS logs_c4 (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp DATETIME,
        temperature REAL,
        recovery_rate REAL,
        pump_load REAL,
        pressure REAL,
        coolant_flow REAL,
        purity REAL
    )''')

    conn.commit()
    conn.close()
    print(f"Database initialized: {DB_FILE} with Structured Tables (5)")

class DatabaseHandler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path == '/api/log_data':
            try:
                length = int(self.headers['Content-Length'])
                data = json.loads(self.rfile.read(length).decode('utf-8'))
                
                conn = sqlite3.connect(DB_FILE)
                c = conn.cursor()
                
                timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                # Transaction: Insert into all tables
                try:
                    # System
                    c.execute("INSERT INTO logs_system (timestamp, global_status) VALUES (?, ?)", 
                             (timestamp, data.get('global_status', 'UNKNOWN')))
                    
                    # C1
                    c.execute("INSERT INTO logs_c1 (timestamp, temperature, pressure, ph_level) VALUES (?, ?, ?, ?)",
                             (timestamp, data.get('c1_temp', 0), data.get('c1_press', 0), data.get('c1_ph', 0)))
                    
                    # C2
                    c.execute("INSERT INTO logs_c2 (timestamp, voltage, current, ph_level, temperature) VALUES (?, ?, ?, ?, ?)",
                             (timestamp, data.get('c2_volt', 0), data.get('c2_current', 0), data.get('c2_ph', 0), data.get('c2_temp', 0)))
                             
                    # C3
                    c.execute('''INSERT INTO logs_c3 (timestamp, input_power, voltage, current, pressure, vacuum_level, gas_flow, ion_energy) 
                                 VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                             (timestamp, data.get('c3_input_power', 0), data.get('c3_voltage', 0), data.get('c3_current', 0),
                              data.get('c3_pressure', 0), data.get('c3_vacuum', 0), data.get('c3_flow', 0), data.get('c3_ion_energy', 0)))
                              
                    # C4
                    c.execute('''INSERT INTO logs_c4 (timestamp, temperature, recovery_rate, pump_load, pressure, coolant_flow, purity) 
                                 VALUES (?, ?, ?, ?, ?, ?, ?)''',
                             (timestamp, data.get('c4_temp', 0), data.get('c4_recovery', 0), data.get('c4_pump_load', 0),
                              data.get('c4_pressure', 0), data.get('c4_flow', 0), data.get('c4_purity', 0)))
                    
                    conn.commit()
                    self.send_response(200)
                    self.wfile.write(b"OK")
                    
                except sqlite3.Error as e:
                    conn.rollback()
                    print(f"SQL Error: {e}")
                    self.send_response(500)
                
                conn.close()
                self.end_headers()
                
            except Exception as e:
                print(f"Server Error: {e}")
                self.send_response(500)
                self.end_headers()
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        return # Squelch logs

class ReusableTCPServer(socketserver.TCPServer):
    allow_reuse_address = True

def run_server():
    init_db()
    print(f"Structured SQL Database Service running on port {PORT}...")
    with ReusableTCPServer(("", PORT), DatabaseHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass

if __name__ == "__main__":
    run_server()
