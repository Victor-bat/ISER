import sys
import math
import time
import os
import numpy as np
import trimesh
import pyqtgraph as pg
import pyqtgraph.opengl as gl
from PyQt6.QtCore import Qt, QPoint, QPointF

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
        obj_path = os.path.join(os.path.dirname(__file__), "reactor 2.obj")
        self.custom_obj = None
        obj_mesh = self.load_obj_to_meshitem(obj_path)
        if obj_mesh is not None:
            self.custom_obj = obj_mesh
            self.addItem(self.custom_obj)
            print("Reactor model loaded (Scale: 50x, Enhanced Lighting)")
        
        print("TRUE FREE CAMERA CONTROLS:")
        print("   - Left Click + Drag: Rotate (full 360 deg - top, bottom, anywhere)")
        print("   - Middle/Right Click + Drag: Pan freely in all directions")
        print("   - Mouse Wheel: Zoom TOWARDS CURSOR (not fixed point)")
        print("   - Shift + Wheel: Fast zoom")
        print("   - You can move below, above, inside - complete freedom!")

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
        """Load OBJ with auto-scaling and robust Scene handling"""
        try:
            print(f"Loading OBJ file: {obj_path}")
            # Load mesh (force not used, we handle type check manually for safety)
            mesh = trimesh.load(obj_path)
            
            # Handle Scene objects (common in split OBJs) by concatenating
            if isinstance(mesh, trimesh.Scene):
                print("Object loaded as Scene - concatenating geometries...")
                if len(mesh.geometry) == 0:
                    print("Error: Scene is empty")
                    return None
                
                # Dump scene to single mesh
                mesh = mesh.dump(concatenate=True)
                
            print(f"Loaded {len(mesh.vertices)} vertices and {len(mesh.faces)} faces")
            
            # --- AUTO-NORMALIZATION ---
            # 1. Center the mesh
            # Using bounding box center often feels more "centered" for rotation than center of mass
            mesh.vertices -= mesh.bounds.mean(axis=0)
            
            # 2. Scale to reasonable size (e.g. 150 units max dimension)
            # This ensures it's visible regardless of original units (mm, cm, m, inches)
            max_extent = np.max(mesh.extents)
            if max_extent > 0:
                scale_factor = 150.0 / max_extent
                mesh.apply_scale(scale_factor)
                print(f"Auto-scaled model by {scale_factor:.4f}x to fit viewport")
            
            # Convert to numpy for GL
            vertices = np.array(mesh.vertices, dtype=np.float32)
            faces = np.array(mesh.faces, dtype=np.uint32)
            
            meshdata = gl.MeshData(vertexes=vertices, faces=faces)
            
            meshitem = gl.GLMeshItem(
                meshdata=meshdata,
                smooth=True,
                color=(0.95, 0.95, 0.95, 1.0),  # Bright white base
                shader='shaded',
                glOptions='opaque',
                drawEdges=False
            )
            
            # Orientation adjustment (Common for CAD exports to GL)
            meshitem.rotate(90, 1, 0, 0)
            
            # Position at center (since we centered vertices, (0,0,0) is good)
            # But we might want it slightly above grid
            meshitem.translate(0, 0, 0)
            
            return meshitem
            
        except Exception as e:
            print(f"CRITICAL ERROR loading OBJ: {e}")
            import traceback
            traceback.print_exc()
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
