import os
from rag.rag_chain import RAGChain
from agent.agent_loop import AgentLoop


def test_rag_chain_fallback_when_unavailable(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    rag = RAGChain()
    result = rag.query("test fallback")
    assert result["success"] is False
    assert "Fallback" in result["answer"]


def test_agent_enforces_operational_actions():
    agent = AgentLoop()
    enforced = agent._enforce_action("icu", "UNSUPPORTED_ACTION")
    assert enforced["action"] == "CONSULT_OPERATIONS"
    assert "SUSPEND_ELECTIVE_SURGERIES" in enforced["alternatives"]
