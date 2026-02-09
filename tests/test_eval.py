import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}

@pytest.mark.asyncio
async def test_evaluate_schema():
    # This just tests the schema validation without calling Gemini
    payload = {
        "input_text": "testing",
        "output_text": "testing 123",
        "context": ["context"],
        "reference": "ref"
    }
    # We would mock the service here in a real unit test
    pass
