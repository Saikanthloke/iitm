# AegisCare Demo Script

## Quick Demo (5 minutes)

### Setup
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set API key (optional)
export OPENAI_API_KEY="sk-..."
```

### Run Demo
```bash
# Terminal 1: Start vector store
python -c "from pathway.realtime_index import RealtimeIndex; RealtimeIndex().start_server()"

# Terminal 2: Start dashboard
streamlit run ui/dashboard.py

# Terminal 3: Run demo scenarios
python demo_scenarios.py
```

### Demo Scenarios

#### Scenario 1: ICU Capacity Crisis
```
Input: "ICU full (12/12 beds), 4 critical ER arrivals incoming"
Expected Output:
- Action: SUSPEND_ELECTIVE_SURGERIES
- Urgency: CRITICAL
- Explanation: ICU at capacity, must free beds for emergencies
```

#### Scenario 2: ER Backlog
```
Input: "ER queue 12 patients, wait time 75 minutes, 10 staff available"
Expected Output:
- Action: CALL_ADDITIONAL_STAFF
- Urgency: HIGH
- Explanation: Activate surge staffing, target 8-10 additional staff
```

#### Scenario 3: OR Delays
```
Input: "2 surgeries delayed 45+ minutes, all OR rooms full"
Expected Output:
- Action: DEFER_ELECTIVE_SURGERIES
- Urgency: MEDIUM
- Explanation: Reschedule non-emergency procedures
```

#### Scenario 4: Normal Operations
```
Input: "ICU 6/12 beds, ER queue 3, no delays, adequate staff"
Expected Output:
- Action: MAINTAIN_CURRENT_OPERATIONS
- Urgency: NORMAL
- Explanation: Continue standard protocols
```

## Expected Results

✅ Agent responds with structured decisions
✅ Explanations are hospital-domain specific
✅ No ML training required (rule-based)
✅ Fast response times (<2 seconds)
✅ Evidence-based (pulls from similar past cases)

## Dashboard Features

1. **Real-Time Metrics**
   - ICU occupancy chart
   - ER queue timeline
   - OR schedule display

2. **RAG Assistant Tab**
   - Query interface
   - Response with source data
   - Explanation panel

3. **Decision History**
   - Past decisions logged
   - Outcome tracking (optional)
   - Trend analysis

## API Demo

```bash
# Query endpoint
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{
    "question": "ICU 2 beds available, 5 critical patients waiting"
  }'

# Response
{
  "answer": "Suspend elective surgeries immediately. Free ICU capacity...",
  "sources": ["similar_past_case_1", "similar_past_case_2"],
  "urgency": "critical"
}

# Status endpoint
curl http://localhost:8000/status
```

## Customization

### Change Decision Thresholds
Edit `agent/decision_logic.py`:
```python
if icu_beds_available == 0:  # Change threshold
    # Change action/urgency
```

### Add New Decision Rules
Add new method to `DecisionLogic` class:
```python
@staticmethod
def evaluate_staff_constraints(staff_available, demand) -> Dict:
    # Your logic here
```

### Modify Explanations
Edit `agent/explanations.py` to customize response text.

## Success Metrics

- ✅ Agent provides consistent decisions
- ✅ Decisions align with hospital safety rules
- ✅ Explanations are clear and actionable
- ✅ RAG adds context from past situations
- ✅ Response time <2 seconds
