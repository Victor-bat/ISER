from chamber_view import ChamberView
from theme import THEME

import json
import urllib.request
import statistics
from PyQt6.QtWidgets import QPushButton, QMessageBox, QLabel, QTableWidget, QTableWidgetItem, QHeaderView
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor

class Chamber3(ChamberView):
    def __init__(self, next_callback=None, input_callback=None):
        super().__init__(
            "Chamber 3: PECVD Reactor",
            [
                {"label": "Input Power", "unit": "W", "key": "c3_input_power"},
                {"label": "Operating Voltage", "unit": "V", "key": "c3_voltage"},
                {"label": "Operating Current", "unit": "A", "key": "c3_current"}, 
                {"label": "Pressure", "unit": "Torr", "key": "c3_pressure"},
                {"label": "Vacuum Level", "unit": "Torr", "key": "c3_vacuum"},
                {"label": "Gas Flow Rate", "unit": "sccm", "key": "c3_flow"},
                {"label": "Ion Energy", "unit": "eV", "key": "c3_ion_energy"}
            ],
            [
                {"title": "Input Power (W)", "color": THEME['accent']},
                {"title": "Operating Voltage (V)", "color": THEME['warning']},
                {"title": "Operating Current (A)", "color": THEME['info']},
                {"title": "Pressure (Torr)", "color": THEME['danger']},
                {"title": "Vacuum Level (Torr)", "color": "#AB47BC"},
                {"title": "Gas Flow Rate (sccm)", "color": THEME['success']},
                {"title": "Ion Energy (eV)", "color": "#FF7043"}
            ],
            next_callback=next_callback,
            next_label="Cryo Recovery",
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
        lbl_opt = QLabel("OPTIMAL TARGETS (MODEL C)")
        lbl_opt.setStyleSheet(f"color: {THEME['text_dim']}; font-weight: bold; font-size: 11px; margin-bottom: 5px;")
        table_layout.insertWidget(0, lbl_opt)
        
        self.opt_table = QTableWidget()
        self.opt_table.setRowCount(7)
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
            # Model C is on Port 5001
            url = "http://localhost:5001/api/optimize_c3"
            with urllib.request.urlopen(url, timeout=2) as response:
                if response.status == 200:
                    data = json.loads(response.read().decode())
                    if self.input_callback:
                        self.set_val(0, data, "c3_input_power")
                        self.set_val(1, data, "c3_voltage")
                        self.set_val(2, data, "c3_current")
                        self.set_val(3, data, "c3_pressure")
                        self.set_val(4, data, "c3_vacuum")
                        self.set_val(5, data, "c3_flow")
                        self.set_val(6, data, "c3_ion_energy")
                        # Silent success
        except Exception as e:
            QMessageBox.critical(self, "Model C Error", str(e))

    def set_val(self, row, data, key):
        self.table.cellWidget(row, 3).setValue(data.get(key, 0))

    def stop_simulation(self):
        if self.sim_timer.isActive():
            self.sim_timer.stop()
        self.lbl_alert.setText("SIMULATION STOPPED")
        self.lbl_alert.setStyleSheet(f"background-color: {THEME['warning']}; color: black; padding: 15px; font-size: 16px; font-weight: 900; border-radius: 6px;")

    def start_simulation(self):
        if self.sim_timer.isActive(): return
        
        if not self.sim_data:
            try:
                url = "http://localhost:5001/api/get_c3_simulation"
                with urllib.request.urlopen(url, timeout=2) as response:
                    if response.status == 200:
                        self.sim_data = json.loads(response.read().decode())
                        if not self.sim_data: return
                        
                        clean_data = [d for d in self.sim_data if d['anomaly_level'] == "NONE"]
                        if clean_data:
                            self.set_opt_row(0, "Power", f"{statistics.mean([d['c3_input_power'] for d in clean_data]):.0f} W")
                            self.set_opt_row(1, "Volt", f"{statistics.mean([d['c3_voltage'] for d in clean_data]):.1f} V")
                            self.set_opt_row(2, "Curr", f"{statistics.mean([d['c3_current'] for d in clean_data]):.2f} A")
                            self.set_opt_row(3, "Press", f"{statistics.mean([d['c3_pressure'] for d in clean_data]):.2f}")
                            self.set_opt_row(4, "Vac", "High")
                            self.set_opt_row(5, "Flow", f"{statistics.mean([d['c3_flow'] for d in clean_data]):.1f}")
                            self.set_opt_row(6, "Ion", f"{statistics.mean([d['c3_ion_energy'] for d in clean_data]):.1f} eV")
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
            self.set_val(0, step_data, "c3_input_power")
            self.set_val(1, step_data, "c3_voltage")
            self.set_val(2, step_data, "c3_current")
            self.set_val(3, step_data, "c3_pressure")
            self.set_val(4, step_data, "c3_vacuum")
            self.set_val(5, step_data, "c3_flow")
            self.set_val(6, step_data, "c3_ion_energy")

        level = step_data.get('anomaly_level', 'NONE')
        if level == "LOW":
            self.lbl_alert.setText("⚠️ PLASMA INSTABILITY")
            self.lbl_alert.setStyleSheet("background-color: #FFD600; color: black; padding: 15px; font-size: 16px; font-weight: 900; border-radius: 6px;")
        elif level == "HIGH":
            self.lbl_alert.setText("🚨 ARC DISCHARGE DETECTED")
            self.lbl_alert.setStyleSheet("background-color: #D50000; color: white; padding: 15px; font-size: 16px; font-weight: 900; border-radius: 6px;")
        else:
            self.lbl_alert.setText("PLASMA STABLE")
            self.lbl_alert.setStyleSheet(f"background-color: {THEME['success']}; color: white; padding: 15px; font-size: 16px; font-weight: 900; border-radius: 6px;")
            
        self.sim_index += 1
