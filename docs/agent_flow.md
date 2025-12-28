# AegisCare Agent Flow

## System Architecture

```
Hospital Real-Time Data (CSV/JSONL)
         ↓
Pathway Real-Time Indexing
         ↓
Vector Store (Semantic Search)
         ↓
RAG Chain (LangChain)
         ↓
Agent Decision Loop
    ├─ Constraint Evaluation
    ├─ Decision Logic
    └─ Explanation Generation
         ↓
Dashboard & API Output
```

## Decision Loop

### 1. Constraint Evaluation
- **ICU Capacity**: Available beds vs critical arrivals
- **ER Queue**: Waiting patients vs staff available
- **OR Schedule**: Surgeries in progress vs delays

### 2. Decision Logic
- Rule-based decisions (no ML/training)
- Threshold-based actions
- Hospital domain knowledge encoded

### 3. Explanation Generation
- Human-readable justifications
- Actionable next steps
- Evidence-based reasoning

## Supported Decisions

### ICU Operations
- `SUSPEND_ELECTIVE_SURGERIES` - Critical shortage
- `DISCHARGE_STABLE_PATIENTS` - Free capacity
- `MAINTAIN_CURRENT_OPERATIONS` - Adequate capacity
- `PREPARE_SURGE_PROTOCOLS` - Limited availability

### ER Management
- `CALL_ADDITIONAL_STAFF` - Backlog critical
- `REALLOCATE_STAFF` - Queue building
- `MAINTAIN_TRIAGE` - Manageable queue

### OR Scheduling
- `DEFER_ELECTIVE_SURGERIES` - Multiple delays
- `EXTEND_OR_HOURS` - Capacity full
- `CONTINUE_SCHEDULE` - On track

## Example Query Flow

1. **User Input**: "ICU at 10/12 beds, 5 ER critical patients arriving"
2. **Constraint Check**: ICU capacity = 2 beds, critical count = 5 → CRITICAL MISMATCH
3. **Decision Logic**: Trigger `SUSPEND_ELECTIVE_SURGERIES`
4. **Retrieval**: Find similar past high-pressure situations
5. **LLM Context**: Combine decision + similar cases for recommendation
6. **Explanation**: Generate human-readable action plan
7. **Output**: Actionable recommendation with reasoning
