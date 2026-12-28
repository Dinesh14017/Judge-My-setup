"""
Launch script for Judge My Setup.
Double-click this file to start both backend and frontend servers.
"""
import subprocess
import sys
import os
import time
import webbrowser

ROOT = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.join(ROOT, "backend")
FRONTEND_DIR = os.path.join(ROOT, "frontend")
VENV_PYTHON = os.path.join(ROOT, "venv", "Scripts", "python.exe")
VENV_UVICORN = os.path.join(ROOT, "venv", "Scripts", "uvicorn.exe")
NPM = "npm"

def main():
    print("=" * 50)
    print("🚀 Judge My Setup — Development Launcher")
    print("=" * 50)
    
    # Check venv exists
    if not os.path.exists(VENV_PYTHON):
        print(f"❌ Python venv not found at: {VENV_PYTHON}")
        print("   Run: python -m venv venv && venv\\Scripts\\pip install -r backend\\requirements.txt")
        input("Press Enter to exit...")
        return
    
    # Check node_modules exists
    node_modules = os.path.join(FRONTEND_DIR, "node_modules")
    if not os.path.isdir(node_modules):
        print(f"❌ node_modules not found. Run: cd frontend && npm install")
        input("Press Enter to exit...")
        return
    
    print()
    print("🔹 Starting Backend (FastAPI on port 8000)...")
    backend_proc = subprocess.Popen(
        [VENV_UVICORN, "main:app", "--reload", "--port", "8000"],
        cwd=BACKEND_DIR,
        creationflags=subprocess.CREATE_NEW_CONSOLE,
    )
    print(f"   Backend PID: {backend_proc.pid}")
    
    print("🔹 Starting Frontend (Next.js on port 3000)...")
    frontend_proc = subprocess.Popen(
        [NPM, "run", "dev"],
        cwd=FRONTEND_DIR,
        creationflags=subprocess.CREATE_NEW_CONSOLE,
        shell=True,
    )
    print(f"   Frontend PID: {frontend_proc.pid}")
    
    print()
    print("⏳ Waiting for servers to start...")
    time.sleep(6)
    
    print("🌐 Opening http://localhost:3000 in your browser...")
    webbrowser.open("http://localhost:3000")
    
    print()
    print("=" * 50)
    print("✅ Both servers are running in separate windows.")
    print("   Backend:  http://localhost:8000/docs")  
    print("   Frontend: http://localhost:3000")
    print()
    print("   Close this window anytime — servers will keep running.")
    print("   To stop them, close their terminal windows.")
    print("=" * 50)
    input("\nPress Enter to exit this launcher...")

if __name__ == "__main__":
    main()
