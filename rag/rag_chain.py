"""
RAG Chain - Retrieval-Augmented Generation for Hospital Operations
Combines vector search + LLM reasoning for intelligent recommendations
"""

from langchain_openai import ChatOpenAI
from langchain_classic.chains import RetrievalQA
from langchain_community.vectorstores import PathwayVectorClient
from langchain_core.prompts import PromptTemplate
from typing import Dict, List, Optional
import os
from dotenv import load_dotenv

from .retriever import HospitalRetriever
from .prompts import HOSPITAL_SYSTEM_PROMPT, QUERY_TEMPLATE

load_dotenv()


class RAGChain:
    """RAG chain for hospital operations queries"""
    
    def __init__(self,
                 vector_host: str = "localhost",
                 vector_port: int = 8765,
                 model: str = "gpt-4-turbo-preview",
                 temperature: float = 0.3):
        self.vector_host = vector_host
        self.vector_port = vector_port
        self.model = model
        self.temperature = temperature
        self.status_reason = "ok"
        self.retriever = HospitalRetriever(
            host=vector_host,
            port=vector_port,
            k=5
        )
        api_key = os.getenv("OPENAI_API_KEY")
        self.llm_available = True
        if not api_key:
            self.llm_available = False
            self.llm = None
            self.status_reason = "LLM API key missing"
        else:
            try:
                self.llm = ChatOpenAI(
                    model=model,
                    temperature=temperature,
                    api_key=api_key
                )
            except Exception as e:
                print(f"LLM init failed: {e}")
                self.llm_available = False
                self.llm = None
                self.status_reason = f"LLM init failed: {e}"
        self.prompt = PromptTemplate(
            input_variables=["context", "question"],
            template=QUERY_TEMPLATE
        )
        if self.retriever.connected and self.llm_available:
            try:
                self.qa = RetrievalQA.from_chain_type(
                    llm=self.llm,
                    retriever=self.retriever.retriever,
                    chain_type="stuff",
                    chain_type_kwargs={"prompt": self.prompt},
                    return_source_documents=True
                )
                print("RAG Chain initialized")
            except Exception as e:
                print(f"RAG init failed: {e}")
                self.qa = None
                self.status_reason = f"RAG init failed: {e}"
        else:
            self.qa = None
            if not self.retriever.connected:
                self.status_reason = "Vector store not connected"
                print("RAG disabled: vector store not connected")
            elif not self.llm_available:
                print("RAG disabled: LLM unavailable")
    
    def query(self, question: str) -> Dict:
        if not self.qa:
            return self._fallback_answer(self.status_reason or "RAG unavailable")
        try:
            print(f"\nQuerying: {question}")
            result = self.qa({"query": question})
            sources = []
            if result.get("source_documents"):
                sources = [
                    doc.page_content[:200] + "..."
                    for doc in result["source_documents"][:3]
                ]
            return {
                "answer": result.get("result", "No answer generated"),
                "sources": sources,
                "source_documents": result.get("source_documents", []),
                "success": True
            }
        except Exception as e:
            print(f"Query error: {e}")
            return self._fallback_answer(f"Error processing query: {str(e)}")
    
    def query_with_context(self, question: str, context: Dict) -> Dict:
        """
        Query with additional context
        
        Args:
            question: Hospital operations question
            context: Dictionary with hospital state context
            
        Returns:
            Dictionary with answer and sources
        """
        
        # Format context
        context_str = self._format_context(context)
        
        # Combine with question
        full_question = f"{context_str}\n\nQuestion: {question}"
        
        return self.query(full_question)
    
    @staticmethod
    def _format_context(context: Dict) -> str:
        parts = []
        if "icu_state" in context:
            parts.append(f"ICU State: {context['icu_state']}")
        if "er_state" in context:
            parts.append(f"ER State: {context['er_state']}")
        if "or_state" in context:
            parts.append(f"OR State: {context['or_state']}")
        if "staff_available" in context:
            parts.append(f"Staff Available: {context['staff_available']}")
        return "\n".join(parts)

    def _fallback_answer(self, reason: str) -> Dict:
        return {
            "answer": f"Fallback used: {reason}. Using rule-based decisions only.",
            "sources": [],
            "source_documents": [],
            "success": False
        }

def test_rag_chain():
    """Test RAG chain with example queries"""
    
    print("-" * 70)
    print("              Testing RAG Chain")
    print("-" * 70)
    
    rag = RAGChain()
    
    test_queries = [
        "What is the current ICU occupancy status?",
        "How many patients are waiting in the ER?",
        "What surgeries are scheduled today?",
    ]
    
    for query in test_queries:
        print(f"\n{'='*70}")
        print(f"? {query}")
        print(f"{'='*70}")
        
        result = rag.query(query)
        
        print(f"\nAnswer:")
        print(result["answer"])
        
        if result["sources"]:
            print(f"\nSources:")
            for source in result["sources"]:
                print(f"  * {source[:100]}...")


if __name__ == "__main__":
    test_rag_chain()

