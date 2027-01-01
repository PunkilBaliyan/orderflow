from collections.abc import Iterator
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from app.dependencies import get_product_repository
from app.domain import Product
from app.main import app
from app.repositories.products import InMemoryProductRepository


@pytest.fixture
def product_repo() -> InMemoryProductRepository:
    """A fresh repository with two known products for every test."""
    return InMemoryProductRepository(
        [
            Product(
                1, "SKU00001", "Wireless Mouse", Decimal("799.00"), "electronics", 40
            ),
            Product(
                2, "SKU00011", "Python Crash Course", Decimal("699.00"), "books", 0
            ),
        ]
    )


@pytest.fixture
def client(product_repo: InMemoryProductRepository) -> Iterator[TestClient]:
    """A test client whose app uses the fresh repository instead of the real one."""
    app.dependency_overrides[get_product_repository] = lambda: product_repo
    yield TestClient(app)
    app.dependency_overrides.clear()
