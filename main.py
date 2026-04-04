from fastapi import FastAPI
from api import router
from db import init_db
"""
+--------------------------+
| PlaceOrderUseCase (Phone)|
+--------------------------+
            |
            v
+--------------------------+
| InventoryPort (Plug)     |
+--------------------------+
            ^
            |
            v
+--------------------------+
| Adapter (Charger)        |
| e.g., SQLAlchemyAdapter  |
| e.g., APIAdapter         |
+--------------------------+

"""
app = FastAPI(title="Placing Order API")

@app.on_event("startup")
def on_startup() -> None:
    init_db("sqlite:///./db.sqlite3")

app.include_router(router)


