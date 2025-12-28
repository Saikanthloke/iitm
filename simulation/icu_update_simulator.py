"""ICU bed status simulator"""

import csv
import random
from datetime import datetime, timedelta


class ICUUpdateSimulator:
    """Generate ICU status updates"""
    
    def __init__(self, csv_file: str = "./data/icu_status.csv"):
        self.csv_file = csv_file
        self.bed_ids = [f"ICU-{i:02d}" for i in range(1, 9)]
        self.statuses = ["occupied", "available", "maintenance"]
        self.severities = ["critical", "high", "medium", None]
        self.patient_id_counter = 5001
    
    def generate_update(self) -> dict:
        """Generate a random ICU status update"""
        
        bed = random.choice(self.bed_ids)
        status = random.choice(self.statuses)
        severity = random.choice(self.severities) if status == "occupied" else None
        patient_id = f"P{self.patient_id_counter}" if status == "occupied" else "N/A"
        
        if status == "occupied":
            self.patient_id_counter += 1
        
        return {
            "timestamp": datetime.now().isoformat() + "Z",
            "bed_id": bed,
            "status": status,
            "patient_id": patient_id,
            "severity": severity or "N/A",
            "notes": self._generate_note(status, severity)
        }
    
    @staticmethod
    def _generate_note(status: str, severity: str) -> str:
        """Generate realistic notes"""
        
        notes = {
            ("occupied", "critical"): "Intubated, continuous monitoring",
            ("occupied", "high"): "Post-op recovery, stable",
            ("occupied", "medium"): "Cardiac monitoring, stable vitals",
            ("available", None): "Cleaned and ready",
            ("maintenance", None): "Ventilator service scheduled"
        }
        
        return notes.get((status, severity), "Status update")
