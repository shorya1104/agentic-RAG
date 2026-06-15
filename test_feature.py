import sys
import os

# Ensure we can import from the app directory
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from graph.workflow import graph

def main():
    print("Test 1: Web search fallback workflow")
    state = {
        "query": "Who won the super bowl in 2024?",
        "thread_id": "test_fallback_1",
        "user_id": 1,
        "retry_count": 0
    }
    
    result = graph.invoke(state, config={"configurable": {"thread_id": "test_fallback_1"}})
    print("\n--- FINAL ANSWER ---")
    print(result.get("answer"))

if __name__ == "__main__":
    main()
