"""
Aegis copy of RealtimeIndex (mirrors original pathway implementation)
This module expects the external `pathway` package to be available for full
vector store functionality. It includes a fallback message when the
`pathway.xpacks` extension is not installed.
"""

import importlib
try:
    pw = importlib.import_module("pathway")
    # Ensure the 'xpacks' extension is present on the imported pathway module
    if not hasattr(pw, "xpacks"):
        raise ModuleNotFoundError("pathway.xpacks is not available on the imported 'pathway' module")
    from pathway.xpacks.llm.vector_store import VectorStoreServer
    from pathway.xpacks.llm import parsers
    _PATHWAY_XPACK_AVAILABLE = True
    _PATHWAY_IMPORT_ERROR = None
except Exception as _err:
    pw = None
    VectorStoreServer = None
    parsers = None
    _PATHWAY_XPACK_AVAILABLE = False
    _PATHWAY_IMPORT_ERROR = _err

from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import CharacterTextSplitter
import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()


class RealtimeIndex:
    """Real-time vector indexing for hospital data"""
    
    def __init__(self, data_path: str = "./data"):
        self.data_path = data_path
        
        # Initialize embeddings
        self.embeddings = OpenAIEmbeddings(
            model="text-embedding-3-small",
            api_key=os.getenv("OPENAI_API_KEY")
        )
        
        # Text splitter for chunking
        self.splitter = CharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50,
            separator="\n"
        )
    
    def start_server(self):
        """Start the Pathway vector store server"""
        
        if not _PATHWAY_XPACK_AVAILABLE:
            print("X Cannot start vector store because 'pathway.xpacks' is missing.")
            print("Possible fixes:")
            print("  1) Install the external Pathway package with the xpack for LLM/vector support:")
            print("       pip install 'pathway[xpack-llm]'\n")
            print("  2) Avoid name-shadowing the external package by renaming the project-local 'pathway' folder")
            print("     to something like 'aegis_pathway' and update internal imports accordingly.")
            print("     (This project includes an 'aegis_pathway' shim you can switch to.)\n")
            print(f"Underlying import error: {_PATHWAY_IMPORT_ERROR}\n")
            return
        
        print("Starting Realtime Index Server...")
        print(f"Monitoring directory: {self.data_path}")
        
        try:
            # Check if data path exists
            if not os.path.exists(self.data_path):
                print(f"Data path not found: {self.data_path}")
                return
            
            # Read CSV files as streams
            data = pw.io.fs.read(
                self.data_path,
                format="csv",
                mode="streaming"
            )
            
            # Transform to documents with formatted text
            documents = data.select(
                text=pw.apply(self._format_record, **data),
                source=pw.apply(self._get_source, **data),
                timestamp=data.get("timestamp", "")
            )
            
            # Create vector store server
            server = VectorStoreServer.from_langchain_components(
                documents,
                embedder=self.embeddings,
                splitter=self.splitter,
                parser=parsers.PlainTextParser()
            )
            
            print("Vector Store Ready on localhost:8765")
            print("Real-time indexing active...")
            print("Indexing hospital data streams...\n")
            
            server.run()
        
        except Exception as e:
            print(f"Error: {e}")
            print("Make sure Pathway is properly installed")
    
    @staticmethod
    def _format_record(**row) -> str:
        """Format CSV record for embedding"""
        parts = []
        for key, value in row.items():
            if value and key not in ["_metadata", "timestamp"]:
                parts.append(f"{key}: {value}")
        return " | ".join(parts) if parts else "Hospital data record"
    
    @staticmethod
    def _get_source(**row) -> str:
        """Determine data source from record"""
        if "bed_id" in row:
            return "ICU Status"
        elif "surgery_id" in row:
            return "OR Schedule"
        elif "staff_id" in row:
            return "Staff Status"
        elif "event_type" in row:
            return "ER Events"
        return "Hospital Data"


def main():
    """Main entry point"""
    
    print("-" * 70)
    print("        AegisCare - Realtime Vector Index Server")
    print("-" * 70)
    
    index = RealtimeIndex(data_path="./data")
    
    try:
        index.start_server()
    except KeyboardInterrupt:
        print("\n\nServer stopped by user")
    except Exception as e:
        print(f"Fatal error: {e}")


if __name__ == "__main__":
    main()
