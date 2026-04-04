from domain.ports import InventoryPort
from domain.errors import OutOfStock, UnknownSku
import threading

class FakeInventoryAdapter(InventoryPort):
    def __init__(self, initial_stock=None):
        self.stock_list = [item.copy() for item in (initial_stock or [])]
        self.lock = threading.Lock()

    def get_stock(self, sku:str) -> int:
        for item in self.stock_list:
            if item["sku"] == sku:
                return item["stock"]
        raise UnknownSku(sku)

    def exists_sku(self, sku:str) -> bool:
        for item in self.stock_list:
            if item["sku"] == sku:
                return item
        return None

    def reserve_if_available(self, sku:str, qty:int):
        with self.lock:
            for item in self.stock_list:
                if item["sku"] == sku and item["stock"] >= qty:
                    item["stock"] -= qty
                    return item['stock']
            return None





