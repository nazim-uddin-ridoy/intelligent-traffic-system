"""
Main Entrypoint for Intelligent Traffic Violation Detection System.
"""
import uvicorn
import os
import sys

# Ensure project root is in sys.path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
            sys.stderr.reconfigure(encoding="utf-8")
        except Exception:
            pass

    port = int(os.environ.get("PORT", "8000"))

    print("=" * 70)
    print("   INTELLIGENT TRAFFIC VIOLATION DETECTION & E-CHALLAN SYSTEM   ")
    print("=" * 70)
    print("[*] Initializing Vision Engine, BRTA Database & Portals...")
    print(f"[*] [ADMIN]    Authority Admin Portal:       http://0.0.0.0:{port}/admin")
    print(f"[*] [CITIZEN]  Citizen Public Portal:        http://0.0.0.0:{port}/citizen")
    print(f"[*] [DETECTOR] AI Video Upload Detector:     http://0.0.0.0:{port}/detector")
    print(f"[*] [API DOCS] Interactive Swagger UI:       http://0.0.0.0:{port}/docs")
    print("[*] Press Ctrl+C to stop.")
    print("=" * 70)

    uvicorn.run("backend.main:app", host="0.0.0.0", port=port, reload=False)
