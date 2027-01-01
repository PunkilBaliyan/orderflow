"""Plain business objects: no FastAPI, no database"""

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Product:
    id: int
    sku: str
    name: str
    price: Decimal
    category: str
    stock: int
