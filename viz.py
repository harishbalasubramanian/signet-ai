import streamlit as st
import graphviz
import json
from signet import StateMachineGuard, AgentState
from pydantic import Field
from typing import Dict, Any

# --- 1. Define the Real Logic (The "Brain") ---
# We define the specific State and Graph for this specific app
class RefundState(AgentState):
    # We allow flexible data for the demo
    pass

REFUND_GRAPH = {
    "START": ["ANALYZING"],
    "ANALYZING": ["APPROVED", "DENIED"],
    "APPROVED": [], # Dead end (Terminal State)
    "DENIED": []    # Dead end (Terminal State)
}

# --- 2. Initialize the Guard (The "Referee") ---
if 'guard' not in st.session_state:
    # We persist the guard in session_state so it remembers history
    st.session_state.guard = StateMachineGuard(RefundState, REFUND_GRAPH)

st.set_page_config(page_title="Signet Debugger", layout="wide")
st.title("🔐 Signet State Visualizer (Enforced)")

# --- 3. Sidebar: Simulate the Agent ---
st.sidebar.header("Simulate Agent Move")

# Only show options that technically exist in the graph (or allow all to test errors)
status_input = st.sidebar.selectbox("Target Status", ["START", "ANALYZING", "APPROVED", "DENIED"])
data_input = st.sidebar.text_area("Data JSON", '{"amount": 50}')

if st.sidebar.button("Submit State"):
    try:
        # Construct the "Fake LLM Output"
        # We automatically increment step_id based on current history length
        current_step = len(st.session_state.guard.history) + 1
        
        fake_llm_json = json.dumps({
            "step_id": current_step,
            "status": status_input,
            "data": json.loads(data_input)
        })

        # --- THE MAGIC MOMENT ---
        # This calls your REAL library. 
        # If the move is illegal (Denied -> Approved), this will explode.
        st.session_state.guard.parse(fake_llm_json)
        
        st.success(f"State Accepted! (Step {current_step})")
        
    except Exception as e:
        st.error(f"⛔ BLOCKED: {e}")

# --- 4. Render the Graph ---
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("Live Graph")
    graph = graphviz.Digraph()
    
    # Get the current status from the REAL guard history
    current_status = "NONE"
    if st.session_state.guard.history:
        current_status = st.session_state.guard.history[-1].status

    for node, edges in REFUND_GRAPH.items():
        if node == current_status:
            graph.node(node, style='filled', fillcolor='#4CAF50', fontcolor='white')
        else:
            graph.node(node)
        for target in edges:
            graph.edge(node, target)

    st.graphviz_chart(graph)

with col2:
    st.subheader("Verified Ledger")
    # Display the History from the Guard
    if not st.session_state.guard.history:
        st.info("No states recorded yet.")
    
    # Show in reverse order (newest on top)
    for state in reversed(st.session_state.guard.history):
        st.code(f"Step {state.step_id}: {state.status}\nSignature: {state.signature[:10]}...")