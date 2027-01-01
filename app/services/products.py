"""Product business logic. This file must never import FastAPI"""

from app.domain import Product
from app.repositories.products import ProductRepository


class ProductService:
    def __init__(self, repository: ProductRepository) -> None:
        self._repository = repository

    def get_product(self, product_id: int) -> Product | None:
        """Return one product, or None if it does not exist."""
        return self._repository.get(product_id)

    def list_products(self) -> list[Product]:
        """Return all products."""
        return self._repository.list_all()
