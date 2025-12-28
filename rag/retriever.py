"""Vector store retriever"""

from langchain_community.vectorstores import PathwayVectorClient
from typing import List, Dict


class HospitalRetriever:
    """Retrieve relevant hospital data from vector store"""
    
    def __init__(self, 
                 host: str = "localhost",
                 port: int = 8765,
                 k: int = 5):
        """
        Initialize retriever
        
        Args:
            host: Vector store host
            port: Vector store port
            k: Number of results to retrieve
        """
        self.host = host
        self.port = port
        self.k = k
        
        try:
            self.vectorstore = PathwayVectorClient(
                host=host,
                port=port
            )
            self.retriever = self.vectorstore.as_retriever(
                search_kwargs={"k": k}
            )
            self.connected = True
        except Exception as e:
            print(f"⚠️ Vector store connection failed: {e}")
            self.connected = False
            self.retriever = None
    
    def retrieve(self, query: str) -> List[Dict]:
        """
        Retrieve relevant documents
        
        Args:
            query: Search query
            
        Returns:
            List of retrieved documents
        """
        if not self.connected:
            return []
        
        try:
            results = self.retriever.get_relevant_documents(query)
            return [
                {
                    "content": doc.page_content,
                    "metadata": doc.metadata if hasattr(doc, 'metadata') else {}
                }
                for doc in results
            ]
        except Exception as e:
            print(f"Retrieval error: {e}")
            return []
