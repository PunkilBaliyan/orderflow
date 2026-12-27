"""The OrderFlow API: app creation and router registration."""

from fastapi import FastAPI

app = FastAPI(
    title="Orderflow API",
    description="Order and inventory management",
    version="1.0.0",
)


@app.get("/health")
def health() -> dict[str, str]:
    """Tell the calles the service is up."""
    return {"status": "ok"}
