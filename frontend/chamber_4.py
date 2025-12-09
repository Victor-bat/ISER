from chamber_view import ChamberView
from theme import THEME

import json
import urllib.request
import statistics
from PyQt6.QtWidgets import QPushButton, QMessageBox, QLabel, QTableWidget, QTableWidgetItem, QHeaderView
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor

class Chamber4(ChamberView):
    def __init__(self, next_callback=None, input_callback=None):
        super().__init__(
            "Chamber 4: Cryogenic Condenser",
            [
                {"label": "Coolant Temp", "unit": "°C", "key": "c4_temp"},
                {"label": "Recovery Rate", "unit": "%", "key": "c4_recovery"},
                {"label": "Pump Load", "unit": "%", "key": "c4_pump_load"}, 
                {"label": "Vacuum Pressure", "unit": "Torr", "key": "c4_pressure"},
                {"label": "Coolant Flow", "unit": "L/min", "key": "c4_flow"},
                {"label": "Product Purity", "unit": "%", "key": "c4_purity"}
            ],
            [
                {"title": "Coolant Temp (°C)", "color": THEME['info']},
                {"title": "Recovery Rate (%)", "color": THEME['success']},
                {"title": "Pump Load (%)", "color": THEME['warning']},
                {"title": "Vacuum Pressure (Torr)", "color": "#AB47BC"},
                {"title": "Coolant Flow (L/min)", "color": "#29B6F6"},
                {"title": "Product Purity (%)", "color": "#66BB6A"}
            ],
            next_callback=next_callback,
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
        self.opt_table.setRowCount(6)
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
            url = "http://localhost:5000/api/optimize_c4"
            with urllib.request.urlopen(url, timeout=2) as response:
                if response.status == 200:
                    data = json.loads(response.read().decode())
                    if self.input_callback:
                        self.table.cellWidget(0, 3).setValue(data.get("c4_temp", 0))
                        self.table.cellWidget(1, 3).setValue(data.get("c4_recovery", 0))
                        self.table.cellWidget(2, 3).setValue(data.get("c4_pump_load", 0))
                        self.table.cellWidget(3, 3).setValue(data.get("c4_pressure", 0))
                        self.table.cellWidget(4, 3).setValue(data.get("c4_flow", 0))
                        self.table.cellWidget(5, 3).setValue(data.get("c4_purity", 0))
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
                url = "http://localhost:5000/api/get_c4_simulation"
                with urllib.request.urlopen(url, timeout=2) as response:
                    if response.status == 200:
                        self.sim_data = json.loads(response.read().decode())
                        if not self.sim_data: return
                        
                        clean_data = [d for d in self.sim_data if d['anomaly_level'] == "NONE"]
                        if clean_data:
                            self.set_opt_row(0, "Temp", f"{statistics.mean([d['c4_temp'] for d in clean_data]):.2f} C")
                            self.set_opt_row(1, "Recov", f"{statistics.mean([d['c4_recovery'] for d in clean_data]):.2f} %")
                            self.set_opt_row(2, "Load", f"{statistics.mean([d['c4_pump_load'] for d in clean_data]):.2f} %")
                            self.set_opt_row(3, "Press", "Vac")
                            self.set_opt_row(4, "Flow", f"{statistics.mean([d['c4_flow'] for d in clean_data]):.2f} L")
                            self.set_opt_row(5, "Purity", f"{statistics.mean([d['c4_purity'] for d in clean_data]):.4f} %")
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
            self.table.cellWidget(0, 3).setValue(step_data['c4_temp'])
            self.table.cellWidget(1, 3).setValue(step_data['c4_recovery'])
            self.table.cellWidget(2, 3).setValue(step_data['c4_pump_load'])
            self.table.cellWidget(3, 3).setValue(step_data['c4_pressure'])
            self.table.cellWidget(4, 3).setValue(step_data['c4_flow'])
            self.table.cellWidget(5, 3).setValue(step_data['c4_purity'])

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
