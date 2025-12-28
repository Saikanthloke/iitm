"""Explanation generation for agent decisions"""

from typing import Dict


class Explanations:
    """Generate human-readable explanations for agent decisions"""
    
    @staticmethod
    def explain_icu_decision(decision: Dict, icu_state: Dict) -> str:
        """Explain ICU capacity decision"""
        
        action = decision.get("action", "")
        
        explanations = {
            "SUSPEND_ELECTIVE_SURGERIES": f"""
ICU CAPACITY CRITICAL
- Current beds available: {icu_state.get('available', 0)}/{icu_state.get('total', 12)}
- Action: Suspend all non-emergency surgeries immediately
- Reason: Preserve ICU capacity for emergency/critical patients
- Duration: Until occupancy drops below 80%
            """,
            
            "DISCHARGE_STABLE_PATIENTS": f"""
DISCHARGE STABLE PATIENTS
- Critical ER arrivals expected
- Action: Identify stable patients for discharge or step-down
- Target: Free 1-2 ICU beds
- Timeline: Within 2 hours
            """,
            
            "MAINTAIN_CURRENT_OPERATIONS": f"""
ICU CAPACITY NORMAL
- Available beds: {icu_state.get('available', 0)}/{icu_state.get('total', 12)}
- Continue scheduled operations
- Monitor admissions closely
            """,
            
            "PREPARE_SURGE_PROTOCOLS": f"""
ACTIVATE SURGE PLANNING
- Limited ICU capacity available
- Alert: May need surge beds if admissions increase
- Action: Prepare discharge plans for stable patients
- Have backup ICU protocols ready
            """
        }
        
        return explanations.get(action, "Decision explanation not available")
    
    @staticmethod
    def explain_er_decision(decision: Dict, er_state: Dict) -> str:
        """Explain ER management decision"""
        
        action = decision.get("action", "")
        
        explanations = {
            "CALL_ADDITIONAL_STAFF": f"""
ER BACKLOG CRITICAL - ACTIVATE SURGE STAFFING
- Waiting patients: {er_state.get('queue_length', 0)}
- Average wait: {er_state.get('wait_time', 0)} minutes
- Action: Immediately call additional:
  * 2-3 additional nurses
  * 1 additional physician
  * Ancillary staff as needed
- Expected impact: Reduce wait time by 40-50%
            """,
            
            "REALLOCATE_STAFF": f"""
ER SUPPORT NEEDED
- Queue: {er_state.get('queue_length', 0)} patients
- Available staff: {er_state.get('staff_available', 0)}
- Action: Reassign staff from:
  * Non-critical hospital departments
  * Hold non-urgent consultations
  * Defer routine paperwork
- Impact: Boost ER capacity immediately
            """,
            
            "MAINTAIN_TRIAGE": f"""
ER QUEUE MANAGEABLE
- Current wait acceptable
- Continue normal triage protocols
- Monitor for escalation
            """
        }
        
        return explanations.get(action, "ER decision explanation not available")
    
    @staticmethod
    def explain_or_decision(decision: Dict, or_state: Dict) -> str:
        """Explain OR scheduling decision"""
        
        action = decision.get("action", "")
        
        explanations = {
            "DEFER_ELECTIVE_SURGERIES": f"""
OR SCHEDULE ADJUSTMENT
- Delayed surgeries: {or_state.get('delayed', 0)}
- Action: Defer elective procedures to:
  * Tomorrow/next week (non-urgent cases)
  * Monday (if Friday/weekend)
- Priority: Emergency cases only this shift
- Clear backlog before resuming schedule
            """,
            
            "EXTEND_OR_HOURS": f"""
OR CAPACITY OPTIMIZATION
- All OR rooms booked
- Action: Evaluate extended OR hours:
  * Stay current on schedule
  * Add evening/weekend shift if possible
  * Pre-schedule for next available slot
            """,
            
            "CONTINUE_SCHEDULE": f"""
OR OPERATIONS NORMAL
- Schedule on track
- Continue as planned
- Monitor for delays
            """
        }
        
        return explanations.get(action, "OR decision explanation not available")
