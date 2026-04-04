from dataclasses import dataclass


from sqlalchemy.engine import Connection
from sqlalchemy import text
from domain.ports import InventoryPort

@dataclass
class SqlAlchemyInventoryAdapter(InventoryPort):
    conn: Connection

    def get_stock(self, sku:str) -> int:
        row = self.conn.execute(
            text(
                "SELECT stock FROM inventory WHERE sku = :sku"
            ),{"sku":sku}
        ).fetchone()
        return int(row.stock)

    def exists_sku(self, sku: str) -> bool:
        row = self.conn.execute(
            text(
                "SELECT 1 FROM inventory WHERE sku = :sku"
            ),{"sku":sku}
        ).fetchone()
        return row is not None

    def reserve(self, sku:str, qty:int) -> int:
        self.conn.execute(
            text(
                "UPDATE inventory SET stock = stock - :qty WHERE sku = :sku"
            ),{"qty":qty, "sku":sku}
        )
        remaining = self.conn.execute(
            text(
                "SELECT stock FROM inventory WHERE sku = :sku"
            ),{"sku":sku}
        ).scalar_one()
        return int(remaining)

    def reserve_if_available(self, sku:str, qty:int) -> int:
        res = self.conn.execute(
            text(
                "UPDATE inventory SET stock = stock - :qty "
                "WHERE sku = :sku AND stock >= :qty RETURNING stock"
            ),{"sku":sku, "qty":qty}
        ).fetchone()
        if res is None:
            return None
        return res[0]