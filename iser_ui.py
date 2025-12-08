import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QPushButton, QFrame, QMessageBox)
from PyQt6.QtCore import Qt

# Import modular components
from theme import THEME, STYLES
from reactor_brain import ReactorBrain
from reactor_3d import Reactor3D
from chamber_view import ChamberView

# 3D Window Wrapper
class Reactor3DWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("3D Digital Twin - ISER")
        self.resize(1000, 800)
        self.setStyleSheet(STYLES)
        self.viewer = Reactor3D()
        self.setCentralWidget(self.viewer)

# Main Dashboard / Launcher
class ISERApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ISER Reactor Commander")
        self.resize(400, 500)
        self.setStyleSheet(STYLES)
        
        # Central Widget
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        title = QLabel("ISER\nMONITOR")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(f"font-size: 32px; font-weight: bold; color: {THEME['accent']}; margin-bottom: 20px;")
        layout.addWidget(title)
        
        # Window References
        self.windows = {}
        
        # Navigation / Window Buttons
        nav_layout = QVBoxLayout()
        self.add_nav_btn(nav_layout, "Open 3D Digital Twin", "3d")
        self.add_nav_btn(nav_layout, "Open Chamber 1: Digester", "c1")
        self.add_nav_btn(nav_layout, "Open Chamber 2: H2 Gen", "c2")
        self.add_nav_btn(nav_layout, "Open Chamber 3: Plasma", "c3")
        self.add_nav_btn(nav_layout, "Open Chamber 4: Recovery", "c4")
        
        layout.addLayout(nav_layout)
        layout.addStretch()
        
        # Global Status
        status_box = QFrame()
        status_box.setStyleSheet(f"background-color: {THEME['bg_panel']}; border: 1px solid {THEME['border']}; border-radius: 8px; padding: 10px;")
        sb_layout = QVBoxLayout(status_box)
        self.lbl_global_status = QLabel("SYSTEM IDLE")
        self.lbl_global_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_global_status.setStyleSheet("color: white; font-weight: bold; font-family: Consolas; font-size: 16px;")
        sb_layout.addWidget(QLabel("Current State:", alignment=Qt.AlignmentFlag.AlignCenter))
        sb_layout.addWidget(self.lbl_global_status)
        layout.addWidget(status_box)
        
        # Footer Controls
        self.setup_footer(layout)
        
        # Brain
        self.brain = ReactorBrain()
        self.brain.update_signal.connect(self.update_all_windows)
        self.brain.start()
        
        # Initialize Windows (Hidden by default)
        self.init_windows()

    def add_nav_btn(self, layout, text, key):
        btn = QPushButton(text)
        btn.setStyleSheet(f"""
            QPushButton {{
                text-align: left; padding: 15px; border: 1px solid {THEME['border']}; 
                background-color: {THEME['bg_panel']}; color: white; border-radius: 6px;
                font-weight: bold; margin-bottom: 5px;
            }}
            QPushButton:hover {{ background-color: #252525; border-color: {THEME['accent']}; }}
        """)
        btn.clicked.connect(lambda: self.open_window(key))
        layout.addWidget(btn)

    def setup_footer(self, parent_layout):
        footer_layout = QHBoxLayout()
        
        btn_start = QPushButton("START")
        btn_start.setObjectName("BtnStart")
        btn_start.setProperty("class", "ControlBtn")
        btn_start.clicked.connect(lambda: self.brain.set_mode("START"))
        
        btn_pause = QPushButton("PAUSE")
        btn_pause.setObjectName("BtnPause")
        btn_pause.setProperty("class", "ControlBtn")
        btn_pause.clicked.connect(lambda: self.brain.set_mode("PAUSE"))
        
        btn_stop = QPushButton("STOP")
        btn_stop.setObjectName("BtnStop")
        btn_stop.setProperty("class", "ControlBtn")
        btn_stop.clicked.connect(lambda: self.brain.set_mode("STOP"))
        
        footer_layout.addWidget(btn_start)
        footer_layout.addWidget(btn_pause)
        footer_layout.addWidget(btn_stop)
        
        parent_layout.addLayout(footer_layout)

    def init_windows(self):
        # 3D
        self.windows["3d"] = Reactor3DWindow()
        
        # Chamber 1
        self.windows["c1"] = ChamberView(
            "Chamber 1: Acid Digester", 
            ["Temperature", "Pressure", "Acidity (pH)"],
            "Chamber 1 Temperature Trend", THEME['danger']
        )
        
        # Chamber 2
        self.windows["c2"] = ChamberView(
            "Chamber 2: Electrolysis Unit",
            ["Stack Voltage", "Current Amps", "H2 Flow Rate"],
            "H2 Production Rate", THEME['warning']
        )
        
        # Chamber 3
        self.windows["c3"] = ChamberView(
            "Chamber 3: PECVD Reactor",
            ["Plasma Stability", "RF Power", "Reflected Power"],
            "Plasma Stability Index (Model C)", THEME['accent']
        )
        
        # Chamber 4
        self.windows["c4"] = ChamberView(
            "Chamber 4: Cryogenic Condenser",
            ["Coolant Temp", "Recovery Rate", "Pump Load"],
            "Cooling Temperature", THEME['success']
        )

    def open_window(self, key):
        if key in self.windows:
            win = self.windows[key]
            win.show()
            win.raise_()
            win.activateWindow()

    def update_all_windows(self, data):
        # Update Main Dashboard
        self.lbl_global_status.setText(data['global_status'])
        
        # Update 3D
        if self.windows["3d"].isVisible():
            self.windows["3d"].viewer.update_state(data)
            
        # Update C1
        if self.windows["c1"].isVisible():
            c1 = self.windows["c1"]
            c1.update_table_row(0, data['c1_temp'], "°C")
            c1.update_table_row(1, data['c1_press'], "Atm")
            c1.update_table_row(2, data['c1_ph'], "pH")
            c1.update_graph(data['c1_temp'])
            
        # Update C2
        if self.windows["c2"].isVisible():
            c2 = self.windows["c2"]
            c2.update_table_row(0, data['c2_volt'], "V")
            c2.update_table_row(1, data['c2_current'], "A")
            c2.update_table_row(2, data['c2_h2_flow'], "L/min")
            c2.update_graph(data['c2_h2_flow'])
            
        # Update C3
        if self.windows["c3"].isVisible():
            c3 = self.windows["c3"]
            c3.update_table_row(0, data['c3_plasma'], "%")
            c3.update_table_row(1, data['c3_rf_power'], "W")
            c3.update_table_row(2, data['c3_reflected'], "W")
            c3.update_graph(data['c3_plasma'])
            
        # Update C4
        if self.windows["c4"].isVisible():
            c4 = self.windows["c4"]
            c4.update_table_row(0, data['c4_temp'], "°C")
            c4.update_table_row(1, data['c4_recovery'], "%")
            c4.update_table_row(2, data['c4_pump_load'], "%")
            c4.update_graph(data['c4_temp'])

    def closeEvent(self, event):
        # Close all child windows when main window closes
        for win in self.windows.values():
            win.close()
        event.accept()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ISERApp()
    window.show()
    sys.exit(app.exec())
