from dataclasses import FrozenInstanceError, replace
from decimal import Decimal

import pytest

from expense_tracker.exceptions import InvalidExpenseError
from expense_tracker.models import (
    make_expense,
    next_id,
    parse_amount,
    parse_date,
)


def test_parse_amount_rounds_to_two_places():
    assert parse_amount("10.456") == Decimal("10.46")


@pytest.mark.parametrize("raw", ["abc", "-5", "0", "NaN", "", "1e40"])
def test_parse_amount_rejects_bad_input(raw):
    with pytest.raises(InvalidExpenseError):
        parse_amount(raw)


def test_parse_date_adds_leading_zeros():
    assert parse_date("2026-1-5") == "2026-01-05"


@pytest.mark.parametrize("raw", ["2026-02-30", "hello", "20-11-2026"])
def test_parse_date_rejects_bad_input(raw):
    with pytest.raises(InvalidExpenseError):
        parse_date(raw)


def test_make_expense_rejects_unknown_category():
    with pytest.raises(InvalidExpenseError):
        make_expense("2026-11-20", "250", "xyz")


def test_make_expense_returns_unsaved_expense_with_clean_values():
    expense = make_expense("2026-1-5", "10.456", " Food ", " lunch ")
    assert expense.id == 0
    assert expense.date == "2026-01-05"
    assert expense.amount == Decimal("10.46")
    assert expense.category == "food"
    assert expense.note == "lunch"


def test_expense_is_frozen():
    expense = make_expense("2026-11-20", "250", "food")
    with pytest.raises(FrozenInstanceError):
        expense.amount = Decimal(1)


def test_replace_makes_a_changed_copy():
    original = make_expense("2026-11-20", "250", "food")
    saved = replace(original, id=7)
    assert saved.id == 7
    assert original.id == 0


def test_expenses_with_same_values_are_equal():
    assert make_expense("2026-11-20", "250", "food") == make_expense(
        "2026-11-20", "250.00", "food"
    )


def test_next_id():
    assert next_id([]) == 1
    expenses = [replace(make_expense("2026-11-20", "5", "food"), id=3)]
    assert next_id(expenses) == 4
