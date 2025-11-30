import json
from signet.middleware import SignetClient
from signet.protocol import StateMachineGuard, AgentState
from pydantic import Field
from typing import Dict

# --- 1. Define Rules ---
class TradeState(AgentState):
    data: Dict[str, int] = Field(..., description="Must be < 100")

GRAPH = {"START": ["OPEN"], "OPEN": []}

# --- 2. Corrected Mock Client ---
class MockOpenAI:
    def __init__(self):
        self.attempts = 0
        self.chat = self.Chat(self)

    def generate_response(self, **kwargs):
        self.attempts += 1
        print(f"   -> Mock LLM Call #{self.attempts} received...")
        
        # Decide what to return based on attempt number
        if self.attempts == 1:
            print("      [LLM says]: 'DONE' (Illegal Move)")
            response_text = json.dumps({"step_id": 1, "status": "DONE", "data": {"price": 50}})
        elif self.attempts == 2:
            print("      [LLM says]: Bad JSON")
            response_text = "{ 'bad': json "
        else:
            print("      [LLM says]: 'START' (Valid)")
            response_text = json.dumps({"step_id": 1, "status": "START", "data": {"price": 50}})

        # --- FIX: Create objects cleanly without nested classes ---
        class MockMessage:
            def __init__(self, text):
                self.content = text
                
        class MockChoice:
            def __init__(self, text):
                self.message = MockMessage(text)
                
        class MockResponse:
            def __init__(self, text):
                self.choices = [MockChoice(text)]
        
        return MockResponse(response_text)

    class Chat:
        def __init__(self, parent):
            self.parent = parent
            self.completions = self.Completions(parent)
        
        class Completions:
            def __init__(self, parent):
                self.parent = parent
            def create(self, **kwargs):
                return self.parent.generate_response(**kwargs)

# --- 3. Run Test ---
if __name__ == "__main__":
    print("🧪 Starting Middleware Test...")
    
    guard = StateMachineGuard(TradeState, GRAPH)
    mock_llm = MockOpenAI()
    client = SignetClient(mock_llm, guard)

    try:
        result = client.run(
            messages=[{"role": "user", "content": "Start"}],
            model="gpt-4o",
            max_retries=3
        )
        print("\n✅ SUCCESS! The middleware healed the errors.")
        print(f"Final Status: {result.status}")
        
    except Exception as e:
        print(f"\n❌ FAILED: {e}")