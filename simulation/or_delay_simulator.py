"""OR schedule delay simulator"""

import random
from datetime import datetime, timedelta


class ORDelaySimulator:
    """Generate operating room scheduling events"""
    
    def __init__(self, csv_file: str = "./data/or_schedule.csv"):
        self.csv_file = csv_file
        self.or_ids = [f"OR-{i:03d}" for i in range(1, 6)]
        self.surgeons = ["Dr. Smith", "Dr. Johnson", "Dr. Williams", "Dr. Brown", "Dr. Davis"]
        self.procedures = [
            "Appendectomy", "Hernia repair", "Knee arthroscopy",
            "Cataract surgery", "ACL reconstruction", "Cholecystectomy"
        ]
        self.surgery_counter = 1001
    
    def generate_delay(self) -> dict:
        """Generate a surgery delay event"""
        
        return {
            "timestamp": datetime.now().isoformat() + "Z",
            "surgery_id": f"OR-{self.surgery_counter:03d}",
            "patient_id": f"P{random.randint(1000, 9999)}",
            "surgeon": random.choice(self.surgeons),
            "procedure": random.choice(self.procedures),
            "status": random.choice(["in_progress", "scheduled", "delayed"]),
            "duration_mins": random.randint(30, 180),
            "scheduled_time": (datetime.now() + timedelta(hours=random.randint(1, 8))).isoformat() + "Z"
        }
    
    def mark_delayed(self, surgery_id: str, reason: str) -> dict:
        """Mark a surgery as delayed"""
        
        return {
            "timestamp": datetime.now().isoformat() + "Z",
            "surgery_id": surgery_id,
            "status": "delayed",
            "reason": reason,
            "estimated_restart": (datetime.now() + timedelta(minutes=random.randint(15, 60))).isoformat() + "Z"
        }
