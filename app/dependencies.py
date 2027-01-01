"""Things that endpoints receive through Depends(...)"""

from functools import lru_cache
from typing import Annotated

from fastapi import Depends

from app.repositories.products import (
    InMemoryProductRepository,
    ProductRepository,
    sample_products,
)
from app.services.products import ProductService


@lru_cache
def get_product_repository() -> ProductRepository:
    """One shared in-memory store foe the whole running program."""
    return InMemoryProductRepository(sample_products())


def get_product_service(
    repository: Annotated[ProductRepository, Depends(get_product_repository)],
) -> ProductService:
    return ProductService(repository)


ProductServiceDep = Annotated[ProductService, Depends(get_product_service)]
