from .errors import InvalidQuantity, UnknownSku, OutOfStock
from .models import OrderRequest, OrderPlaced
from .ports import InventoryPort

def place_order(req: OrderRequest, inventory: InventoryPort) -> OrderPlaced:
    if req.qty <= 0:
        raise InvalidQuantity()
    row = inventory.exists_sku(req.sku)
    if row is None:
        raise UnknownSku(req.sku)
    # available = inventory.get_stock(req.sku)
    # if available < req.qty:
    #     raise OutOfStock(req.sku, req.qty, available)
    #Not full atomic in  concurrent setting
    # remaining = inventory.reserve(req.sku, req.qty)
    remaining = inventory.reserve_if_available(req.sku, req.qty)
    if remaining is None:
        available = inventory.get_stock(req.sku)
        raise OutOfStock(req.sku,req.qty, available)
    return OrderPlaced(sku=req.sku, qty=req.qty, remaining_stock=remaining)
