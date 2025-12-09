import sys
import os
import threading
import time
import ctypes

# Add paths for bundled environment
if getattr(sys, 'frozen', False):
    # Running as compiled exe
    base_dir = sys._MEIPASS
else:
    # Running as script
    base_dir = os.path.dirname(os.path.abspath(__file__))

# Ensure backend and frontend are importable
sys.path.append(os.path.join(base_dir, 'backend'))
sys.path.append(os.path.join(base_dir, 'frontend'))

# Change working directory to base_dir to ensure assets/DBs are found relative to CWD if needed
# But for MEIPASS it's tricky.
# We will trust absolute paths handling in the modules.

# Import Services
from backend import model_a_backend, model_c_backend, db_service
from frontend.iser_ui import ISERApp
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QIcon

def main():
    print("--- ISER BUNDLED LAUNCHER ---")
    
    # 1. Start Backends in Background Strings
    print("Starting Model A...")
    t_a = threading.Thread(target=model_a_backend.run_server, daemon=True)
    t_a.start()
    
    print("Starting Model C...")
    t_c = threading.Thread(target=model_c_backend.run_server, daemon=True)
    t_c.start()
    
    print("Starting DB Service...")
    t_db = threading.Thread(target=db_service.run_server, daemon=True)
    t_db.start()
    
    # Allow small warmup
    time.sleep(1)
    
    # 2. Start Frontend (Main Thread)
    # FIX: Taskbar Icon
    try:
        myappid = 'iser.reactor.commander.1.0'
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
    except: pass
    
    app = QApplication(sys.argv)
    
    # Icon handling for bundle
    if getattr(sys, 'frozen', False):
        icon_path = os.path.join(sys._MEIPASS, 'frontend', 'assets', 'logo.png')
    else:
        icon_path = os.path.join(base_dir, 'frontend', 'assets', 'logo.png')
        
    app.setWindowIcon(QIcon(icon_path))
    
    window = ISERApp()
    window.show()
    
    print("ISER System UI Running.")
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
