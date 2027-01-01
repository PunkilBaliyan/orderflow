"""Pydantic schemas: the shapes of the product data going over HTTP."""

from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class ProductRead(BaseModel):
    """What teh API reyturns for a product."""

    id: int
    sku: str
    name: str
    price: Decimal
    category: str
    stock: int

    model_config = ConfigDict(from_attributes=True)  # lets it read a Product object
