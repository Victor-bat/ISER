import http.server
import socketserver
import json
import random
import time

PORT = 5000

class ModelAHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/api/optimize_c1':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            # Model A Logic: Generate "Optimal" parameters for Digester
            # Logic: Higher temp needs slightly lower pH for efficiency etc.
            temp = random.uniform(65.0, 75.0)
            pressure = 1.0 + (temp / 100.0) + random.uniform(-0.05, 0.05)
            ph = max(1.0, 7.0 - (temp / 20.0)) # Acidic digest
            
            response_data = {
                "c1_temp": round(temp, 2),
                "c1_press": round(pressure, 2),
                "c1_ph": round(ph, 2),
                "model_status": "OPTIMAL",
                "timestamp": time.time()
            }
            
            self.wfile.write(json.dumps(response_data).encode('utf-8'))
        elif self.path == '/api/get_c1_simulation':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            # Generate ML Simulation Dataset (Time-series)
            dataset = []
            optimal_temp = 72.5
            optimal_ph = 3.5
            optimal_press = 1.35
            
            for i in range(60):
                # Base noise
                temp = optimal_temp + random.uniform(-0.5, 0.5)
                ph = optimal_ph + random.uniform(-0.1, 0.1)
                press = optimal_press + random.uniform(-0.02, 0.02)
                anomaly = "NONE"
                
                # Introduce SLIGHT Anomaly (Yellow) at step 20-30
                if 20 <= i < 30:
                    temp += random.uniform(2.0, 4.0) # Drift up
                    anomaly = "LOW"
                    
                # Introduce HIGH Anomaly (Red) at step 45-50
                elif 45 <= i < 50:
                    ph -= random.uniform(1.5, 2.0) # Dangerous acid drop
                    press += 0.5 # Pressure spike
                    anomaly = "HIGH"
                
                dataset.append({
                    "step": i,
                    "c1_temp": round(temp, 2),
                    "c1_ph": round(ph, 2),
                    "c1_press": round(press, 2),
                    "anomaly_level": anomaly
                })
                
            self.wfile.write(json.dumps(dataset).encode('utf-8'))
            
        elif self.path == '/api/optimize_c2':
            # Chamber 2: Electrolysis Optimization
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            volt = random.uniform(2.2, 2.4)
            current = 100.0 + (volt * 10) + random.uniform(-2, 2)
            
            response_data = {
                "c2_volt": round(volt, 2),
                "c2_current": round(current, 2),
                "c2_ph": round(random.uniform(6.8, 7.2), 2),
                "c2_temp": round(random.uniform(40.0, 50.0), 2),
                "model_status": "OPTIMAL"
            }
            self.wfile.write(json.dumps(response_data).encode('utf-8'))

        elif self.path == '/api/get_c2_simulation':
            # Chamber 2 Simulation
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            dataset = []
            opt_volt = 2.3
            opt_curr = 125.0
            
            for i in range(60):
                volt = opt_volt + random.uniform(-0.05, 0.05)
                curr = opt_curr + random.uniform(-1, 1)
                ph = 7.0 + random.uniform(-0.1, 0.1)
                temp = 45.0 + random.uniform(-0.5, 0.5)
                anomaly = "NONE"
                
                # SLIGHT: Voltage Drift
                if 15 <= i < 25:
                    volt -= 0.2
                    anomaly = "LOW"
                
                # HIGH: Short Circuit (Low Volt, High Current)
                elif 40 <= i < 45:
                    volt = 0.5
                    curr = 200.0
                    temp += 10.0
                    anomaly = "HIGH"
                
                dataset.append({
                    "step": i, "c2_volt": round(volt,2), "c2_current": round(curr,2),
                    "c2_ph": round(ph,2), "c2_temp": round(temp,2),
                    "anomaly_level": anomaly
                })
            self.wfile.write(json.dumps(dataset).encode('utf-8'))

        elif self.path == '/api/optimize_c4':
            # Chamber 4: Cryo Optimization
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            response_data = {
                "c4_temp": round(random.uniform(-196.0, -195.0), 2),
                "c4_recovery": round(random.uniform(98.0, 99.9), 2),
                "c4_pump_load": round(random.uniform(40.0, 60.0), 2),
                "c4_pressure": 0.0, # Vacuum
                "c4_flow": round(random.uniform(10.0, 15.0), 2),
                "c4_purity": round(random.uniform(99.95, 99.99), 4),
                "model_status": "OPTIMAL"
            }
            self.wfile.write(json.dumps(response_data).encode('utf-8'))

        elif self.path == '/api/get_c4_simulation':
            # Chamber 4 Simulation
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            dataset = []
            
            for i in range(60):
                temp = -196.0 + random.uniform(0, 1)
                purity = 99.99
                load = 50.0 + random.uniform(-2, 2)
                press = 1e-6
                flow = 12.0 + random.uniform(-0.2, 0.2)
                recovery = 99.0 + random.uniform(-0.1, 0.1)
                anomaly = "NONE"
                
                # SLIGHT: Purity Drop
                if 20 <= i < 30:
                    purity = 95.0
                    anomaly = "LOW"
                    
                # HIGH: Cooling Failure
                elif 45 <= i < 50:
                    temp = -50.0 # Rapid warming
                    press = 100.0 # Loss of vacuum
                    load = 99.0 # Pumps maxed
                    anomaly = "HIGH"
                    
                dataset.append({
                    "step": i,
                    "c4_temp": round(temp, 2), "c4_purity": round(purity, 3),
                    "c4_pump_load": round(load, 2), "c4_pressure": press,
                    "c4_flow": round(flow, 2), "c4_recovery": round(recovery, 2),
                    "anomaly_level": anomaly
                })
            self.wfile.write(json.dumps(dataset).encode('utf-8'))

    def log_message(self, format, *args):
        # Silence default logging to keep console clean
        return

class ReusableTCPServer(socketserver.TCPServer):
    allow_reuse_address = True

def run_server():
    print(f"Model A Backend Server running on port {PORT}...")
    # print("API Endpoint ready: http://localhost:5000/api/optimize_c1") # Optional log
    
    with ReusableTCPServer(("", PORT), ModelAHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nStopping Model A Server...")
            httpd.server_close()

if __name__ == "__main__":
    run_server()
