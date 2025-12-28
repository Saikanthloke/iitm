"""
AegisCare Demo Script
Demonstration of hospital operations co-pilot in action
Run with: python demo.py
"""

from agent.agent_loop import AgentLoop
from datetime import datetime
import time


def print_header(title):
    """Print formatted header"""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70 + "\n")


def print_section(title):
    """Print formatted section"""
    print(f"\n{title}")
    print("-" * 70)


def demo_scenario_1():
    """Scenario 1: Normal Operations"""
    print_header("🏥 SCENARIO 1: NORMAL HOSPITAL OPERATIONS")
    print("""
    Status: Hospital operating normally
    - ICU: 8/12 beds occupied (66%)
    - ER: 3 patients waiting (low queue)
    - OR: 2 surgeries in progress
    - Staff: 15/18 available
    """)
    
    agent = AgentLoop()
    response = agent.run_query("Current hospital status - evaluate all constraints")
    
    print_section("🤖 AegisCare Analysis")
    for rec in response.get("recommendations", []):
        agent.display_recommendation(rec)
    
    print_section("✅ Expected Output")
    print("- ICU: MAINTAIN - Continue current operations")
    print("- ER: MAINTAIN_TRIAGE - Standard queue management")
    print("- OR: CONTINUE - No scheduling changes needed")


def demo_scenario_2():
    """Scenario 2: ICU Capacity Crisis"""
    print_header("🏥 SCENARIO 2: ICU AT CAPACITY WITH CRITICAL ER ARRIVALS")
    print("""
    Status: Crisis situation detected
    - ICU: 12/12 beds FULL (100%)
    - ER: 2 critical patients waiting
    - OR: 3 surgeries in progress (all elective)
    - Staff: 12/18 available
    """)
    
    agent = AgentLoop()
    response = agent.run_query("ICU at capacity with critical ER arrivals")
    
    print_section("🤖 AegisCare Analysis")
    for rec in response.get("recommendations", []):
        agent.display_recommendation(rec)
    
    print_section("✅ Expected Output")
    print("- ICU: SUSPEND_ELECTIVE - Hold non-emergency cases")
    print("- ER: CALL_STAFF - Bring in additional personnel")
    print("- OR: DEFER_ELECTIVE - Postpone scheduled surgeries")


def demo_scenario_3():
    """Scenario 3: ER Surge with Staff Shortage"""
    print_header("🏥 SCENARIO 3: ER SURGE WITH STAFF SHORTAGE")
    print("""
    Status: Emergency department overwhelmed
    - ICU: 10/12 beds occupied (83%)
    - ER: 7 patients waiting (3 critical)
    - OR: 2 surgeries in progress
    - Staff: 8/18 available (55% shortage)
    """)
    
    agent = AgentLoop()
    response = agent.run_query("ER queue building with staff shortage")
    
    print_section("🤖 AegisCare Analysis")
    for rec in response.get("recommendations", []):
        agent.display_recommendation(rec)
    
    print_section("✅ Expected Output")
    print("- ER: ACTIVATE_PROTOCOL - Full emergency response")
    print("- Staff: EMERGENCY_RECALL - Activate on-call staff")
    print("- OR: DEFER_ELECTIVE - Cancel non-critical surgeries")


def demo_scenario_4():
    """Scenario 4: Operating Room Scheduling Conflict"""
    print_header("🏥 SCENARIO 4: OR SCHEDULING CONFLICT")
    print("""
    Status: OR scheduling pressure
    - ICU: 9/12 beds occupied (75%)
    - ER: 2 patients waiting (1 critical - requires surgery)
    - OR: 5/5 rooms in use - ALL FULL
    - Staff: 16/18 available
    """)
    
    agent = AgentLoop()
    response = agent.run_query("What surgeries should we prioritize with 5 ORs full?")
    
    print_section("🤖 AegisCare Analysis")
    for rec in response.get("recommendations", []):
        agent.display_recommendation(rec)
    
    print_section("✅ Expected Output")
    print("- OR: PRIORITIZE_EMERGENCY - Fast-track critical case")
    print("- Decision: DEFER_ELECTIVE - Move 1-2 elective surgeries to next day")
    print("- Timeline: Emergency ready in 15 minutes (one OR clears)")


def demo_custom_queries():
    """Interactive custom queries"""
    print_header("💡 CUSTOM QUERY MODE")
    print("Ask any hospital operations question")
    print("(Type 'quit' to exit)\n")
    
    agent = AgentLoop()
    
    while True:
        query = input("🤔 Your query: ").strip()
        
        if query.lower() in ["quit", "exit", "q"]:
            print("\n✅ Demo complete!")
            break
        
        if not query:
            continue
        
        try:
            response = agent.run_query(query)
            
            print_section("🤖 AegisCare Response")
            for rec in response.get("recommendations", []):
                agent.display_recommendation(rec)
        
        except KeyboardInterrupt:
            print("\n\n🛑 Demo interrupted")
            break
        except Exception as e:
            print(f"❌ Error: {e}")


def main():
    """Run demo"""
    print("-" * 70)
    print("        AegisCare Hospital Operations Co-Pilot Demo")
    print("-" * 70)
    
    print("""
    Welcome to AegisCare Ops! This demo showcases hospital operations
    intelligence using rule-based decision logic + RAG context.
    
    NO TRAINING REQUIRED - Pure rule-based reasoning with:
    - Real-time CSV streaming (Pathway)
    - Semantic search (LangChain + embeddings)
    - Hospital constraint evaluation (Decision logic)
    - LLM-enhanced reasoning (OpenAI)
    - Explainable recommendations
    """)
    
    while True:
        print("\n" + "="*70)
        print("SELECT DEMO SCENARIO")
        print("="*70)
        print("""
    1. Normal Hospital Operations
    2. ICU at Capacity with Critical ER Arrivals
    3. ER Surge with Staff Shortage
    4. OR Scheduling Conflict
    5. Custom Queries (Interactive)
    6. Exit
        """)
        
        choice = input("Enter choice (1-6): ").strip()
        
        if choice == "1":
            demo_scenario_1()
        elif choice == "2":
            demo_scenario_2()
        elif choice == "3":
            demo_scenario_3()
        elif choice == "4":
            demo_scenario_4()
        elif choice == "5":
            demo_custom_queries()
        elif choice == "6":
            print("\nThanks for using AegisCare! Goodbye.\n")
            break
        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nDemo stopped by user")
    except EOFError:
        pass
    except Exception as e:
        print(f"Demo error: {e}")
        import traceback
        traceback.print_exc()
