import requests
import json

# Note: The API is prefixed with /api/v1 as per app/core/config.py
BASE_URL = "http://localhost:8000/api/v1"

payload = {
    "input": "Capital of India?",
    "actual_output": "Delhi",
    "retrieval_context": ["Capital is New Delhi"],
    "metrics": ["answer_relevancy", "faithfulness"],
    "thresholds": {"answer_relevancy": 0.7}
}

try:
    print(f"Sending request to {BASE_URL}/evaluate...")
    res = requests.post(f"{BASE_URL}/evaluate", json=payload)
    
    if res.status_code == 200:
        print("Success!")
        print(json.dumps(res.json(), indent=2))
    else:
        print(f"Error {res.status_code}: {res.text}")
except Exception as e:
    print(f"Request failed: {str(e)}")
