from chamber_view import ChamberView
from theme import THEME

import json
import urllib.request
import statistics
from PyQt6.QtWidgets import QPushButton, QMessageBox, QLabel, QTableWidget, QTableWidgetItem, QHeaderView
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor

class Chamber2(ChamberView):
    def __init__(self, next_callback=None, input_callback=None):
        super().__init__(
            "Chamber 2: Electrolysis Unit",
            [
                {"label": "Voltage", "unit": "V", "key": "c2_volt"},
                {"label": "Current", "unit": "A", "key": "c2_current"},
                {"label": "pH of Electrolyte", "unit": "pH", "key": "c2_ph"},
                {"label": "Temperature", "unit": "°C", "key": "c2_temp"}
            ],
            [
                {"title": "Voltage", "color": THEME['accent']},
                {"title": "Current", "color": "#2979FF"},
                {"title": "pH Level", "color": THEME['warning']},
                {"title": "Temperature", "color": THEME['danger']}
            ],
            next_callback=next_callback,
            next_label="Plasma Reactor",
            input_callback=input_callback
        )
        
        # Simulation Logic
        self.sim_timer = QTimer()
        self.sim_timer.timeout.connect(self.run_sim_step)
        self.sim_data = []
        self.sim_index = 0
        
        # Add UI Controls
        self.add_sim_controls()

    def add_sim_controls(self):
        table_layout = self.layout().itemAt(1).layout().itemAt(0).widget().layout()
        
        # 1. Optimal Data Table (Insert at Top)
        lbl_opt = QLabel("OPTIMAL TARGETS (AI MODEL)")
        lbl_opt.setStyleSheet(f"color: {THEME['text_dim']}; font-weight: bold; font-size: 11px; margin-bottom: 5px;")
        table_layout.insertWidget(0, lbl_opt)
        
        self.opt_table = QTableWidget()
        self.opt_table.setRowCount(4)
        self.opt_table.setColumnCount(2)
        self.opt_table.setHorizontalHeaderLabels(["PARAM", "TARGET"])
        self.opt_table.verticalHeader().setVisible(False)
        self.opt_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.opt_table.setStyleSheet(f"background-color: {THEME['bg_nav']}; border: none;")
        table_layout.insertWidget(1, self.opt_table)
        
        # Spacer
        lbl_spacer = QLabel("")
        lbl_spacer.setFixedHeight(20)
        table_layout.insertWidget(2, lbl_spacer)
        
        # 2. Anomaly Alert Box
        self.lbl_alert = QLabel("SYSTEM NORMAL")
        self.lbl_alert.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_alert.setStyleSheet(f"background-color: {THEME['success']}; color: white; padding: 15px; font-size: 16px; font-weight: 900; border-radius: 6px; margin-top: 15px;")
        table_layout.addWidget(self.lbl_alert)

    def fetch_ai_params(self):
        try:
            url = "http://localhost:5000/api/optimize_c2"
            with urllib.request.urlopen(url, timeout=2) as response:
                if response.status == 200:
                    data = json.loads(response.read().decode())
                    if self.input_callback:
                        self.table.cellWidget(0, 3).setValue(data.get("c2_volt", 0))
                        self.table.cellWidget(1, 3).setValue(data.get("c2_current", 0))
                        self.table.cellWidget(2, 3).setValue(data.get("c2_ph", 0))
                        self.table.cellWidget(3, 3).setValue(data.get("c2_temp", 0))
                        # Silent success
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def stop_simulation(self):
        if self.sim_timer.isActive():
            self.sim_timer.stop()
        self.lbl_alert.setText("SIMULATION STOPPED")
        self.lbl_alert.setStyleSheet(f"background-color: {THEME['warning']}; color: black; padding: 15px; font-size: 16px; font-weight: 900; border-radius: 6px;")

    def start_simulation(self):
        if self.sim_timer.isActive(): return
        
        if not self.sim_data:
            try:
                url = "http://localhost:5000/api/get_c2_simulation"
                with urllib.request.urlopen(url, timeout=2) as response:
                    if response.status == 200:
                        self.sim_data = json.loads(response.read().decode())
                        if not self.sim_data: return
                        
                        clean_data = [d for d in self.sim_data if d['anomaly_level'] == "NONE"]
                        if clean_data:
                            self.set_opt_row(0, "Volt", f"{statistics.mean([d['c2_volt'] for d in clean_data]):.2f} V")
                            self.set_opt_row(1, "Curr", f"{statistics.mean([d['c2_current'] for d in clean_data]):.2f} A")
                            self.set_opt_row(2, "pH", f"{statistics.mean([d['c2_ph'] for d in clean_data]):.2f}")
                            self.set_opt_row(3, "Temp", f"{statistics.mean([d['c2_temp'] for d in clean_data]):.2f} °C")
                        self.sim_index = 0
            except Exception as e:
                QMessageBox.critical(self, "Sim Error", str(e))
                return
        
        self.sim_timer.start(250)
        self.lbl_alert.setText("SIMULATION RUNNING...")
        self.lbl_alert.setStyleSheet(f"background-color: {THEME['info']}; color: white; padding: 15px; font-size: 16px; font-weight: 900; border-radius: 6px;")

    def set_opt_row(self, row, param, val):
        self.opt_table.setItem(row, 0, QTableWidgetItem(param))
        self.opt_table.setItem(row, 1, QTableWidgetItem(val))

    def run_sim_step(self):
        if self.sim_index >= len(self.sim_data):
            self.sim_index = 0
            
        step_data = self.sim_data[self.sim_index]
        if self.input_callback:
            self.table.cellWidget(0, 3).setValue(step_data['c2_volt'])
            self.table.cellWidget(1, 3).setValue(step_data['c2_current'])
            self.table.cellWidget(2, 3).setValue(step_data['c2_ph'])
            self.table.cellWidget(3, 3).setValue(step_data['c2_temp'])

        level = step_data.get('anomaly_level', 'NONE')
        if level == "LOW":
            self.lbl_alert.setText("⚠️ SLIGHT ANOMALY")
            self.lbl_alert.setStyleSheet("background-color: #FFD600; color: black; padding: 15px; font-size: 16px; font-weight: 900; border-radius: 6px;")
        elif level == "HIGH":
            self.lbl_alert.setText("🚨 CRITICAL FAILURE")
            self.lbl_alert.setStyleSheet("background-color: #D50000; color: white; padding: 15px; font-size: 16px; font-weight: 900; border-radius: 6px;")
        else:
            self.lbl_alert.setText("SYSTEM NORMAL")
            self.lbl_alert.setStyleSheet(f"background-color: {THEME['success']}; color: white; padding: 15px; font-size: 16px; font-weight: 900; border-radius: 6px;")
            
        self.sim_index += 1
