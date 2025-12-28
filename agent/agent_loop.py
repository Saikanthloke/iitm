"""
Agent Loop - Main agentic reasoning loop
No training required - uses rule-based decision logic + RAG for context
"""

from typing import Dict, List
import pandas as pd
import os
import time
from dotenv import load_dotenv

from rag.rag_chain import RAGChain
from agent.decision_logic import DecisionLogic
from agent.explanations import Explanations
from aegis_pathway import HospitalStateFormatter

load_dotenv()


class AgentLoop:
    """Main hospital operations agent loop"""
    
    def __init__(self):
        """Initialize agent with RAG chain"""
        
        print("Initializing Hospital Operations Agent...\n")
        
        self.rag = RAGChain()
        self.decision_logic = DecisionLogic()
        self.explanations = Explanations()
        self.state_formatter = HospitalStateFormatter()
        self.allowed_actions = {
            "icu": [
                "SUSPEND_ELECTIVE_SURGERIES",
                "DISCHARGE_STABLE_PATIENTS",
                "MAINTAIN_CURRENT_OPERATIONS",
                "PREPARE_SURGE_PROTOCOLS"
            ],
            "er": [
                "CALL_ADDITIONAL_STAFF",
                "REALLOCATE_STAFF",
                "MAINTAIN_TRIAGE"
            ],
            "or": [
                "DEFER_ELECTIVE_SURGERIES",
                "EXTEND_OR_HOURS",
                "CONTINUE_SCHEDULE"
            ]
        }
        self.state_cache = None
        self.state_cache_time = 0
        print("Agent initialized\n")
    
    def load_hospital_state(self, force_refresh: bool = False, ttl_seconds: int = 2) -> Dict:
        state = {}
        now = time.time()
        if not force_refresh and self.state_cache and now - self.state_cache_time < ttl_seconds:
            return self.state_cache
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        data_dir = os.path.join(base_dir, "data")
        try:
            icu_path = os.path.join(data_dir, "icu_status.csv")
            if os.path.exists(icu_path):
                icu_df = pd.read_csv(icu_path)
                state["icu_data"] = icu_df.to_dict('records')
                state["icu_available"] = len(icu_df[icu_df["status"] == "available"])
                state["icu_occupied"] = len(icu_df[icu_df["status"] == "occupied"])
                state["icu_total"] = len(icu_df)
            er_path = os.path.join(data_dir, "er_events.csv")
            if os.path.exists(er_path):
                er_df = pd.read_csv(er_path)
                state["er_data"] = er_df.to_dict('records')
                state["er_queue_length"] = len(er_df)
                state["er_critical"] = len(er_df[er_df["severity"] == "critical"])
            or_path = os.path.join(data_dir, "or_schedule.csv")
            if os.path.exists(or_path):
                or_df = pd.read_csv(or_path)
                state["or_data"] = or_df.to_dict('records')
                state["or_in_progress"] = len(or_df[or_df["status"] == "in_progress"])
                state["or_delayed"] = len(or_df[or_df["status"] == "delayed"])
            staff_path = os.path.join(data_dir, "staff_status.csv")
            if os.path.exists(staff_path):
                staff_df = pd.read_csv(staff_path)
                state["staff_data"] = staff_df.to_dict('records')
                state["staff_available"] = len(staff_df[staff_df["status"] == "available"])
                state["staff_total"] = len(staff_df)
        except Exception as e:
            print(f"Error loading hospital state: {e}")
        self.state_cache = state
        self.state_cache_time = now
        return state
    
    def evaluate_constraints(self, state: Dict) -> Dict:
        decisions = {}
        if "icu_available" in state:
            decisions["icu"] = self.decision_logic.evaluate_icu_constraints(
                icu_beds_available=state.get("icu_available", 0),
                er_critical_count=state.get("er_critical", 0),
                surgeries_in_progress=state.get("or_in_progress", 0)
            )
        if "er_queue_length" in state:
            decisions["er"] = self.decision_logic.evaluate_er_queue(
                queue_length=state.get("er_queue_length", 0),
                wait_time_minutes=state.get("er_wait_time", 0),
                staff_available=state.get("staff_available", 0)
            )
        if "or_in_progress" in state:
            decisions["or"] = self.decision_logic.evaluate_or_schedule(
                surgeries_scheduled=len(state.get("or_data", [])),
                surgeries_delayed=state.get("or_delayed", 0),
                or_rooms_available=5 - state.get("or_in_progress", 0)
            )
        return decisions

    def _enforce_action(self, category: str, action: str) -> Dict:
        allowed = self.allowed_actions.get(category, [])
        safe_action = action if action in allowed else "CONSULT_OPERATIONS"
        alternatives = [a for a in allowed if a != safe_action]
        return {"action": safe_action, "alternatives": alternatives}
    
    def generate_recommendations(self, state: Dict, decisions: Dict) -> List[Dict]:
        recommendations = []
        icu_state = self.state_formatter.format_icu_state(state.get("icu_data", []))
        er_state = self.state_formatter.format_er_state(state.get("er_data", []))
        or_state = self.state_formatter.format_or_state(state.get("or_data", []))
        if "icu" in decisions:
            icu_decision = decisions["icu"]
            enforced = self._enforce_action("icu", icu_decision.get("action"))
            rag_result = self.rag.query_with_context(
                question=f"Given current ICU occupancy: {state.get('icu_occupied', 0)}/{state.get('icu_total', 12)}, " +
                        f"and {state.get('er_critical', 0)} critical ER patients, what should we do?",
                context={"icu_state": icu_state}
            )
            recommendation = {
                "type": "ICU Operations",
                "action": enforced["action"],
                "alternatives": enforced["alternatives"],
                "urgency": icu_decision.get("urgency"),
                "decision_reasoning": icu_decision.get("reasoning"),
                "rag_context": rag_result["answer"],
                "sources": rag_result["sources"]
            }
            recommendation["explanation"] = self.explanations.explain_icu_decision(
                icu_decision, 
                {
                    "available": state.get("icu_available", 0),
                    "total": state.get("icu_total", 12)
                }
            )
            recommendations.append(recommendation)
        if "er" in decisions:
            er_decision = decisions["er"]
            enforced = self._enforce_action("er", er_decision.get("action"))
            rag_result = self.rag.query_with_context(
                question=f"ER queue: {state.get('er_queue_length', 0)} patients, " +
                        f"Staff: {state.get('staff_available', 0)} available",
                context={"er_state": er_state}
            )
            recommendation = {
                "type": "ER Management",
                "action": enforced["action"],
                "alternatives": enforced["alternatives"],
                "urgency": er_decision.get("urgency"),
                "decision_reasoning": er_decision.get("reasoning"),
                "rag_context": rag_result["answer"],
                "sources": rag_result["sources"]
            }
            recommendation["explanation"] = self.explanations.explain_er_decision(
                er_decision,
                {
                    "queue_length": state.get("er_queue_length", 0),
                    "wait_time": state.get("er_wait_time", 0),
                    "staff_available": state.get("staff_available", 0)
                }
            )
            recommendations.append(recommendation)
        if "or" in decisions:
            or_decision = decisions["or"]
            enforced = self._enforce_action("or", or_decision.get("action"))
            rag_result = self.rag.query(
                f"OR Status: {state.get('or_in_progress', 0)} in progress, " +
                f"{state.get('or_delayed', 0)} delayed"
            )
            recommendation = {
                "type": "OR Scheduling",
                "action": enforced["action"],
                "alternatives": enforced["alternatives"],
                "urgency": or_decision.get("urgency"),
                "decision_reasoning": or_decision.get("reasoning"),
                "rag_context": rag_result["answer"],
                "sources": rag_result["sources"]
            }
            recommendation["explanation"] = self.explanations.explain_or_decision(
                or_decision,
                {
                    "delayed": state.get("or_delayed", 0)
                }
            )
            recommendations.append(recommendation)
        return recommendations
    
    def run_query(self, query: str) -> Dict:
        """Run a single hospital operations query"""
        
        print(f"\n{'='*70}")
        print(f"Query: {query}")
        print(f"{'='*70}\n")
        
        state = self.load_hospital_state(force_refresh=True)
        
        # Evaluate constraints
        decisions = self.evaluate_constraints(state)
        
        # Generate recommendations
        recommendations = self.generate_recommendations(state, decisions)
        
        # Compile response
        response = {
            "query": query,
            "hospital_state": state,
            "decisions": decisions,
            "recommendations": recommendations
        }
        
        return response
    
    def display_recommendation(self, recommendation: Dict):
        """Display recommendation in readable format"""
        
        print(f"\n{'-'*70}")
        print(f"REPORT: {recommendation['type'].upper()}")
        print(f"{'-'*70}")
        print(f"\nAction: {recommendation['action']}")
        print(f"Alternatives considered: {', '.join(recommendation.get('alternatives', [])) or 'None'}")
        print(f"Urgency: {recommendation['urgency'].upper()}")
        print(f"\nReasoning:\n{recommendation['decision_reasoning']}")
        print(f"\nDetailed Explanation:\n{recommendation['explanation']}")
        
        if recommendation.get('sources'):
            print(f"\nEvidence from RAG:")
            for i, source in enumerate(recommendation['sources'], 1):
                print(f"  {i}. {source}\n")


def main():
    """Main agent entry point"""
    
    print("-" * 70)
    print("        AegisCare Hospital Operations Agent")
    print("           Rule-Based Reasoning + RAG Context")
    print("-" * 70)
    
    agent = AgentLoop()
    
    # Example queries
    example_queries = [
        "Current hospital status - evaluate all constraints",
        "ICU at capacity with critical ER arrivals",
        "ER queue building with staff shortage",
    ]
    
    for query in example_queries:
        try:
            response = agent.run_query(query)
            
            # Display recommendations
            for rec in response.get("recommendations", []):
                agent.display_recommendation(rec)
        
        except KeyboardInterrupt:
            print("\n\nAgent stopped by user")
            break
        except Exception as e:
            print(f"Error processing query: {e}")


if __name__ == "__main__":
    main()

