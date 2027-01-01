"""The OrderFlow API: app creation and router registration."""

from fastapi import FastAPI

from app.api.v1 import products

app = FastAPI(
    title="Orderflow API",
    description="Order and inventory management",
    version="1.0.0",
)

app.include_router(products.router)


@app.get("/health")
def health() -> dict[str, str]:
    """Tell the calles the service is up."""
    return {"status": "ok"}
