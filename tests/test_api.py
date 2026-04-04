import pytest
from fastapi.testclient import TestClient
from main import app
from tests.adapters.test_sqlalchemy_inventory import FakeInventoryAdapter
from db import get_db
from api import get_inventory


# override dependency to use test adapter
def get_test_inventory():
    yield FakeInventoryAdapter([{"sku": "ABC", "stock": 10}, {"sku": "XYZ", "stock": 2}])

app.dependency_overrides[get_inventory] = get_test_inventory

client = TestClient(app)

def test_api_place_order_success():
    response = client.post('/orders', json={"user_id":1, "sku":"ABC", "qty":1})
    assert response.status_code == 200
    data = response.json()
    assert data["sku"] == "ABC"
    assert data["qty"] == 1
    assert data["remaining_stock"] == 9

def test_api_place_order_out_of_stock():
    response = client.post('/orders', json={"user_id":1, "sku":"ABC", "qty":20})
    assert response.status_code == 409

def test_api_place_order_unknown_sku():
    response = client.post("/orders", json={"user_id": 1, "sku": "NOPE", "qty": 1})
    assert response.status_code == 404  # UnknownSku