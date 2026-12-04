from dataclasses import replace

import pytest

from expense_tracker.models import make_expense


@pytest.fixture
def sample_expenses():
    """Three valid expenses , shaped the way the program stores them."""
    rows = [
        ("2023-01-01", "250", "food", "lunch"),
        ("2023-01-02", "0.10", "transport", "bus"),
        ("2023-01-02", "0.20", "transport", "metro"),
    ]
    expenses = []
    for number, (date, amount, category, note) in enumerate(rows, start=1):
        expense = make_expense(date, amount, category, note)
        expense = replace(expense, id=number)
        expenses.append(expense)
    return expenses
