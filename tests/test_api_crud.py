import pytest
from fastapi.testclient import TestClient
from api import app
from database import run_query

client = TestClient(app)

@pytest.fixture(autouse=True, scope="module")
def setup_db():
    # Ensure tables exist by running the ETL once
    client.get("/run-etl")
    yield


def test_get_orders():
    response = client.get("/orders")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_create_order_valid():
    new_order = {
        "order_id": 9999,
        "order_date": "2024-05-01",
        "store_id": 505,
        "product_id": 606,
        "category": "TestCategory",
        "quantity": 10,
        "unit_price": 25.5
    }
    response = client.post("/orders", json=new_order)
    assert response.status_code == 200
    assert response.json()["order"]["order_id"] == 9999
    
def test_create_order_invalid():
    bad_order = {
        "order_id": 9998,
        "quantity": -1, # Should fail validation
        "unit_price": 10
    }
    response = client.post("/orders", json=bad_order)
    assert response.status_code == 400

def test_delete_order():
    # Create first
    new_order = {
        "order_id": 8888,
        "order_date": "2024-05-01",
        "store_id": 1, "product_id": 1, "category": "Temp", "quantity": 1, "unit_price": 1
    }
    client.post("/orders", json=new_order)
    
    # Delete
    response = client.delete("/orders/8888")
    assert response.status_code == 200
    assert "deleted successfully" in response.json()["message"]

def test_get_non_existent_order():
    response = client.get("/orders/0")
    assert response.status_code == 404
