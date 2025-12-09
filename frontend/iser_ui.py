import sys
import json
import urllib.request
import os
import ctypes
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QPushButton, QFrame, QMessageBox,
                             QStackedWidget)
from PyQt6.QtCore import Qt, QTimer
# Import modular components
from theme import THEME, STYLES
from reactor_brain import ReactorBrain
from reactor_3d import Reactor3D
from chamber_1 import Chamber1
from chamber_2 import Chamber2
from chamber_3 import Chamber3
from chamber_4 import Chamber4
from PyQt6.QtGui import QColor, QIcon

# 3D View Wrapper
class Reactor3DView(QWidget):
    def __init__(self):
        super().__init__()
        # No margins for immersive 3D
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.viewer = Reactor3D()
        layout.addWidget(self.viewer)

# Main Dashboard Application
class ISERApp(QMainWindow):
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle("ISER Reactor Commander")
        
        # Absolute path for icon
        icon_path = os.path.abspath(os.path.join(os.path.dirname(__file__), 'assets', 'logo.png'))
        self.setWindowIcon(QIcon(icon_path))
        
        self.resize(1280, 800)
        self.setStyleSheet(STYLES)


        
        # Central Widget is the container
        central = QWidget()
        self.setCentralWidget(central)
        
        # Main Layout: Sidebar (Left) + Content Stack (Right)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # --- Sidebar ---
        self.sidebar = QFrame()
        self.sidebar.setObjectName("Sidebar")
        self.sidebar.setFixedWidth(280)
        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(20, 30, 20, 30)
        sidebar_layout.setSpacing(10)
        
        # Title
        title = QLabel("ISER\nMONITOR")
        title.setObjectName("AppTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addWidget(title)
        
        # Nav Buttons (Keep references to update checked state)
        self.nav_btns = []
        self.add_sidebar_btn(sidebar_layout, "3D Digital Twin", 0)
        self.add_sidebar_btn(sidebar_layout, "Chamber 1: Digester", 1)
        self.add_sidebar_btn(sidebar_layout, "Chamber 2: H2 Gen", 2)
        self.add_sidebar_btn(sidebar_layout, "Chamber 3: Plasma", 3)
        self.add_sidebar_btn(sidebar_layout, "Chamber 4: Recovery", 4)
        
        sidebar_layout.addStretch()
        
        # Status Box
        status_box = QFrame()
        status_box.setObjectName("StatusBox")
        sb_layout = QVBoxLayout(status_box)
        self.lbl_global_status = QLabel("SYSTEM IDLE")
        self.lbl_global_status.setObjectName("StatusLabel")
        self.lbl_global_status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        lbl_state = QLabel("Current State:", alignment=Qt.AlignmentFlag.AlignCenter)
        lbl_state.setStyleSheet(f"color: {THEME['text_dim']}; font-size: 12px; margin-bottom: 5px;")
        
        sb_layout.addWidget(lbl_state)
        sb_layout.addWidget(self.lbl_global_status)
        sidebar_layout.addWidget(status_box)
        
        # Footer Controls
        self.setup_footer_controls(sidebar_layout)
        
        main_layout.addWidget(self.sidebar)
        
        # --- Content Stack ---
        self.stack = QStackedWidget()
        main_layout.addWidget(self.stack)
        
        # Initialize Views
        self.views = {}
        self.init_views()
        
        # Default View
        self.stack.setCurrentIndex(0)
        
        # Brain
        self.brain = ReactorBrain()
        self.brain.update_signal.connect(self.update_all_views)
        self.brain.start()
        
        # REAL-TIME DB LOGGING
        self.db_timer = QTimer()
        self.db_timer.timeout.connect(self.log_to_db)
        self.db_timer.start(1000) # Log every 1 second

    def add_sidebar_btn(self, layout, text, index):
        btn = QPushButton(text)
        btn.setProperty("class", "NavBtn")
        btn.setCheckable(True)
        btn.setAutoExclusive(True)
        if index == 0: btn.setChecked(True)
        
        btn.clicked.connect(lambda: self.switch_view(index))
        layout.addWidget(btn)
        self.nav_btns.append(btn)

    def setup_footer_controls(self, layout):
        controls_layout = QHBoxLayout()
        
        # Guided Button
        self.btn_guided = QPushButton("▶ START")
        self.btn_guided.setObjectName("BtnStart")
        self.btn_guided.setProperty("class", "ControlBtn")
        self.btn_guided.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_guided.clicked.connect(self.handle_guided_click)
        self.guided_stage = 0 
        
        btn_pause = QPushButton("PAUSE")
        btn_pause.setObjectName("BtnPause")
        btn_pause.setProperty("class", "ControlBtn")
        btn_pause.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_pause.clicked.connect(lambda: self.brain.set_mode("PAUSE"))
        
        btn_stop = QPushButton("STOP")
        btn_stop.setObjectName("BtnStop")
        btn_stop.setProperty("class", "ControlBtn")
        btn_stop.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_stop.clicked.connect(self.stop_process)
        
        controls_layout.addWidget(self.btn_guided, 2)
        controls_layout.addWidget(btn_pause, 1)
        controls_layout.addWidget(btn_stop, 1)
        
        layout.addLayout(controls_layout)

    def handle_guided_click(self):
        # Stage 0: Start -> Chamber 1
        if self.guided_stage == 0:
            self.brain.set_mode("START")
            self.switch_view(1)
            self.activate_chamber('c1')
            self.guided_stage = 1
            self.btn_guided.setText("➜ NEXT: CHAMBER 2")
            self.btn_guided.setStyleSheet(f"background-color: {THEME['accent']}; color: {THEME['bg_dark']}; font-weight: bold;")
            
        # Stage 1: Chamber 1 -> Chamber 2
        elif self.guided_stage == 1:
            self.switch_view(2)
            self.activate_chamber('c2')
            self.guided_stage = 2
            self.btn_guided.setText("➜ NEXT: CHAMBER 3")
            
        # Stage 2: Chamber 2 -> Chamber 3
        elif self.guided_stage == 2:
            self.switch_view(3)
            self.activate_chamber('c3')
            self.guided_stage = 3
            self.btn_guided.setText("➜ NEXT: CHAMBER 4")
            
        # Stage 3: Chamber 3 -> Chamber 4
        elif self.guided_stage == 3:
            self.switch_view(4)
            self.activate_chamber('c4')
            self.guided_stage = 4
            self.btn_guided.setText("✔️ ALL ACTIVE")
            self.btn_guided.setEnabled(False)
            self.btn_guided.setStyleSheet(f"background-color: {THEME['success']}; color: white; font-weight: bold;")
            QMessageBox.information(self, "Full Cycle", "All Chambers are now active and synchronized.")

    def activate_chamber(self, key):
        """Helper to auto-start a chamber if possible"""
        try:
            view = self.views[key]
            view.fetch_ai_params()
            view.start_simulation()
        except Exception:
            pass # Fail gracefully

    def stop_process(self):
        self.brain.set_mode("STOP")
        # Reset Guided State
        self.guided_stage = 0
        self.btn_guided.setText("▶ START")
        self.btn_guided.setEnabled(True)
        self.btn_guided.setStyleSheet("") # Reset style
        
        # Stop all simulations
        for key in ['c1', 'c2', 'c3', 'c4']:
            if key in self.views:
                try:
                    self.views[key].stop_simulation()
                except: pass

    def switch_view(self, index):
        self.stack.setCurrentIndex(index)
        # Ensure sidebar button matches
        if 0 <= index < len(self.nav_btns):
            self.nav_btns[index].setChecked(True)

    def init_views(self):
        # Callback for user inputs
        input_cb = lambda k, v: self.brain.update_value(k, v)
        
        # 0: 3D
        self.views["3d"] = Reactor3DView()
        self.stack.addWidget(self.views["3d"])
        
        # 1: Chamber 1
        self.views["c1"] = Chamber1(
            next_callback=lambda: self.switch_view(2),
            input_callback=input_cb
        )
        self.stack.addWidget(self.views["c1"])
        
        # 2: Chamber 2
        self.views["c2"] = Chamber2(
            next_callback=lambda: self.switch_view(3),
            input_callback=input_cb
        )
        self.stack.addWidget(self.views["c2"])
        
        # 3: Chamber 3
        self.views["c3"] = Chamber3(
            next_callback=lambda: self.switch_view(4),
            input_callback=input_cb
        )
        self.stack.addWidget(self.views["c3"])
        
        # 4: Chamber 4
        self.views["c4"] = Chamber4(
            input_callback=input_cb
        )
        self.stack.addWidget(self.views["c4"])

    def log_to_db(self):
        """Send current state to DB Service (Port 5003) for logging"""
        try:
            url = "http://localhost:5003/api/log_data"
            data = json.dumps(self.brain.state).encode('utf-8')
            req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
            with urllib.request.urlopen(req, timeout=0.1):
                pass # Fire and forget
        except Exception:
            pass # Silent fail if DB service is down to avoid UI lag

    def update_all_views(self, data):
        # Global Status
        self.lbl_global_status.setText(data['global_status'])
        
        # Update 3D (Index 0)
        self.views["3d"].viewer.update_state(data)
            
        # Update C1 (Index 1)
        if self.views["c1"].isVisible():
            c1 = self.views["c1"]
            c1.update_table_row(0, data['c1_temp'], "°C")
            c1.update_table_row(1, data['c1_press'], "Atm")
            c1.update_table_row(2, data['c1_ph'], "pH")
            c1.update_graph(0, data['c1_temp'])
            c1.update_graph(1, data['c1_press'])
            c1.update_graph(2, data['c1_ph'])
            
        # Update C2 (Index 2)
        if self.views["c2"].isVisible():
            c2 = self.views["c2"]
            c2.update_table_row(0, data['c2_volt'], "V")
            c2.update_table_row(1, data['c2_current'], "A")
            c2.update_table_row(2, data['c2_ph'], "pH")
            c2.update_table_row(3, data['c2_temp'], "°C")
            
            c2.update_graph(0, data['c2_volt'])
            c2.update_graph(1, data['c2_current'])
            c2.update_graph(2, data['c2_ph'])
            c2.update_graph(3, data['c2_temp'])
            
        # Update C3 (Index 3)
        if self.views["c3"].isVisible():
            c3 = self.views["c3"]
            
            # Table Updates
            c3.update_table_row(0, data['c3_input_power'], "W")
            c3.update_table_row(1, data['c3_voltage'], "V")
            c3.update_table_row(2, data['c3_current'], "A")
            c3.update_table_row(3, data['c3_pressure'], "Torr")
            c3.update_table_row(4, data['c3_vacuum'], "Torr")
            c3.update_table_row(5, data['c3_flow'], "sccm")
            c3.update_table_row(6, data['c3_ion_energy'], "eV")
            
            # Graph Updates
            c3.update_graph(0, data['c3_input_power'])
            c3.update_graph(1, data['c3_voltage'])
            c3.update_graph(2, data['c3_current'])
            c3.update_graph(3, data['c3_pressure'])
            c3.update_graph(4, data['c3_vacuum'])
            c3.update_graph(5, data['c3_flow'])
            c3.update_graph(6, data['c3_ion_energy'])
            
        # Update C4 (Index 4)
        if self.views["c4"].isVisible():
            c4 = self.views["c4"]
            c4.update_table_row(0, data['c4_temp'], "°C")
            c4.update_table_row(1, data['c4_recovery'], "%")
            c4.update_table_row(2, data['c4_pump_load'], "%")
            c4.update_table_row(3, data['c4_pressure'], "Torr")
            c4.update_table_row(4, data['c4_flow'], "L/min")
            c4.update_table_row(5, data['c4_purity'], "%")
            
            c4.update_graph(0, data['c4_temp'])
            c4.update_graph(1, data['c4_recovery'])
            c4.update_graph(2, data['c4_pump_load'])
            c4.update_graph(3, data['c4_pressure'])
            c4.update_graph(4, data['c4_flow'])
            c4.update_graph(5, data['c4_purity'])

    def closeEvent(self, event):
        self.brain.terminate() # Ensure thread stops
        event.accept()

if __name__ == "__main__":
    # FIX: Separation for Taskbar Icon on Windows (Must be before QApplication)
    try:
        myappid = 'iser.reactor.commander.1.0'
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
    except ImportError:
        pass

    app = QApplication(sys.argv)
    
    # Set App-level Icon
    icon_path = os.path.abspath(os.path.join(os.path.dirname(__file__), 'assets', 'logo.png'))
    app.setWindowIcon(QIcon(icon_path))

    window = ISERApp()
    window.show()
    sys.exit(app.exec())
