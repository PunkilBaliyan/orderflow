"""Three of the sql/queries.sql queries, written with SQLAlchemy select().
Run it with: python -m app.queries (add --sql to print the SQL it sends)
"""

import sys
from collections.abc import Sequence
from datetime import timedelta
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import make_engine
from app.models import Customer, Order, OrderItem, Product


def top_products(
    session: Session, days: int = 30, limit: int = 10
) -> list[tuple[int, str, Decimal]]:
    """Q1: top products by revenue in the last 'days' days."""
    revenue = func.sum(OrderItem.quantity * OrderItem.unit_price).label("revenue")
    stmt = (
        select(Product.id, Product.name, revenue)
        .join(OrderItem, OrderItem.product_id == Product.id)
        .join(Order, Order.id == OrderItem.order_id)
        .where(Order.placed_at >= func.now() - timedelta(days=days))
        .group_by(Product.id, Product.name)
        .limit(limit)
    )
    return [(row.id, row.name, row.revenue) for row in session.execute(stmt)]


def customers_without_orders(session: Session) -> Sequence[Customer]:
    """Q2: customers who have never placed an order."""
    stmt = (
        select(Customer)
        .outerjoin(Order, Order.customer_id == Customer.id)
        .where(Order.id.is_(None))
        .order_by(Customer.id)
    )
    return session.scalars(stmt).all()


def big_orders(
    session: Session, min_products: int = 5
) -> list[tuple[int, str, str, int, Decimal]]:
    """Q8: orders that contain more than 'min_products' differnt products."""
    products = func.count().label("products")
    stmt = (
        select(Order.id, Customer.full_name, Order.status, products, Order.total)
        .join(OrderItem, OrderItem.order_id == Order.id)
        .join(Customer, Customer.id == Order.customer_id)
        .group_by(Order.id, Customer.full_name, Order.status, Order.total)
        .having(func.count() > min_products)
        .order_by(products.desc(), Order.id)
    )

    return [
        (row.id, row.full_name, row.status, row.products, row.total)
        for row in session.execute(stmt)
    ]


if __name__ == "__main__":
    engine = make_engine(echo="--sql" in sys.argv)
    with Session(engine) as session:
        print("Q1: top products, last 30 days")
        for product_id, name, revenue in top_products(session):
            print(f"  {product_id:>3} {name:<28}{revenue:>12.2f}")

        customers = customers_without_orders(session)

        print(f"\nQ2: customers who never ordered: {len(customers)}")
        for customer in customers[:3]:
            print(f" {customer.id:>3}  {customer.full_name:<20}{customer.email}")

        orders = big_orders(session)
        print(f"\nQ8: orders with more than 5 products: {len(orders)}")
        for order_id, full_name, status, products, total in orders[:3]:
            print(
                f" #{order_id:<5}{full_name:<18}{status:<10}"
                f"{products} products {total:>10.2f}"
            )
