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
            "c4_temp": 20.0, "c4_recovery": 0.0, "c4_pump_load": 0.0, 
            "c4_pressure": 760.0, "c4_flow": 0.0, "c4_purity": 0.0,
            "c4_progress": 0,
            "global_status": "IDLE"
        }
    def run(self):
        while True:
            if self.running and not self.paused:
                self.step += 1
                # In MANUAL MODE, we just emit the current state. 
                # The state is updated directly by the user via the UI.
                if self.state["global_status"] == "IDLE":
                     self.state["global_status"] = "OPERATIONAL"
                
                # We can add tiny jitter to make it look alive if needed, 
                # but for now we strictly respect user input.
                
            time.sleep(0.1)
            self.update_signal.emit(self.state)

    def update_value(self, key, value):
        if key in self.state:
            self.state[key] = float(value)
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
