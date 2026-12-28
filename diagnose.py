"""Diagnostic script - checks why servers won't start."""
import os
import sys
import subprocess
import traceback

ROOT = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(ROOT, "diagnostic_log.txt")

def log(msg):
    print(msg)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(msg + "\n")

def run():
    # Clear old log
    with open(LOG, "w", encoding="utf-8") as f:
        f.write("=== Judge My Setup Diagnostic ===\n\n")

    # 1. Check Python
    log(f"Python: {sys.executable}")
    log(f"Python version: {sys.version}")
    log(f"Working dir: {os.getcwd()}")
    log(f"Script dir: {ROOT}")
    log("")

    # 2. Check .env
    env_path = os.path.join(ROOT, ".env")
    log(f".env exists: {os.path.exists(env_path)}")
    if os.path.exists(env_path):
        with open(env_path, "r") as f:
            lines = f.readlines()
        log(f".env lines: {len(lines)}")
        for line in lines:
            key = line.split("=")[0].strip() if "=" in line else line.strip()
            log(f"  .env key: {key}")
    log("")

    # 3. Check venv
    venv_python = os.path.join(ROOT, "venv", "Scripts", "python.exe")
    venv_uvicorn = os.path.join(ROOT, "venv", "Scripts", "uvicorn.exe")
    log(f"venv python exists: {os.path.exists(venv_python)}")
    log(f"venv uvicorn exists: {os.path.exists(venv_uvicorn)}")
    log("")

    # 4. Check node/npm
    try:
        result = subprocess.run(["node", "--version"], capture_output=True, text=True, timeout=10)
        log(f"Node.js version: {result.stdout.strip()}")
    except Exception as e:
        log(f"Node.js: NOT FOUND - {e}")

    try:
        result = subprocess.run(["npm", "--version"], capture_output=True, text=True, timeout=10, shell=True)
        log(f"npm version: {result.stdout.strip()}")
    except Exception as e:
        log(f"npm: NOT FOUND - {e}")
    log("")

    # 5. Check frontend
    frontend_dir = os.path.join(ROOT, "frontend")
    node_modules = os.path.join(frontend_dir, "node_modules")
    log(f"frontend dir exists: {os.path.isdir(frontend_dir)}")
    log(f"node_modules exists: {os.path.isdir(node_modules)}")
    next_bin = os.path.join(node_modules, ".bin", "next.cmd")
    log(f"next.cmd exists: {os.path.exists(next_bin)}")
    log("")

    # 6. Try importing backend modules
    log("--- Backend import test ---")
    sys.path.insert(0, os.path.join(ROOT, "backend"))
    os.chdir(os.path.join(ROOT, "backend"))

    modules_to_test = [
        "pydantic",
        "pydantic_settings",
        "fastapi",
        "uvicorn",
        "supabase",
        "httpx",
        "PIL",
        "numpy",
    ]
    for mod in modules_to_test:
        try:
            __import__(mod)
            log(f"  import {mod}: OK")
        except ImportError as e:
            log(f"  import {mod}: FAILED - {e}")

    log("")

    # 7. Try importing app modules
    app_modules = [
        "core.config",
        "utils.logger",
        "utils.auth_utils",
        "utils.image_utils",
        "models.user",
        "models.setup",
        "models.rating",
        "models.ar",
        "models.inspiration",
        "services.scoring_engine",
        "services.yolo_service",
        "services.suggestion_service",
        "services.gallery_service",
        "services.inspiration_service",
        "api.auth",
        "api.upload",
        "api.analysis",
        "api.gallery",
        "api.inspiration",
        "api.ar",
    ]
    for mod in app_modules:
        try:
            __import__(mod)
            log(f"  import {mod}: OK")
        except Exception as e:
            log(f"  import {mod}: FAILED - {e}")
            log(f"    traceback: {traceback.format_exc().splitlines()[-1]}")

    log("")

    # 8. Try creating the FastAPI app
    log("--- FastAPI app creation test ---")
    try:
        from main import create_app
        app = create_app()
        log(f"  FastAPI app created: OK (routes: {len(app.routes)})")
    except Exception as e:
        log(f"  FastAPI app creation: FAILED - {e}")
        log(f"    {traceback.format_exc()}")

    log("")

    # 9. Try starting uvicorn briefly 
    log("--- Uvicorn quick test (port 8000) ---")
    try:
        proc = subprocess.Popen(
            [venv_uvicorn, "main:app", "--port", "8000"],
            cwd=os.path.join(ROOT, "backend"),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        import time
        time.sleep(4)
        if proc.poll() is None:
            log("  Uvicorn started successfully! (still running)")
            proc.terminate()
            proc.wait(timeout=5)
            log("  Uvicorn stopped.")
        else:
            stdout, stderr = proc.communicate()
            log(f"  Uvicorn CRASHED (exit code {proc.returncode})")
            log(f"  stdout: {stdout[:500]}")
            log(f"  stderr: {stderr[:500]}")
    except Exception as e:
        log(f"  Uvicorn test failed: {e}")

    log("")

    # 10. Try npm run dev briefly
    log("--- Next.js quick test (port 3000) ---")
    try:
        proc = subprocess.Popen(
            ["npm", "run", "dev"],
            cwd=frontend_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            shell=True,
        )
        import time
        time.sleep(6)
        if proc.poll() is None:
            log("  Next.js started successfully! (still running)")
            proc.terminate()
            proc.wait(timeout=5)
            log("  Next.js stopped.")
        else:
            stdout, stderr = proc.communicate()
            log(f"  Next.js CRASHED (exit code {proc.returncode})")
            log(f"  stdout: {stdout[:500]}")
            log(f"  stderr: {stderr[:500]}")
    except Exception as e:
        log(f"  Next.js test failed: {e}")

    log("")
    log("=== Diagnostic complete ===")
    log(f"Log saved to: {LOG}")

if __name__ == "__main__":
    run()
    input("\nDiagnostic complete. Press Enter to close...")
