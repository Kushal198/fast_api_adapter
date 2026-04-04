import pytest
from domain.use_cases import place_order
from domain.models import OrderRequest
from domain.errors import OutOfStock,UnknownSku, InvalidQuantity
from tests.adapters.test_sqlalchemy_inventory import FakeInventoryAdapter


@pytest.fixture
def inventory():
    return FakeInventoryAdapter([{"sku": "ABC", "stock": 10}, {"sku": "XYZ", "stock": 2}])

def test_place_order_success(inventory):
    result = place_order(OrderRequest(sku="ABC", qty=3),inventory)
    assert result.remaining_stock == 7

def test_place_order_out_of_stock(inventory):
    with pytest.raises(OutOfStock):
        place_order(OrderRequest(sku="XYZ", qty=5), inventory)

def test_place_order_unknown_sku(inventory):
    with pytest.raises(UnknownSku):
        place_order(OrderRequest(sku="AOC", qty=5), inventory)

def test_place_order_invalid_quantity(inventory):
    with pytest.raises(InvalidQuantity):
        place_order(OrderRequest(sku="ABC", qty=0), inventory)

