#!/usr/bin/env python3
"""
AegisCare RAG System - Quick Start
Launches complete RAG pipeline with one command
"""

import subprocess
import time
import sys
import os
from pathlib import Path

def run_command(cmd, name, cwd=None):
    """Run command in background"""
    print(f"🚀 Starting {name}...")
    try:
        process = subprocess.Popen(
            cmd,
            shell=True,
            cwd=cwd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        print(f"✅ {name} started (PID: {process.pid})")
        return process
    except Exception as e:
        print(f"❌ Failed to start {name}: {e}")
        return None

def main():
    """Launch all services"""
    
    print("""
╔════════════════════════════════════════════════════════════════╗
║         🏥 AegisCare RAG System - Quick Start                  ║
╚════════════════════════════════════════════════════════════════╝
    """)
    
    # Get project root
    project_root = Path(__file__).parent
    backend_dir = project_root / "pathway-backend"
    
    print(f"📂 Project root: {project_root}")
    print(f"⚙️ Backend directory: {backend_dir}\n")
    
    # Check prerequisites
    print("🔍 Checking prerequisites...")
    
    try:
        import pathway
        print("✅ Pathway installed")
    except ImportError:
        print("❌ Pathway not installed. Run: pip install pathway[xpack-llm]")
        sys.exit(1)
    
    try:
        import langchain
        print("✅ LangChain installed")
    except ImportError:
        print("❌ LangChain not installed. Run: pip install langchain langchain-openai")
        sys.exit(1)
    
    try:
        import streamlit
        print("✅ Streamlit installed")
    except ImportError:
        print("❌ Streamlit not installed. Run: pip install streamlit")
        sys.exit(1)
    
    # Check API key
    if not os.getenv("OPENAI_API_KEY"):
        print("⚠️  WARNING: OPENAI_API_KEY not set. Using mock LLM.")
        print("   Set environment variable to use real LLM:")
        print("   export OPENAI_API_KEY='your-key-here'")
    else:
        print("✅ OPENAI_API_KEY configured")
    
    print("\n" + "="*70)
    print("🎬 Launching services...\n")
    
    processes = []
    
    # 1. Start Vector Store
    vector_store_cmd = f'{sys.executable} "{backend_dir}/realtime_rag_indexer.py"'
    vector_store = run_command(vector_store_cmd, "Pathway Vector Store")
    if vector_store:
        processes.append(("Vector Store", vector_store))
        time.sleep(3)
    
    # 2. Start Backend Simulator
    backend_cmd = f'{sys.executable} "{backend_dir}/run.py"'
    backend = run_command(backend_cmd, "Hospital Event Simulator", cwd=backend_dir)
    if backend:
        processes.append(("Backend", backend))
        time.sleep(2)
    
    # 3. Start Streamlit Dashboard
    streamlit_cmd = f'{sys.executable} -m streamlit run "{project_root}/streamlit-ui/aegiscare_app.py" --server.port 8503'
    streamlit_proc = run_command(streamlit_cmd, "Streamlit Dashboard", cwd=project_root)
    if streamlit_proc:
        processes.append(("Dashboard", streamlit_proc))
    
    print("\n" + "="*70)
    print("✨ ALL SERVICES RUNNING!\n")
    print("📊 Dashboard:        http://localhost:8503")
    print("🔗 Vector Store:     http://localhost:8765")
    print("📈 Backend Events:   Generating 2 events/sec\n")
    
    print("📋 Next steps:")
    print("  1. Open http://localhost:8503 in your browser")
    print("  2. Go to '🤖 RAG Assistant' tab")
    print("  3. Ask questions about hospital operations")
    print("  4. Watch RAG retrieve context from live events\n")
    
    print("⏸️  Press Ctrl+C to stop all services\n")
    
    try:
        # Wait for interruption
        while True:
            time.sleep(1)
    
    except KeyboardInterrupt:
        print("\n\n🛑 Shutting down services...")
        
        for name, process in processes:
            print(f"  Stopping {name}...", end="", flush=True)
            try:
                process.terminate()
                process.wait(timeout=5)
                print(" ✅")
            except subprocess.TimeoutExpired:
                process.kill()
                print(" (killed)")
        
        print("\n✅ All services stopped")
        sys.exit(0)

if __name__ == "__main__":
    main()
