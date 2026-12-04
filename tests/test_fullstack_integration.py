import pytest
from fastapi.testclient import TestClient

# Import the actual FastAPI app from the project entrypoint
from main import app

# Import the Pydantic models used for request validation
from backend.schemas import ExpenseCreate

# ---------------------------------------------------------------------------
# Test client fixture – one per module, as required by the specification
# ---------------------------------------------------------------------------
@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c

# ---------------------------------------------------------------------------
# Helper – create a transaction and return the full response JSON
# ---------------------------------------------------------------------------

def _create_transaction(client, payload):
    response = client.post("/api/transactions", json=payload)
    assert response.status_code == 201, f"Expected 201, got {response.status_code}"
    return response.json()

# ---------------------------------------------------------------------------
# Test cases
# ---------------------------------------------------------------------------

def test_root_endpoint(client):
    """The root path should return either the frontend index.html or a JSON
    message when the frontend is not present.
    """
    response = client.get("/")
    assert response.status_code == 200
    # If the frontend is present we expect a file response – FastAPI will
    # return a 200 with a file.  If not, we get a JSON dict.
    assert response.headers.get("content-type", "").startswith("text/html") or response.json() == {"message": "API is running"}


def test_health_endpoints(client):
    """Verify the health check routes defined in the backend.
    """
    # /api/health – should return {"status": "healthy"}
    resp_api = client.get("/api/health")
    assert resp_api.status_code == 200
    assert resp_api.json() == {"status": "healthy"}

    # /health – the project also exposes a non‑prefixed health route.
    resp = client.get("/health")
    assert resp.status_code == 200
    # The exact payload is not specified in the snippet; we only check that
    # a status key exist
    assert "status" in resp.json()

# ---------------------------------------------------------------------------
# Transaction CRUD tests
# ---------------------------------------------------------------------------

def test_create_transaction(client):
    payload = {
        "title": "Salary",
        "amount": 5000.0,
        "category": "Income",
        "type": "Income",
        "date": "2024-01-01"
    }
    result = _create_transaction(client, payload)
    assert result["title"] == payload["title"]
    assert result["amount"] == payload["amount"]
    assert result["category"] == payload["category"]
    assert result["type"] == payload["type"]
    assert result["date"] == payload["date"]
    assert "id" in result


def test_read_transactions(client):
    # Ensure at least one transaction exists
    payload = {
        "title": "Groceries",
        "amount": 150.0,
        "category": "Expense",
        "type": "Expense",
        "date": "2024-01-02"
    }
    _create_transaction(client, payload)
    response = client.get("/api/transactions")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1


def test_delete_transaction(client):
    # Create a transaction to delete
    payload = {
        "title": "Test Delete",
        "amount": 100.0,
        "category": "Expense",
        "type": "Expense",
        "date": "2024-01-03"
    }
    created = _create_transaction(client, payload)
    transaction_id = created["id"]
    delete_resp = client.delete(f"/api/transactions/{transaction_id}")
    assert delete_resp.status_code == 204
    # Verify deletion
    get_resp = client.get("/api/transactions")
    ids = [t["id"] for t in get_resp.json()]
    assert transaction_id not in ids


def test_summary_endpoint(client):
    response = client.get("/api/summary")
    assert response.status_code == 200
    data = response.json()
    assert "total_income" in data
    assert "total_expense" in data
    assert "balance" in data
