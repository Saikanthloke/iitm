"""RAG prompt templates"""

HOSPITAL_SYSTEM_PROMPT = """You are an expert hospital operations coordinator with deep knowledge of:
- ICU resource management and bed allocation
- Emergency room triage and patient flow
- Operating room scheduling and delays
- Staff resource optimization
- Patient safety and medical ethics

Based on hospital data and current constraints, provide concise, actionable recommendations."""

QUERY_TEMPLATE = """Hospital Data Context:
{context}

Current Question:
{question}

Provide a clear recommendation addressing:
1. Immediate actions (next 30 minutes)
2. Short-term adjustments (next 2-4 hours)
3. Rationale based on hospital data

Keep response brief and actionable."""

ICU_CAPACITY_PROMPT = """Based on current ICU status:
{icu_state}

And these similar past situations:
{context}

What admission and resource decisions should we make?"""

ER_QUEUE_PROMPT = """Current ER situation:
{er_state}

Staff available: {staff}
Priority: {priority}

How should we manage patient flow and triage?"""

OR_SCHEDULING_PROMPT = """Current OR status:
{or_state}

Upcoming surgeries:
{surgeries}

Given delays and constraints, what adjustments needed?"""
