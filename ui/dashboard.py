"""
AegisCare Ops Dashboard
Real-time Hospital Operations Co-Pilot
Powered by Pathway + LangChain + LLM (No Training Needed)
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import os
import sys

# Add parent to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from agent.agent_loop import AgentLoop
except ImportError:
    AgentLoop = None


# Page config
st.set_page_config(
    page_title="AegisCare Ops",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main { background-color: #0f1621; }
    h1, h2, h3 { color: #00d4ff; }
    .critical-box { background-color: #8b0000; color: white; padding: 1rem; border-radius: 8px; }
    .warning-box { background-color: #ff6b00; color: white; padding: 1rem; border-radius: 8px; }
    .info-box { background-color: #1a2235; padding: 1rem; border-radius: 8px; border: 1px solid #00d4ff; }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "agent" not in st.session_state:
    st.session_state.agent = None
if "last_response" not in st.session_state:
    st.session_state.last_response = None
if "query_history" not in st.session_state:
    st.session_state.query_history = []

# Sidebar
st.sidebar.title("⚙️ AegisCare Ops")
st.sidebar.markdown("Hospital Operations Co-Pilot")

# Initialize agent
if st.sidebar.button("🚀 Initialize Agent", use_container_width=True):
    if AgentLoop:
        with st.spinner("Initializing hospital operations agent..."):
            try:
                st.session_state.agent = AgentLoop()
                st.sidebar.success("✅ Agent initialized!")
            except Exception as e:
                st.sidebar.error(f"Error: {e}")
    else:
        st.sidebar.error("AgentLoop not available")

agent_status = "✅ Ready" if st.session_state.agent else "⏸️ Not Initialized"
st.sidebar.metric("Agent Status", agent_status)

# Main title
st.title("🏥 AegisCare Hospital Operations Co-Pilot")
st.markdown("**Real-time hospital operations intelligence • Rule-based reasoning • RAG-enhanced context**")

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(["📊 Dashboard", "🔍 Query Assistant", "📈 Metrics", "ℹ️ About"])

# Tab 1: Dashboard
with tab1:
    st.subheader("Hospital Operations Status")
    
    if st.session_state.agent:
        state = st.session_state.agent.load_hospital_state()
        decisions = st.session_state.agent.evaluate_constraints(state)
        col1, col2, col3, col4, col5 = st.columns(5)
        with col1:
            icu_occupied = state.get("icu_occupied", 0)
            icu_total = state.get("icu_total", 12)
            icu_pct = (icu_occupied / icu_total * 100) if icu_total > 0 else 0
            st.metric(
                "🛏️ ICU Capacity",
                f"{int(icu_pct)}%",
                f"{icu_occupied}/{icu_total} beds"
            )
        with col2:
            er_queue = state.get("er_queue_length", 0)
            st.metric(
                "🚑 ER Queue",
                er_queue,
                "patients"
            )
        with col3:
            er_critical = state.get("er_critical", 0)
            st.metric(
                "🚨 Critical ER",
                er_critical,
                "critical cases"
            )
        with col4:
            or_in_progress = state.get("or_in_progress", 0)
            st.metric(
                "⚕️ Surgeries",
                or_in_progress,
                "in progress"
            )
        with col5:
            staff_available = state.get("staff_available", 0)
            st.metric(
                "👥 Staff Available",
                staff_available,
                "personnel"
            )
        st.markdown("---")
        st.subheader("Operational Constraints")
        constraint_cols = st.columns(3)
        with constraint_cols[0]:
            icu_decision = decisions.get("icu", {})
            st.metric("ICU Action", icu_decision.get("action", "N/A"), icu_decision.get("urgency", ""))
            st.caption(icu_decision.get("reasoning", ""))
        with constraint_cols[1]:
            er_decision = decisions.get("er", {})
            st.metric("ER Action", er_decision.get("action", "N/A"), er_decision.get("urgency", ""))
            st.caption(er_decision.get("reasoning", ""))
        with constraint_cols[2]:
            or_decision = decisions.get("or", {})
            st.metric("OR Action", or_decision.get("action", "N/A"), or_decision.get("urgency", ""))
            st.caption(or_decision.get("reasoning", ""))
        st.markdown("---")
        col1, col2 = st.columns(2)
        with col1:
            fig = go.Figure(data=[go.Indicator(
                mode = "gauge+number+delta",
                value = icu_pct,
                domain = {'x': [0, 1], 'y': [0, 1]},
                title = {'text': "ICU Occupancy"},
                delta = {'reference': 80},
                gauge = {'axis': {'range': [None, 100]},
                        'bar': {'color': "darkblue"},
                        'steps' : [
                            {'range': [0, 60], 'color': "lightgreen"},
                            {'range': [60, 80], 'color': "lightyellow"},
                            {'range': [80, 100], 'color': "lightcoral"}],
                        'threshold' : {'line': {'color': "red", 'width': 4},
                                      'thickness': 0.75,
                                      'value': 90}}
            )])
            fig.update_layout(height=350)
            st.plotly_chart(fig, use_container_width=True)
        with col2:
            if state.get("er_data"):
                er_df = pd.DataFrame(state["er_data"])
                if "severity" in er_df.columns:
                    severity_counts = er_df["severity"].value_counts()
                    fig = px.bar(
                        x=severity_counts.index,
                        y=severity_counts.values,
                        labels={"x": "Severity", "y": "Count"},
                        title="ER Queue by Severity",
                        color=severity_counts.index,
                        color_discrete_map={"critical": "#ff0000", "high": "#ff6b00", "moderate": "#ffdd00", "low": "#00dd00"}
                    )
                    st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No ER data available")
    
    else:
        st.warning("⚠️ Please initialize the agent first")


# Tab 2: Query Assistant
with tab2:
    st.subheader("🤖 Hospital Operations Assistant")
    st.markdown("Ask about hospital operations - the agent uses rule-based reasoning + RAG context")
    
    if st.session_state.agent:
        col1, col2 = st.columns([3, 1])
        
        with col1:
            query = st.text_input(
                "Query:",
                placeholder="e.g., 'Current hospital status - evaluate all constraints'"
            )
        
        with col2:
            search = st.button("🔍 Analyze", use_container_width=True)
        
        # Quick templates
        st.markdown("**Quick Queries:**")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📋 Hospital Status"):
                query = "Current hospital status - evaluate all constraints"
                search = True
        
        with col2:
            if st.button("🚨 Crisis Mode"):
                query = "ICU at capacity with critical ER arrivals"
                search = True
        
        with col3:
            if st.button("👥 Staff Shortage"):
                query = "ER queue building with staff shortage"
                search = True
        
        # Process query
        if search and query:
            with st.spinner("🤔 Analyzing hospital operations..."):
                try:
                    response = st.session_state.agent.run_query(query)
                    st.session_state.last_response = response
                    st.session_state.query_history.append({
                        "query": query,
                        "timestamp": datetime.now().isoformat(),
                        "recommendations_count": len(response.get("recommendations", []))
                    })
                    
                    st.success("✅ Analysis complete")
                    
                    # Display hospital state
                    st.subheader("📊 Hospital State")
                    state = response.get("hospital_state", {})
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("ICU Available", state.get("icu_available", 0))
                    with col2:
                        st.metric("ER Queue", state.get("er_queue_length", 0))
                    with col3:
                        st.metric("Staff Available", state.get("staff_available", 0))
                    
                    # Display recommendations
                    st.subheader("💡 AegisCare Recommendations")
                    
                    for rec in response.get("recommendations", []):
                        with st.expander(f"📋 {rec['type']} - {rec['action']}"):
                            col1, col2 = st.columns([2, 1])
                            with col1:
                                st.write("**Action:**")
                                st.write(f"**{rec['action']}**")
                                st.write("**Alternatives considered:**")
                                st.write(", ".join(rec.get('alternatives', [])) or "None")
                                st.write("**Reasoning:**")
                                st.write(rec.get('decision_reasoning', 'N/A'))
                                st.write("**Detailed Explanation:**")
                                st.write(rec.get('explanation', 'N/A'))
                            with col2:
                                st.write("**Urgency:**")
                                urgency = rec.get('urgency', 'unknown').upper()
                                if urgency == 'CRITICAL':
                                    st.error(f"🔴 {urgency}")
                                elif urgency == 'HIGH':
                                    st.warning(f"🟠 {urgency}")
                                else:
                                    st.info(f"🟡 {urgency}")
                                if rec.get('sources'):
                                    st.write("**Evidence:**")
                                    for source in rec['sources'][:2]:
                                        st.caption(f"📚 {source}")
                
                except Exception as e:
                    st.error(f"Error: {e}")
                    import traceback
                    st.code(traceback.format_exc())
        
        # Query history
        if st.session_state.query_history:
            st.markdown("---")
            st.subheader("📋 Query History")
            hist_df = pd.DataFrame(st.session_state.query_history[-10:])
            st.dataframe(hist_df, use_container_width=True)
    
    else:
        st.warning("⚠️ Please initialize the agent first")


# Tab 3: Metrics
with tab3:
    st.subheader("📈 Hospital Operations Metrics")
    
    if st.session_state.agent:
        state = st.session_state.agent.load_hospital_state()
        
        # ICU Metrics
        st.markdown("### 🛏️ ICU Metrics")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            icu_total = state.get("icu_total", 12)
            icu_occupied = state.get("icu_occupied", 0)
            st.metric("Total Beds", icu_total)
        
        with col2:
            st.metric("Occupied Beds", icu_occupied)
        
        with col3:
            st.metric("Available Beds", state.get("icu_available", 0))
        
        # ER Metrics
        st.markdown("### 🚑 ER Metrics")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Queue Length", state.get("er_queue_length", 0))
        
        with col2:
            st.metric("Critical Cases", state.get("er_critical", 0))
        
        with col3:
            st.metric("Avg Wait Time", "-- mins")
        
        # OR Metrics
        st.markdown("### ⚕️ OR Metrics")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("In Progress", state.get("or_in_progress", 0))
        
        with col2:
            st.metric("Delayed", state.get("or_delayed", 0))
        
        with col3:
            st.metric("Total Scheduled", len(state.get("or_data", [])))
        
        # Staff Metrics
        st.markdown("### 👥 Staff Metrics")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Staff", state.get("staff_total", 0))
        
        with col2:
            st.metric("Available", state.get("staff_available", 0))
        
        with col3:
            utilization = (1 - state.get("staff_available", 0) / max(state.get("staff_total", 1), 1)) * 100
            st.metric("Utilization", f"{utilization:.0f}%")
    
    else:
        st.warning("⚠️ Please initialize the agent first")


# Tab 4: About
with tab4:
    st.subheader("About AegisCare Ops")
    
    st.markdown("""
    ### 🏥 Hospital Operations Co-Pilot
    
    **AegisCare Ops** is an intelligent hospital operations system that uses:
    
    - **🔄 Pathway**: Real-time CSV data streaming and vector indexing
    - **🤖 LangChain**: RAG (Retrieval-Augmented Generation) for context
    - **🧠 LLM**: OpenAI GPT-4 for intelligent reasoning
    - **📋 Rule-Based Logic**: Hospital constraint evaluation
    - **📊 Real-time Dashboards**: Live hospital metrics visualization
    
    ### ✨ Key Features
    
    ✅ **No Training Required** - Uses rule-based decision logic  
    ✅ **Real-time Analysis** - Streams CSV data continuously  
    ✅ **RAG Context** - Retrieves relevant historical cases  
    ✅ **Explainable Decisions** - Clear reasoning for all recommendations  
    ✅ **Hospital Domain** - ICU capacity, ER queue, OR scheduling, staff allocation  
    
    ### 🎯 Decision Types
    
    **ICU Operations**
    - Constraint: Cannot exceed bed capacity
    - Decision: SUSPEND_ELECTIVE → MAINTAIN → ALLOW_TRANSFERS
    
    **ER Management**
    - Constraint: Must handle emergencies immediately
    - Decision: CALL_STAFF → MAINTAIN_TRIAGE → ACTIVATE_PROTOCOL
    
    **OR Scheduling**
    - Constraint: Elective surgeries can be rescheduled
    - Decision: DEFER_ELECTIVE → CONTINUE → EXPEDITE_EMERGENCIES
    
    ### 📊 Data Sources
    
    - `data/icu_status.csv` - ICU bed availability and status
    - `data/er_events.csv` - Emergency room arrivals and severity
    - `data/or_schedule.csv` - Operating room schedules
    - `data/staff_status.csv` - Staff availability and location
    
    ### 🚀 Getting Started
    
    1. Click "Initialize Agent" in the sidebar
    2. Ask a query about hospital operations
    3. View real-time recommendations and reasoning
    4. Check the Dashboard tab for live metrics
    
    ### 💡 Example Queries
    
    - "Current hospital status - evaluate all constraints"
    - "ICU at capacity with critical ER arrivals"
    - "ER queue building with staff shortage"
    - "What surgeries should we prioritize?"
    
    ---
    
    **Built with ❤️ using Pathway + LangChain + OpenAI**
    """)


# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: #666; font-size: 12px;'>
        🏥 AegisCare Ops - Hospital Operations Co-Pilot<br/>
        Real-time streaming • Rule-based reasoning • RAG-enhanced intelligence<br/>
        <small>© 2024 - No ML training required</small>
    </div>
    """,
    unsafe_allow_html=True
)
