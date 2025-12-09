import subprocess
import time
import os
import sys

def start_process(command, cwd):
    print(f"Starting: {' '.join(command)}")
    return subprocess.Popen(command, cwd=cwd, shell=True)

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    backend_dir = os.path.join(base_dir, "backend")
    frontend_dir = os.path.join(base_dir, "frontend")

    print(f"--- LAUNCHING ISER SYSTEM ---")
    
    # 0. Cleanup existing ports to prevent conflicts
    print("Checking for existing processes on ports 5000, 5001, 5003...")
    cleanup_cmd = "$port=5000; $p = Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue; if ($p) { Stop-Process -Id $p.OwningProcess -Force }; " \
                  "$port=5001; $p = Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue; if ($p) { Stop-Process -Id $p.OwningProcess -Force }; " \
                  "$port=5003; $p = Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue; if ($p) { Stop-Process -Id $p.OwningProcess -Force }"
    
    try:
        subprocess.run(["powershell", "-Command", cleanup_cmd], capture_output=True)
        print("Ports cleaned.")
    except Exception as e:
        print(f"Port cleanup warning: {e}")
    
    # 1. Start Backend Model A
    print("\n[1/3] Launching Model A Backend (Port 5000)...")
    model_a = start_process([sys.executable, "model_a_backend.py"], cwd=backend_dir)
    
    # 2. Start Backend Model C
    print("\n[2/4] Launching Model C Backend (Port 5001)...")
    model_c = start_process([sys.executable, "model_c_backend.py"], cwd=backend_dir)
    
    # 3. Start Database Service
    print("\n[3/4] Launching Realtime Database (Port 5003)...")
    db_service = start_process([sys.executable, "db_service.py"], cwd=backend_dir)
    
    # Wait for backends to initialize
    print("\nWaiting for backends to stabilize...")
    time.sleep(2)
    
    # 4. Start Frontend UI
    print("\n[4/4] Launching ISER Frontend Dashboard...")
    # We use python to run the UI script. 
    frontend = start_process([sys.executable, "iser_ui.py"], cwd=frontend_dir)
    
    print("\n[SYSTEM RUNNING]")
    print("Close this window to shut down all services.")
    
    try:
        # Keep script running to monitor processes
        while True:
            time.sleep(1)
            # Check if UI closed
            if frontend.poll() is not None:
                print("\nFrontend closed. Shutting down system...")
                break
    except KeyboardInterrupt:
        print("\nForce stopping...")
        
    # Cleanup
    print("Terminating Backends...")
    model_a.terminate()
    model_c.terminate()
    db_service.terminate()
    sys.exit(0)
