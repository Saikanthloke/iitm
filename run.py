#!/usr/bin/env python3
"""
AegisCare - Quick Start Launcher
"""

import subprocess
import time
import sys
import os

def main():
    print("-" * 70)
    print("           AegisCare - Hospital Operations AI")
    print("-" * 70)
    
    print("Starting services...\n")
    
    processes = []
    
    # 1. Vector Store
    print("1. Starting Realtime Index (Vector Store)...")
    p1 = subprocess.Popen([sys.executable, "-m", "pathway.realtime_index"])
    processes.append(p1)
    time.sleep(3)
    
    # 2. Dashboard
    print("2. Starting Dashboard...")
    dashboard_path = os.path.join("ui", "dashboard.py")
    p2 = subprocess.Popen([
        sys.executable, "-m", "streamlit", "run", 
        dashboard_path, "--server.port", "8503"
    ])
    processes.append(p2)
    
    print("\n" + "="*70)
    print("All services running!")
    print("="*70)
    print("\nDashboard:     http://localhost:8503")
    print("Vector Store:  http://localhost:8765")
    print("\nGo to 'RAG Assistant' tab and start querying!\n")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n🛑 Shutting down...")
        for p in processes:
            p.terminate()
        print("✅ Done")
        sys.exit(0)


if __name__ == "__main__":
    main()
