"""Where products are kept."""

from collections.abc import Iterable
from decimal import Decimal
from typing import Protocol

from app.domain import Product


class ProductRepository(Protocol):
    """Anything with these methods can store products."""

    def get(self, product_id: int) -> Product | None: ...

    def list_all(self) -> list[Product]: ...


class InMemoryProductRepository:
    """Keeps products in a dict, keyed by id. Data is lost when the program stops"""

    def __init__(self, products: Iterable[Product] = ()) -> None:
        self._products: dict[int, Product] = {p.id: p for p in products}

    def get(self, product_id: int) -> Product | None:
        """Return the product, or None if there is no such id."""
        return self._products.get(product_id)

    def list_all(self) -> list[Product]:
        """Return every product."""
        return list(self._products.values())


def sample_products() -> list[Product]:
    """A few products so the API has something to show when it starts."""
    rows = [
        ("SKU00001", "Wireless Mouse", "799.00", "electronics", 40),
        ("SKU00002", "USB-C Charger", "1299.00", "electronics", 25),
        ("SKU00003", "Bluetooth Speaker", "2499.00", "electronics", 8),
        ("SKU00011", "Python Crash Course", "699.00", "books", 60),
        ("SKU00012", "Clean Code", "799.00", "books", 35),
        ("SKU00015", "Atomic Habits", "399.00", "books", 0),
        ("SKU00024", "Steel Water Bottle", "499.00", "home", 120),
        ("SKU00026", "Air Fryer", "5499.00", "home", 5),
        ("SKU00031", "Cotton T-Shirt", "499.00", "clothing", 80),
        ("SKU00036", "Winter Jacket", "3499.00", "clothing", 12),
        ("SKU00041", "Yoga Mat", "899.00", "sports", 50),
        ("SKU00043", "Skipping Rope", "249.00", "sports", 200),
    ]
    return [
        Product(
            id=number,
            sku=sku,
            name=name,
            price=Decimal(price),
            category=category,
            stock=stock,
        )
        for number, (sku, name, price, category, stock) in enumerate(rows, start=1)
    ]
