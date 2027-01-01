from decimal import Decimal

from app.domain import Product
from app.repositories.products import InMemoryProductRepository
from app.services.products import ProductService


def make_service() -> ProductService:
    mouse = Product(
        1, "SKU00001", "Wireless Mouse", Decimal("799.00"), "electronics", 40
    )
    return ProductService(InMemoryProductRepository([mouse]))


def test_service_gets_an_existing_product():
    product = make_service().get_product(1)
    assert product is not None
    assert product.name == "Wireless Mouse"


def test_service_returns_none_for_a_missing_product():
    assert make_service().get_product(99) is None
