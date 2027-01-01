"""HTTP endpoints for products. Only HTTP things happen in this file."""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, status

from app.dependencies import ProductServiceDep
from app.domain import Product
from app.schemas.products import ProductRead

router = APIRouter(prefix="/api/v1/products", tags=["products"])


@router.get("", response_model=list[ProductRead])
def list_products(service: ProductServiceDep) -> list[Product]:
    """List all products."""
    return service.list_products()


@router.get("/{product_id}", response_model=ProductRead)
def get_product(
    product_id: Annotated[int, Path(gt=0)], service: ProductServiceDep
) -> Product:
    """Get one product by its id."""
    product = service.get_product(product_id)
    if product is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Product not found")
    return product
