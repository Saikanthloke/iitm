"""Hospital data schema formatting (aegis_pathway copy)"""

def format_hospital_record(**row) -> str:
    """Format CSV record for embedding"""
    parts = []
    for key, value in row.items():
        if value and key != "_metadata":
            parts.append(f"{key}: {value}")
    return " | ".join(parts)


def format_er_event(timestamp, event_type, severity, patient_id, description, **kwargs) -> str:
    """Format ER event for indexing"""
    return f"[{timestamp}] {event_type.upper()} - Severity: {severity} - Patient: {patient_id} - {description}"


def format_icu_status(timestamp, bed_id, status, patient_id, severity, notes, **kwargs) -> str:
    """Format ICU status for indexing"""
    return f"[{timestamp}] ICU {bed_id}: {status} - Patient: {patient_id} - {severity} - {notes}"


def format_or_schedule(timestamp, surgery_id, patient_id, surgeon, procedure, status, **kwargs) -> str:
    """Format OR schedule for indexing"""
    return f"[{timestamp}] Surgery {surgery_id}: {procedure} by {surgeon} - Status: {status} - Patient: {patient_id}"
