from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy", "service": "voxagent-core"}


def test_list_voices():
    response = client.get("/api/agents/voices")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
    assert len(response.json()) > 0
