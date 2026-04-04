"""
To connect a domain (phone) — like your PlaceOrder use case — to a port (interface), we need an adapter (charger).
SQLAlchemy is just one adapter.
If we change the adapter to something else (say an API adapter or an in-memory adapter), the domain keeps functioning as long as the adapter implements the port/interface the domain depends upon.
"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.engine import Connection
from domain.errors import InvalidQuantity, OutOfStock, UnknownSku
from domain.ports import InventoryPort
from domain.use_cases import place_order
from domain.models import OrderRequest
from adapters.sqlalchemy_inventory import SqlAlchemyInventoryAdapter

from db import get_db

router = APIRouter()

class PlaceOrderIn(BaseModel):
    sku: str
    qty: int = Field(..., gt=0)

class PlaceOrderOut(BaseModel):
    sku: str
    qty: int
    remaining_stock: int

def get_inventory(connection: Connection = Depends(get_db)) -> InventoryPort:
    return SqlAlchemyInventoryAdapter(connection)

@router.post('/orders', response_model=PlaceOrderOut)
def place_order_endpoint(
        payload: PlaceOrderIn,
        inventory: InventoryPort = Depends(get_inventory)
)-> PlaceOrderOut:
    try:
        # adapter = SqlAlchemyInventoryAdapter(connection)
        result = place_order(OrderRequest(**payload.model_dump()), inventory)
    except InvalidQuantity as e:
        raise HTTPException(status_code=400, detail=str(e))
    except UnknownSku as e:
        raise HTTPException(status_code=404, detail=str(e))
    except OutOfStock as e:
        raise HTTPException(status_code=409, detail=str(e))
    return PlaceOrderOut(sku=result.sku, qty=result.qty, remaining_stock=result.remaining_stock)

"""
curl --parallel --parallel-immediate --parallel-max 2 \
-X POST http://127.0.0.1:8000/orders \
-H "Content-Type: application/json" \
-d '{"user_id":1,"sku": "ABC", "qty": 9}' \
--next \
-X POST http://127.0.0.1:8000/orders \
-H "Content-Type: application/json" \
-d '{"user_id":1,"sku": "ABC", "qty": 1}'
"""