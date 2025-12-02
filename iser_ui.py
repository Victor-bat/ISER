import sys
import time
import random
import math
import numpy as np
import trimesh
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QPushButton, QFrame, 
                             QTableWidget, QTableWidgetItem, QHeaderView, QStackedWidget)
from PyQt6.QtCore import QTimer, Qt, QThread, pyqtSignal, QPoint, QPointF
from PyQt6.QtGui import QFont, QColor, QBrush, QWheelEvent, QMouseEvent
import pyqtgraph as pg

# --- LIBRARY SAFETY CHECK ---
try:
    import pyqtgraph.opengl as gl
except ImportError:
    print("❌ CRITICAL ERROR: 3D Libraries Missing!")
    print("Please run this command in your terminal:")
    print("pip install PyOpenGL PyOpenGL_accelerate")
    sys.exit(1)

# --- 1. VISUAL THEME ---
THEME = {
    "bg_app": "#121212",
    "bg_panel": "#1e1e1e",
    "bg_nav": "#181818",
    "text_main": "#ffffff",
    "text_dim": "#888888",
    "accent": "#00e5ff",
    "success": "#00E676",
    "danger": "#FF5252",
    "warning": "#FFC107",
    "border": "#333333",
    "table_alt": "#262626"
}

STYLES = f"""
QMainWindow {{ background-color: {THEME['bg_app']}; color: white; }}
QWidget {{ font-family: 'Segoe UI', sans-serif; }}
QWidget#Sidebar {{ background-color: {THEME['bg_nav']}; border-right: 1px solid {THEME['border']}; }}
QPushButton.NavBtn {{
    text-align: left; padding: 15px 20px; border: none; background-color: transparent; 
    color: {THEME['text_dim']}; font-size: 14px; font-weight: bold;
}}
QPushButton.NavBtn:hover {{ background-color: #252525; color: white; }}
QPushButton.NavBtn:checked {{ 
    background-color: {THEME['bg_panel']}; color: {THEME['accent']}; 
    border-left: 4px solid {THEME['accent']};
}}
QFrame#Footer {{ background-color: {THEME['bg_panel']}; border-top: 1px solid {THEME['border']}; }}
QPushButton.ControlBtn {{
    padding: 10px 20px; border-radius: 4px; font-weight: bold; font-size: 13px;
}}
QPushButton#BtnStart {{ background-color: {THEME['success']}; color: black; }}
QPushButton#BtnPause {{ background-color: {THEME['warning']}; color: black; }}
QPushButton#BtnStop {{ background-color: {THEME['danger']}; color: white; }}
QTableWidget {{
    background-color: {THEME['bg_panel']};
    gridline-color: {THEME['border']};
    border: 1px solid {THEME['border']};
    font-size: 14px;
}}
QTableWidget::item {{ padding: 5px; }}
QHeaderView::section {{
    background-color: #2d2d2d;
    color: {THEME['text_dim']};
    padding: 5px;
    border: 1px solid {THEME['border']};
    font-weight: bold;
}}
"""

# --- 2. BACKEND LOGIC ---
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
            "c3_plasma": 0.0, "c3_rf_power": 0.0, "c3_reflected": 0.0, "c3_progress": 0,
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
                    self.state["c2_progress"] = min(100, self.step - 50)
                if self.step > 120:
                    self.state["global_status"] = "SYNTHESIZING SILICON"
                    self.state["c3_plasma"] = 100.0 + random.uniform(-2, 2)
                    self.state["c3_rf_power"] = 1500 + random.uniform(-10, 10)
                    self.state["c3_reflected"] = 5 + random.uniform(0, 2)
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
        self.state["c1_press"] = 1.0
        self.state["global_status"] = "IDLE"
        self.update_signal.emit(self.state)

# --- 3. TRUE FREE CAMERA WITH CURSOR-FOCUSED ZOOM ---

class Reactor3D(gl.GLViewWidget):
    """
    Enhanced 3D Digital Twin with:
    - TRUE cursor-focused zoom (zooms toward mouse position)
    - Complete 6-axis freedom (move anywhere including below reactor)
    - Scale factor 50
    - Enhanced lighting
    """
    def __init__(self):
        super().__init__()
        
        # FREE CAMERA - completely unfocused
        self.opts['center'] = pg.Vector(0, 0, 0)
        self.opts['distance'] = 200
        self.opts['elevation'] = 30
        self.opts['azimuth'] = 45
        self.opts['fov'] = 60
        
        self.setBackgroundColor('#1a1a1a')
        
        # Grid at bottom
        g = gl.GLGridItem()
        g.setSize(x=200, y=200, z=0)
        g.setSpacing(x=20, y=20, z=20)
        g.translate(0, 0, -60)
        self.addItem(g)
        
        # Load OBJ Model
        obj_path = "reactor 2.obj"
        self.custom_obj = None
        obj_mesh = self.load_obj_to_meshitem(obj_path)
        if obj_mesh is not None:
            self.custom_obj = obj_mesh
            self.addItem(self.custom_obj)
            print("✅ Reactor model loaded (Scale: 50x, Enhanced Lighting)")
        
        print("🎮 TRUE FREE CAMERA CONTROLS:")
        print("   • Left Click + Drag: Rotate (full 360° - top, bottom, anywhere)")
        print("   • Middle/Right Click + Drag: Pan freely in all directions")
        print("   • Mouse Wheel: Zoom TOWARDS CURSOR (not fixed point)")
        print("   • Shift + Wheel: Fast zoom")
        print("   • You can move below, above, inside - complete freedom!")

    def get_camera_vectors(self):
        """Calculate camera forward, right, and up vectors"""
        elev = np.radians(self.opts['elevation'])
        azim = np.radians(self.opts['azimuth'])
        
        # Forward vector (direction camera is looking)
        forward = np.array([
            np.cos(elev) * np.sin(azim),
            np.cos(elev) * np.cos(azim),
            np.sin(elev)
        ])
        
        # Right vector (perpendicular to forward and world up)
        world_up = np.array([0, 0, 1])
        right = np.cross(forward, world_up)
        right = right / (np.linalg.norm(right) + 1e-10)
        
        # Up vector (perpendicular to forward and right)
        up = np.cross(right, forward)
        up = up / (np.linalg.norm(up) + 1e-10)
        
        return forward, right, up

    def wheelEvent(self, ev):
        """
        TRUE CURSOR-FOCUSED ZOOM
        Zooms towards the 3D point under the cursor, not a fixed center
        """
        delta = ev.angleDelta().y()
        
        # Zoom speed
        if ev.modifiers() & Qt.KeyboardModifier.ShiftModifier:
            zoom_factor = 0.85 if delta > 0 else 1.15  # Fast zoom
        else:
            zoom_factor = 0.92 if delta > 0 else 1.08  # Normal zoom
        
        # Get mouse position in widget
        pos = ev.position() if hasattr(ev, 'position') else ev.pos()
        mouse_x = pos.x()
        mouse_y = pos.y()
        
        # Widget dimensions
        width = self.width()
        height = self.height()
        
        # Normalize mouse position to [-1, 1] range
        norm_x = (mouse_x / width) * 2 - 1
        norm_y = -((mouse_y / height) * 2 - 1)  # Flip Y
        
        # Calculate the 3D ray direction under the cursor
        forward, right, up = self.get_camera_vectors()
        
        # Apply FOV scaling
        fov_rad = np.radians(self.opts['fov'])
        aspect = width / height if height > 0 else 1
        
        # Ray direction in camera space
        ray_dir = forward + (right * norm_x * np.tan(fov_rad/2) * aspect) + (up * norm_y * np.tan(fov_rad/2))
        ray_dir = ray_dir / np.linalg.norm(ray_dir)
        
        # Current camera position
        cam_center = np.array([self.opts['center'].x(), self.opts['center'].y(), self.opts['center'].z()])
        cam_pos = cam_center - forward * self.opts['distance']
        
        # Point in 3D space at current distance
        target_point = cam_pos + ray_dir * self.opts['distance']
        
        # Move camera toward target point
        move_vector = ray_dir * self.opts['distance'] * (1 - zoom_factor)
        
        # Update camera center and distance
        self.opts['center'] = pg.Vector(
            cam_center[0] + move_vector[0],
            cam_center[1] + move_vector[1],
            cam_center[2] + move_vector[2]
        )
        
        self.opts['distance'] *= zoom_factor
        self.opts['distance'] = max(0.1, min(5000, self.opts['distance']))
        
        self.update()
        ev.accept()

    def mouseMoveEvent(self, ev):
        """
        COMPLETE FREE MOVEMENT
        Can rotate and move in ALL directions including below reactor
        """
        current_pos = ev.pos()
        if isinstance(current_pos, QPointF):
            current_pos = current_pos.toPoint()
        
        if hasattr(self, 'mousePos'):
            prev_pos = self.mousePos
            if isinstance(prev_pos, QPointF):
                prev_pos = prev_pos.toPoint()
            diff = current_pos - prev_pos
        else:
            diff = QPoint(0, 0)
        
        self.mousePos = current_pos
        
        if ev.buttons() == Qt.MouseButton.LeftButton:
            # COMPLETE FREE ROTATION - no restrictions
            self.opts['azimuth'] -= diff.x() * 0.5
            self.opts['elevation'] += diff.y() * 0.5
            # NO CLAMPING - can go below, above, anywhere
            
            self.update()
            
        elif ev.buttons() == Qt.MouseButton.MiddleButton or ev.buttons() == Qt.MouseButton.RightButton:
            # FREE PAN in camera space
            forward, right, up = self.get_camera_vectors()
            
            # Pan speed scaled by distance
            pan_speed = self.opts['distance'] * 0.002
            
            x_delta = diff.x() * pan_speed
            y_delta = diff.y() * pan_speed
            
            if ev.modifiers() & Qt.KeyboardModifier.ControlModifier:
                # Pan along camera forward/backward (Z-axis)
                pan_vector = forward * y_delta
            else:
                # Pan along camera right/up (XY plane)
                pan_vector = right * x_delta - up * y_delta
            
            # Move center point freely in space
            self.opts['center'] += pg.Vector(pan_vector[0], pan_vector[1], pan_vector[2])
            
            self.update()

    def load_obj_to_meshitem(self, obj_path):
        """Load OBJ with scale 50 and bright lighting"""
        try:
            print(f"🔄 Loading OBJ file: {obj_path}")
            mesh = trimesh.load(obj_path, force='mesh')
            print(f"✅ Loaded {len(mesh.vertices)} vertices and {len(mesh.faces)} faces")
            
            vertices = np.array(mesh.vertices, dtype=np.float32)
            faces = np.array(mesh.faces, dtype=np.uint32)
            meshdata = gl.MeshData(vertexes=vertices, faces=faces)
            
            meshitem = gl.GLMeshItem(
                meshdata=meshdata,
                smooth=True,
                color=(0.95, 0.95, 0.95, 1.0),  # Bright white
                shader='shaded',
                glOptions='opaque',
                drawEdges=False
            )
            
            # SCALE 50
            scale_factor = 50.0
            meshitem.scale(scale_factor, scale_factor, scale_factor)
            
            # Rotate vertical
            meshitem.rotate(90, 1, 0, 0)
            
            # Position on grid
            meshitem.translate(0, 0, -60)
            
            return meshitem
            
        except Exception as e:
            print(f"❌ Error loading OBJ: {e}")
            return None

    def update_state(self, data):
        """Update with bright pulsing colors"""
        if self.custom_obj is not None:
            progress = max(data['c1_progress'], data['c2_progress'], 
                          data['c3_progress'], data['c4_progress'])
            
            if progress > 0:
                pulse = 0.8 + (0.2 * math.sin(time.time() * 3))
                self.custom_obj.setColor((0.7 * pulse, 0.85 * pulse, 1.0, 1.0))
            else:
                self.custom_obj.setColor((0.95, 0.95, 0.95, 1.0))

# --- 4. MAIN WINDOW ---
class ISERApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ISER Reactor Commander")
        self.resize(1280, 720)
        self.setStyleSheet(STYLES)
        self.buffer_size = 100
        self.data_buffers = {
            "c1": np.zeros(self.buffer_size),
            "c2": np.zeros(self.buffer_size),
            "c3": np.zeros(self.buffer_size),
            "c4": np.zeros(self.buffer_size)
        }
        central = QWidget()
        self.setCentralWidget(central)
        self.main_layout = QHBoxLayout(central)
        self.main_layout.setContentsMargins(0,0,0,0)
        self.main_layout.setSpacing(0)
        self.setup_sidebar()
        content_area = QWidget()
        content_layout = QVBoxLayout(content_area)
        content_layout.setContentsMargins(0,0,0,0)
        self.stack = QStackedWidget()
        self.setup_pages()
        self.setup_footer()
        content_layout.addWidget(self.stack)
        content_layout.addWidget(self.footer)
        self.main_layout.addWidget(self.sidebar)
        self.main_layout.addWidget(content_area)
        self.brain = ReactorBrain()
        self.brain.update_signal.connect(self.update_ui)
        self.brain.start()
    def setup_sidebar(self):
        self.sidebar = QWidget()
        self.sidebar.setObjectName("Sidebar")
        self.sidebar.setFixedWidth(240)
        layout = QVBoxLayout(self.sidebar)
        title = QLabel("ISER\nMONITOR")
        title.setStyleSheet(f"font-size: 26px; font-weight: bold; color: {THEME['accent']}; padding: 20px 10px;")
        layout.addWidget(title)
        self.nav_group = []
        navs = ["3D Digital Twin", "Chamber 1: Digester", "Chamber 2: H2 Gen", "Chamber 3: Plasma", "Chamber 4: Recovery"]
        for i, name in enumerate(navs):
            btn = QPushButton(name)
            btn.setProperty("class", "NavBtn")
            btn.setCheckable(True)
            btn.clicked.connect(lambda _, x=i: self.switch_page(x))
            layout.addWidget(btn)
            self.nav_group.append(btn)
        layout.addStretch()
        status_box = QFrame()
        status_box.setStyleSheet(f"background-color: {THEME['bg_panel']}; border-top: 1px solid {THEME['border']};")
        sb_layout = QVBoxLayout(status_box)
        self.lbl_global_status = QLabel("SYSTEM IDLE")
        self.lbl_global_status.setStyleSheet("color: white; font-weight: bold; font-family: Consolas;")
        sb_layout.addWidget(QLabel("Current State:"))
        sb_layout.addWidget(self.lbl_global_status)
        layout.addWidget(status_box)
        self.nav_group[0].setChecked(True)
    def setup_pages(self):
        pg_over = QWidget()
        l_over = QVBoxLayout(pg_over)
        l_over.setContentsMargins(0, 0, 0, 0)
        l_over.setSpacing(0)
        self.reactor_model = Reactor3D()
        l_over.addWidget(self.reactor_model)
        self.stack.addWidget(pg_over)
        self.c1_table = self.create_data_table(["Temperature", "Pressure", "Acidity (pH)"])
        self.c1_graph = self.create_graph("Chamber 1 Temperature Trend", THEME['danger'])
        self.stack.addWidget(self.create_split_view("Chamber 1: Acid Digester", self.c1_table, self.c1_graph))
        self.c2_table = self.create_data_table(["Stack Voltage", "Current Amps", "H2 Flow Rate"])
        self.c2_graph = self.create_graph("H2 Production Rate", THEME['warning'])
        self.stack.addWidget(self.create_split_view("Chamber 2: Electrolysis Unit", self.c2_table, self.c2_graph))
        self.c3_table = self.create_data_table(["Plasma Stability", "RF Power", "Reflected Power"])
        self.c3_graph = self.create_graph("Plasma Stability Index (Model C)", THEME['accent'])
        self.stack.addWidget(self.create_split_view("Chamber 3: PECVD Reactor", self.c3_table, self.c3_graph))
        self.c4_table = self.create_data_table(["Coolant Temp", "Recovery Rate", "Pump Load"])
        self.c4_graph = self.create_graph("Cooling Temperature", THEME['success'])
        self.stack.addWidget(self.create_split_view("Chamber 4: Cryogenic Condenser", self.c4_table, self.c4_graph))
    def create_split_view(self, title, table_widget, graph_widget):
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(30, 20, 30, 20)
        header = QLabel(title)
        header.setStyleSheet("font-size: 20px; font-weight: bold; color: white; margin-bottom: 10px;")
        layout.addWidget(header)
        split = QHBoxLayout()
        table_container = QFrame()
        table_container.setStyleSheet(f"background-color: {THEME['bg_panel']}; border: 1px solid {THEME['border']}; border-radius: 6px;")
        t_layout = QVBoxLayout(table_container)
        t_layout.addWidget(QLabel("LIVE METRICS"))
        t_layout.addWidget(table_widget)
        split.addWidget(table_container, 1)
        graph_container = QFrame()
        graph_container.setStyleSheet(f"background-color: {THEME['bg_panel']}; border: 1px solid {THEME['border']}; border-radius: 6px;")
        g_layout = QVBoxLayout(graph_container)
        g_layout.addWidget(graph_widget)
        split.addWidget(graph_container, 2)
        layout.addLayout(split)
        return container
    def create_data_table(self, row_labels):
        table = QTableWidget()
        table.setRowCount(len(row_labels))
        table.setColumnCount(3)
        table.setHorizontalHeaderLabels(["PARAMETER", "VALUE", "UNIT"])
        table.verticalHeader().setVisible(False)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.setShowGrid(True)
        table.setAlternatingRowColors(True)
        table.setStyleSheet(f"alternate-background-color: {THEME['table_alt']};")
        for i, label in enumerate(row_labels):
            item_lbl = QTableWidgetItem(label)
            item_lbl.setFlags(Qt.ItemFlag.ItemIsEnabled)
            table.setItem(i, 0, item_lbl)
            item_val = QTableWidgetItem("--")
            item_val.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            item_val.setFont(QFont("Consolas", 12, QFont.Weight.Bold))
            table.setItem(i, 1, item_val)
            item_unit = QTableWidgetItem("-")
            item_unit.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            table.setItem(i, 2, item_unit)
        return table
    def create_graph(self, title, color):
        plot = pg.PlotWidget()
        plot.setBackground(THEME['bg_panel'])
        plot.setTitle(title, color="#aaa", size="10pt")
        plot.showGrid(x=True, y=True, alpha=0.2)
        plot.getAxis('left').setPen(color="#666")
        plot.getAxis('bottom').setPen(color="#666")
        curve = plot.plot(pen=pg.mkPen(color, width=2))
        plot.curve_ref = curve
        return plot
    def setup_footer(self):
        self.footer = QFrame()
        self.footer.setObjectName("Footer")
        self.footer.setFixedHeight(70)
        layout = QHBoxLayout(self.footer)
        layout.setContentsMargins(20, 10, 20, 10)
        layout.addWidget(QLabel("QUICK ACCESS:", styleSheet="color: #666; font-weight: bold;"))
        btn_start = QPushButton("START PROCESS")
        btn_start.setObjectName("BtnStart")
        btn_start.setProperty("class", "ControlBtn")
        btn_start.clicked.connect(lambda: self.brain.set_mode("START"))
        btn_pause = QPushButton("PAUSE")
        btn_pause.setObjectName("BtnPause")
        btn_pause.setProperty("class", "ControlBtn")
        btn_pause.clicked.connect(lambda: self.brain.set_mode("PAUSE"))
        btn_stop = QPushButton("EMERGENCY STOP")
        btn_stop.setObjectName("BtnStop")
        btn_stop.setProperty("class", "ControlBtn")
        btn_stop.clicked.connect(lambda: self.brain.set_mode("STOP"))
        layout.addWidget(btn_start)
        layout.addWidget(btn_pause)
        layout.addStretch()
        layout.addWidget(btn_stop)
    def switch_page(self, idx):
        self.stack.setCurrentIndex(idx)
        for i, btn in enumerate(self.nav_group):
            btn.setChecked(i == idx)
    def update_table_row(self, table, row, val, unit):
        table.item(row, 1).setText(f"{val:.2f}")
        table.item(row, 1).setForeground(QBrush(QColor(THEME['success'])))
        table.item(row, 2).setText(unit)
    def update_ui(self, data):
        self.lbl_global_status.setText(data['global_status'])
        self.reactor_model.update_state(data)
        self.update_table_row(self.c1_table, 0, data['c1_temp'], "°C")
        self.update_table_row(self.c1_table, 1, data['c1_press'], "Atm")
        self.update_table_row(self.c1_table, 2, data['c1_ph'], "pH")
        self.data_buffers['c1'] = np.roll(self.data_buffers['c1'], -1)
        self.data_buffers['c1'][-1] = data['c1_temp']
        self.c1_graph.curve_ref.setData(self.data_buffers['c1'])
        self.update_table_row(self.c2_table, 0, data['c2_volt'], "V")
        self.update_table_row(self.c2_table, 1, data['c2_current'], "A")
        self.update_table_row(self.c2_table, 2, data['c2_h2_flow'], "L/min")
        self.data_buffers['c2'] = np.roll(self.data_buffers['c2'], -1)
        self.data_buffers['c2'][-1] = data['c2_h2_flow']
        self.c2_graph.curve_ref.setData(self.data_buffers['c2'])
        self.update_table_row(self.c3_table, 0, data['c3_plasma'], "%")
        self.update_table_row(self.c3_table, 1, data['c3_rf_power'], "W")
        self.update_table_row(self.c3_table, 2, data['c3_reflected'], "W")
        self.data_buffers['c3'] = np.roll(self.data_buffers['c3'], -1)
        self.data_buffers['c3'][-1] = data['c3_plasma']
        self.c3_graph.curve_ref.setData(self.data_buffers['c3'])
        self.update_table_row(self.c4_table, 0, data['c4_temp'], "°C")
        self.update_table_row(self.c4_table, 1, data['c4_recovery'], "%")
        self.update_table_row(self.c4_table, 2, data['c4_pump_load'], "%")
        self.data_buffers['c4'] = np.roll(self.data_buffers['c4'], -1)
        self.data_buffers['c4'][-1] = data['c4_temp']
        self.c4_graph.curve_ref.setData(self.data_buffers['c4'])

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ISERApp()
    window.show()
    sys.exit(app.exec())
