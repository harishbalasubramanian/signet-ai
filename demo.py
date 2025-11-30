import json
from signet import AgentState, StateMachineGuard

# 1. Define the User's Logic (e.g. A Refund Bot)
class RefundState(AgentState):
    # We leave 'data' generic for this demo, but you could add specific fields
    pass

# 2. Define the Rules
REFUND_GRAPH = {
    "START": ["ANALYZING"],
    "ANALYZING": ["REFUND_APPROVED", "REFUND_DENIED"],
    "REFUND_APPROVED": [],
    "REFUND_DENIED": []
}

def simulate_llm():
    print("🤖 Initializing Signet Guardrails...\n")
    guard = StateMachineGuard(RefundState, REFUND_GRAPH)

    # --- SCENARIO 1: The Good LLM ---
    print("--- 🟢 Attempt 1: Valid Transition ---")
    llm_output = json.dumps({
        "step_id": 1,
        "status": "START",
        "data": {"user_id": "123"}
    })
    try:
        state = guard.parse(llm_output)
        print(f"✅ State Accepted!")
        print(f"   Signature: {state.signature[:15]}...")
        print(f"   Status:    {state.status}")
    except Exception as e:
        print(f"❌ Failed: {e}")

    # --- SCENARIO 2: The Hallucinating LLM ---
    print("\n--- 🔴 Attempt 2: Illegal Graph Move (Hallucination) ---")
    # The LLM tries to skip 'ANALYZING' and go straight to 'APPROVED'
    bad_output = json.dumps({
        "step_id": 2,
        "status": "REFUND_APPROVED", 
        "data": {"amount": 5000}
    })
    try:
        guard.parse(bad_output)
        print("✅ State Accepted (This should not happen!)")
    except Exception as e:
        print(f"🛡️  BLOCKED BY SIGNET: {e}")

    # --- SCENARIO 3: The Broken LLM ---
    print("\n--- 🔴 Attempt 3: Broken JSON (Schema Error) ---")
    broken_output = "{ 'step_id': 3, status: 'oops' " # Invalid JSON
    try:
        guard.parse(broken_output)
    except Exception as e:
        print(f"🛡️  BLOCKED BY SIGNET: {e}")

if __name__ == "__main__":
    simulate_llm()