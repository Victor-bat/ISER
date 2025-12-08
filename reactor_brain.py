import time
import random
from PyQt6.QtCore import QThread, pyqtSignal

class ReactorBrain(QThread):
    update_signal = pyqtSignal(dict)
    def __init__(self):
        super().__init__()
        self.running = False
        self.paused = False
        self.step = 0
        self.state = {
            "c1_temp": 25.0, "c1_press": 1.0, "c1_ph": 7.0, "c1_progress": 0,
            "c2_volt": 0.0, "c2_h2_flow": 0.0, "c2_current": 0.0, "c2_progress": 0,
            "c2_temp": 25.0, "c2_press": 1.0, "c2_ph": 7.0,
            "c3_input_power": 0.0, "c3_voltage": 0.0, "c3_current": 0.0,
            "c3_pressure": 0.0, "c3_vacuum": 0.0, "c3_flow": 0.0, "c3_ion_energy": 0.0,
            "c3_progress": 0,
            "c4_temp": 20.0, "c4_recovery": 0.0, "c4_pump_load": 0.0, "c4_progress": 0,
            "global_status": "IDLE"
        }
    def run(self):
        while True:
            if self.running and not self.paused:
                self.step += 1
                if self.step < 100:
                    self.state["global_status"] = "DIGESTING ASH"
                    self.state["c1_temp"] += random.uniform(0.5, 1.0) if self.state["c1_temp"] < 80 else random.uniform(-0.5, 0.5)
                    self.state["c1_ph"] = max(1.5, self.state["c1_ph"] - 0.05)
                    self.state["c1_press"] = 1.0 + (self.state["c1_temp"]/200) + random.uniform(-0.01, 0.01)
                    self.state["c1_progress"] = min(100, self.step)
                if self.step > 50 and self.step < 150:
                    self.state["c2_volt"] = 2.4 + random.uniform(-0.05, 0.05)
                    self.state["c2_current"] = 120.0 + random.uniform(-2, 2)
                    self.state["c2_h2_flow"] += 0.5 if self.state["c2_h2_flow"] < 50 else random.uniform(-0.1, 0.1)
                    
                    # New C2 Simulation Logic
                    self.state["c2_temp"] += random.uniform(0.2, 0.5) if self.state["c2_temp"] < 60 else random.uniform(-0.2, 0.2)
                    self.state["c2_ph"] = max(1.0, self.state["c2_ph"] - 0.03) # Becomes more acidic
                    self.state["c2_press"] = 1.0 + (self.state["c2_h2_flow"]/100) + random.uniform(-0.01, 0.01)
                    
                    self.state["c2_progress"] = min(100, self.step - 50)
                if self.step > 120:
                    self.state["global_status"] = "SYNTHESIZING SILICON"
                    
                    # Chamber 3 Simulation Logic
                    target_power = 1500
                    self.state["c3_input_power"] = target_power + random.uniform(-50, 50)
                    self.state["c3_voltage"] = 220 + random.uniform(-5, 5)
                    self.state["c3_current"] = (self.state["c3_input_power"] / self.state["c3_voltage"]) + random.uniform(-0.1, 0.1)
                    self.state["c3_flow"] = 45.0 + random.uniform(-2, 2)
                    self.state["c3_pressure"] = 0.5 + (self.state["c3_flow"] / 100) + random.uniform(-0.05, 0.05)
                    self.state["c3_vacuum"] = 10e-3 + random.uniform(-1e-4, 1e-4) # High vacuum
                    self.state["c3_ion_energy"] = 50.0 + random.uniform(-5, 5)
                    
                    self.state["c3_progress"] = min(100, self.step - 120)
                self.state["c4_temp"] = -10.0 + random.uniform(-0.2, 0.2)
                self.state["c4_recovery"] = 95.0 + random.uniform(-0.5, 0.5) if self.step > 150 else 0
                self.state["c4_pump_load"] = 65.0 + random.uniform(-1, 1)
            time.sleep(0.1)
            self.update_signal.emit(self.state)
    def set_mode(self, mode):
        if mode == "START":
            self.running = True
            self.paused = False
            self.brain_active_msg = "PROCESS STARTED"
        elif mode == "PAUSE":
            self.paused = True
        elif mode == "STOP":
            self.running = False
            self.paused = False
            self.step = 0
            self.reset_state()
            
    def reset_state(self):
        self.state = {k: 0 if "progress" in k else 0.0 for k in self.state}
        self.state["c1_ph"] = 7.0; self.state["c1_temp"] = 25.0; self.state["c4_temp"] = 20.0
        self.state["c2_ph"] = 7.0; self.state["c2_temp"] = 25.0;
        self.state["c1_press"] = 1.0; self.state["c2_press"] = 1.0;
        self.state["global_status"] = "IDLE"
        self.update_signal.emit(self.state)
