"""State formatting and transformations (aegis_pathway copy)"""

class HospitalStateFormatter:
    """Format hospital state for RAG context"""
    
    @staticmethod
    def format_icu_state(icu_data: list) -> str:
        """Format ICU status"""
        total = len(icu_data)
        occupied = len([x for x in icu_data if x['status'] == 'occupied'])
        available = len([x for x in icu_data if x['status'] == 'available'])
        maintenance = len([x for x in icu_data if x['status'] == 'maintenance'])
        
        return f"""ICU Status:
- Total Beds: {total}
- Occupied: {occupied}
- Available: {available}
- Maintenance: {maintenance}
- Occupancy Rate: {occupied/total*100:.1f}%"""
    
    @staticmethod
    def format_er_state(er_data: list) -> str:
        """Format ER queue status"""
        total = len(er_data)
        critical = len([x for x in er_data if x.get('severity') == 'critical'])
        high = len([x for x in er_data if x.get('severity') == 'high'])
        normal = len([x for x in er_data if x.get('severity') == 'normal'])
        
        return f"""ER Queue:
- Total Waiting: {total}
- Critical: {critical}
- High: {high}
- Normal: {normal}"""
    
    @staticmethod
    def format_or_state(or_data: list) -> str:
        """Format OR schedule"""
        in_progress = len([x for x in or_data if x.get('status') == 'in_progress'])
        scheduled = len([x for x in or_data if x.get('status') == 'scheduled'])
        delayed = len([x for x in or_data if x.get('status') == 'delayed'])
        
        return f"""Operating Rooms:
- In Progress: {in_progress}
- Scheduled: {scheduled}
- Delayed: {delayed}"""
