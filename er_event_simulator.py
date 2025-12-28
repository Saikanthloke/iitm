"""
Hospital Operations Event Simulator
Generates realistic hospital operational events for AegisCare Ops

Events include:
- ER arrivals (trauma, critical conditions)
- ICU capacity changes (admissions, discharges)
- Surgery delays and schedule conflicts
- Staff availability changes
- Emergency escalations
"""
import asyncio
import json
import random
from datetime import datetime
from typing import Dict, Any, AsyncIterator
import uuid


class HospitalEventSimulator:
    """
    Generate realistic hospital operational events for AegisCare Ops
    """
    
    def __init__(self, event_rate: float = 2.0):
        """
        Initialize hospital event simulator
        
        Args:
            event_rate: Events per second
        """
        self.event_rate = event_rate
        self.running = False
        
        # Hospital state tracking
        self.icu_beds_available = 8
        self.total_icu_beds = 12
        self.er_queue_length = random.randint(3, 12)
        self.surgeries_scheduled = 6
        self.staff_available = 18
        self.event_counter = 0
    
    def generate_er_arrival(self) -> Dict[str, Any]:
        """Generate ER arrival event"""
        severity_options = ["critical", "high", "moderate"]
        specialties = ["chest injury", "head trauma", "fracture", "cardiac arrest", "stroke"]
        
        severity = random.choice(severity_options)
        specialty = random.choice(specialties)
        self.er_queue_length += 1
        
        return {
            "event_id": str(uuid.uuid4()),
            "event_type": "er_arrival",
            "category": "emergency",
            "description": f"ER arrival: {severity} {specialty}",
            "severity": severity,
            "source": "emergency_department",
            "impact": "Requires immediate ICU assessment and bed reservation",
            "hospital_state": {
                "icu_beds_available": self.icu_beds_available,
                "total_icu_beds": self.total_icu_beds,
                "er_queue_length": self.er_queue_length,
                "surgeries_scheduled": self.surgeries_scheduled,
                "staff_available": self.staff_available
            },
            "timestamp": datetime.now().isoformat()
        }
    
    def generate_icu_capacity_change(self) -> Dict[str, Any]:
        """Generate ICU capacity change event"""
        actions = ["became_available", "occupied"]
        reasons = ["patient discharged", "patient transferred", "new admission", "surgery scheduled"]
        
        action = random.choice(actions)
        reason = random.choice(reasons)
        
        if action == "became_available" and self.icu_beds_available < self.total_icu_beds:
            self.icu_beds_available += 1
            severity = "info"
        else:
            if self.icu_beds_available > 0:
                self.icu_beds_available -= 1
            severity = "critical" if self.icu_beds_available < 2 else ("high" if self.icu_beds_available < 4 else "warning")
        
        return {
            "event_id": str(uuid.uuid4()),
            "event_type": "icu_capacity_change",
            "category": "capacity",
            "description": f"ICU bed {action}: {reason} ({self.icu_beds_available}/{self.total_icu_beds} available)",
            "severity": severity,
            "source": "icu",
            "impact": "Updates ICU availability and affects admission decisions",
            "hospital_state": {
                "icu_beds_available": self.icu_beds_available,
                "total_icu_beds": self.total_icu_beds,
                "er_queue_length": self.er_queue_length,
                "surgeries_scheduled": self.surgeries_scheduled,
                "staff_available": self.staff_available
            },
            "timestamp": datetime.now().isoformat()
        }
    
    def generate_surgery_delay(self) -> Dict[str, Any]:
        """Generate surgery delay event"""
        times = ["09:00", "11:00", "14:00", "16:00"]
        reasons = ["OR unavailable", "staff shortage", "equipment issue", "emergency priority"]
        
        time = random.choice(times)
        delay_mins = random.randint(15, 90)
        reason = random.choice(reasons)
        
        return {
            "event_id": str(uuid.uuid4()),
            "event_type": "surgery_delay",
            "category": "schedule",
            "description": f"Elective surgery at {time} delayed by {delay_mins} mins ({reason})",
            "severity": "high",
            "source": "operating_room",
            "impact": "Affects surgical schedule and staff allocation. May require rescheduling.",
            "hospital_state": {
                "icu_beds_available": self.icu_beds_available,
                "total_icu_beds": self.total_icu_beds,
                "er_queue_length": self.er_queue_length,
                "surgeries_scheduled": self.surgeries_scheduled,
                "staff_available": self.staff_available
            },
            "timestamp": datetime.now().isoformat()
        }
    
    def generate_staff_availability_change(self) -> Dict[str, Any]:
        """Generate staff availability change event"""
        actions = ["shift_change", "call_out"]
        counts = random.randint(1, 3)
        roles = ["ICU nurses", "surgeons", "anesthesiologists", "emergency doctors"]
        
        action = random.choice(actions)
        role = random.choice(roles)
        
        if action == "call_out":
            self.staff_available -= counts
            severity = "critical" if self.staff_available < 10 else ("high" if self.staff_available < 14 else "warning")
        else:
            self.staff_available += counts
            severity = "info"
        
        return {
            "event_id": str(uuid.uuid4()),
            "event_type": "staff_availability",
            "category": "staffing",
            "description": f"Staff update ({action}): {counts} {role} {'unavailable' if action == 'call_out' else 'available'} ({self.staff_available} total)",
            "severity": severity,
            "source": "hr",
            "impact": "Changes operational capacity. May require staff reallocation.",
            "hospital_state": {
                "icu_beds_available": self.icu_beds_available,
                "total_icu_beds": self.total_icu_beds,
                "er_queue_length": self.er_queue_length,
                "surgeries_scheduled": self.surgeries_scheduled,
                "staff_available": self.staff_available
            },
            "timestamp": datetime.now().isoformat()
        }
    
    def generate_emergency_escalation(self) -> Dict[str, Any]:
        """Generate emergency escalation event"""
        conditions = ["sepsis outbreak", "multi-trauma", "cardiac event", "respiratory failure"]
        resources = ["ICU bed", "surgical team", "blood products", "ventilator"]
        
        condition = random.choice(conditions)
        resource = random.choice(resources)
        
        return {
            "event_id": str(uuid.uuid4()),
            "event_type": "emergency_escalation",
            "category": "critical",
            "description": f"Emergency escalation: {condition} (requires {resource})",
            "severity": "critical",
            "source": "emergency_department",
            "impact": "Immediate resource allocation needed. May require suspending elective procedures.",
            "hospital_state": {
                "icu_beds_available": self.icu_beds_available,
                "total_icu_beds": self.total_icu_beds,
                "er_queue_length": self.er_queue_length,
                "surgeries_scheduled": self.surgeries_scheduled,
                "staff_available": self.staff_available
            },
            "timestamp": datetime.now().isoformat()
        }
    
    def generate_random_event(self) -> Dict[str, Any]:
        """Generate a random hospital operational event"""
        self.event_counter += 1
        
        event_generators = [
            self.generate_er_arrival,
            self.generate_icu_capacity_change,
            self.generate_surgery_delay,
            self.generate_staff_availability_change,
            self.generate_emergency_escalation
        ]
        
        # Weight emergency events more heavily
        weights = [25, 20, 20, 20, 15]
        generator = random.choices(event_generators, weights=weights)[0]
        return generator()
    
    async def event_stream(self) -> AsyncIterator[Dict[str, Any]]:
        """
        Async generator for hospital event stream
        
        Yields:
            Hospital event dictionaries
        """
        self.running = True
        interval = 1.0 / self.event_rate
        
        try:
            while self.running:
                event = self.generate_random_event()
                yield event
                await asyncio.sleep(interval)
        except asyncio.CancelledError:
            self.stop()
            raise
    
    async def generate_events_for_duration(
        self, 
        duration_seconds: int = 60,
        callback=None
    ):
        """
        Generate events for a specific duration
        
        Args:
            duration_seconds: How long to generate events for
            callback: Optional callback function to call with each event
        """
        import time
        start_time = time.time()
        
        async for event in self.event_stream():
            if callback:
                callback(event)
            
            if time.time() - start_time > duration_seconds:
                self.stop()
                break
    
    def stop(self):
        """Stop event generation"""
        self.running = False


async def main():
    """Run simulator"""
    print("-" * 70)
    print("        AegisCare Hospital Event Simulator")
    print("-" * 70)
    
    simulator = HospitalEventSimulator(event_rate=1.0)
    
    print("Starting event stream (Press Ctrl+C to stop)...")
    
    try:
        async for event in simulator.event_stream():
            print(f"[{event['timestamp'][-12:-3]}] {event['event_type'].upper()}: {event['description']}")
    except KeyboardInterrupt:
        print("\nSimulator stopped by user")


if __name__ == "__main__":
    asyncio.run(main())
