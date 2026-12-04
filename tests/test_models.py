from decimal import Decimal

import pytest

from expense_tracker.exceptions import InvalidExpenseError
from expense_tracker.models import make_expense, parse_amount, parse_date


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
