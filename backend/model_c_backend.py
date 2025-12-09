import http.server
import socketserver
import json
import random
import time

PORT = 5001

class ModelCHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/api/optimize_c3':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            # Model C: Advanced Plasma Physics Model
            power = random.uniform(1450.0, 1550.0)
            voltage = random.uniform(215.0, 225.0)
            current = power / voltage
            
            response_data = {
                "c3_input_power": round(power, 2),
                "c3_voltage": round(voltage, 2),
                "c3_current": round(current, 2),
                "c3_pressure": round(random.uniform(0.8, 1.2), 2),
                "c3_vacuum": 0.005,
                "c3_flow": round(random.uniform(48.0, 52.0), 1),
                "c3_ion_energy": round(random.uniform(45.0, 55.0), 2),
                "model_status": "OPTIMAL_PLASMA_STABILITY",
                "model_version": "Model C (v3.4)"
            }
            
            self.wfile.write(json.dumps(response_data).encode('utf-8'))

        elif self.path == '/api/get_c3_simulation':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            dataset = []
            
            # Base Optimal Parameters
            opt_power = 1500.0
            opt_volt = 220.0
            opt_flow = 50.0
            
            for i in range(60):
                # Physics Simulation
                power = opt_power + random.uniform(-10, 10)
                volt = opt_volt + random.uniform(-2, 2)
                flow = opt_flow + random.uniform(-1, 1)
                
                # Derived physics
                current = (power / volt) + random.uniform(-0.1, 0.1)
                pressure = 1.0 + (flow / 200) + random.uniform(-0.05, 0.05)
                vacuum = 0.005 + random.uniform(-0.001, 0.001)
                ion_energy = 50.0 + (power / 1000) + random.uniform(-2, 2)
                
                anomaly = "NONE"
                
                # SLIGHT ANOMALY: Plasma Instability (Step 20-30)
                if 20 <= i < 30:
                    volt += random.uniform(10, 15) # Voltage flicker
                    ion_energy -= 5
                    anomaly = "LOW"
                    
                # HIGH ANOMALY: Arc Discharge (Step 45-50)
                elif 45 <= i < 50:
                    volt = 50.0 # Voltage collapse
                    current = 50.0 # Current spike (Arc)
                    power = volt * current
                    pressure += 0.5
                    anomaly = "HIGH"
                
                dataset.append({
                    "step": i,
                    "c3_input_power": round(power, 2),
                    "c3_voltage": round(volt, 2),
                    "c3_current": round(current, 2),
                    "c3_pressure": round(pressure, 2),
                    "c3_vacuum": round(vacuum, 4),
                    "c3_flow": round(flow, 1),
                    "c3_ion_energy": round(ion_energy, 2),
                    "anomaly_level": anomaly
                })
                
            self.wfile.write(json.dumps(dataset).encode('utf-8'))
            
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'404 Not Found')

    def log_message(self, format, *args):
        return

class ReusableTCPServer(socketserver.TCPServer):
    allow_reuse_address = True

def run_server():
    print(f"Model C Backend (Plasma Physics) running on port {PORT}...")
    with ReusableTCPServer(("", PORT), ModelCHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass

if __name__ == "__main__":
    run_server()
