"""Hospital operations decision logic"""

from typing import Dict, List


class DecisionLogic:
    """Hospital operations decision-making rules"""
    
    @staticmethod
    def evaluate_icu_constraints(icu_beds_available: int, 
                                 er_critical_count: int,
                                 surgeries_in_progress: int) -> Dict:
        """Evaluate ICU capacity constraints"""
        
        decisions = {
            "action": None,
            "urgency": "normal",
            "reasoning": ""
        }
        
        if icu_beds_available == 0:
            decisions["action"] = "SUSPEND_ELECTIVE_SURGERIES"
            decisions["urgency"] = "critical"
            decisions["reasoning"] = "ICU at full capacity. All available resources for emergencies."
        
        elif icu_beds_available <= 2 and er_critical_count >= 3:
            decisions["action"] = "DISCHARGE_STABLE_PATIENTS"
            decisions["urgency"] = "high"
            decisions["reasoning"] = f"Critical ER patients ({er_critical_count}) incoming. Free ICU beds."
        
        elif icu_beds_available >= 3:
            decisions["action"] = "MAINTAIN_CURRENT_OPERATIONS"
            decisions["urgency"] = "normal"
            decisions["reasoning"] = "ICU has adequate capacity."
        
        else:
            decisions["action"] = "PREPARE_SURGE_PROTOCOLS"
            decisions["urgency"] = "high"
            decisions["reasoning"] = "Limited ICU availability. Activate surge capacity planning."
        
        return decisions
    
    @staticmethod
    def evaluate_er_queue(queue_length: int, 
                         wait_time_minutes: int,
                         staff_available: int) -> Dict:
        """Evaluate ER queue management"""
        
        decisions = {
            "action": None,
            "urgency": "normal",
            "reasoning": ""
        }
        
        if queue_length > 10 or wait_time_minutes > 60:
            decisions["action"] = "CALL_ADDITIONAL_STAFF"
            decisions["urgency"] = "high"
            decisions["reasoning"] = f"ER backlog critical. Queue: {queue_length}, Wait: {wait_time_minutes}min"
        
        elif queue_length > 5 and staff_available < 15:
            decisions["action"] = "REALLOCATE_STAFF"
            decisions["urgency"] = "medium"
            decisions["reasoning"] = "ER needs support. Reassign non-critical staff."
        
        else:
            decisions["action"] = "MAINTAIN_TRIAGE"
            decisions["urgency"] = "normal"
            decisions["reasoning"] = "ER queue manageable."
        
        return decisions
    
    @staticmethod
    def evaluate_or_schedule(surgeries_scheduled: int,
                            surgeries_delayed: int,
                            or_rooms_available: int) -> Dict:
        """Evaluate OR scheduling constraints"""
        
        decisions = {
            "action": None,
            "urgency": "normal",
            "reasoning": ""
        }
        
        if surgeries_delayed >= 2:
            decisions["action"] = "DEFER_ELECTIVE_SURGERIES"
            decisions["urgency"] = "high"
            decisions["reasoning"] = f"Multiple surgeries delayed ({surgeries_delayed}). Clear OR backlog."
        
        elif or_rooms_available == 0 and surgeries_scheduled > 0:
            decisions["action"] = "EXTEND_OR_HOURS"
            decisions["urgency"] = "medium"
            decisions["reasoning"] = "OR fully booked. Consider extended hours."
        
        else:
            decisions["action"] = "CONTINUE_SCHEDULE"
            decisions["urgency"] = "normal"
            decisions["reasoning"] = "OR capacity adequate."
        
        return decisions
