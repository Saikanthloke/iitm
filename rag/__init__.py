"""
RAG module - Retrieval-Augmented Generation for hospital operations
"""

from rag.rag_chain import RAGChain
from rag.retriever import HospitalRetriever
from rag.prompts import (
    HOSPITAL_SYSTEM_PROMPT,
    QUERY_TEMPLATE,
    ICU_CAPACITY_PROMPT,
    ER_QUEUE_PROMPT,
    OR_SCHEDULING_PROMPT
)

__all__ = [
    "RAGChain",
    "HospitalRetriever",
    "HOSPITAL_SYSTEM_PROMPT",
    "QUERY_TEMPLATE",
    "ICU_CAPACITY_PROMPT",
    "ER_QUEUE_PROMPT",
    "OR_SCHEDULING_PROMPT",
]
