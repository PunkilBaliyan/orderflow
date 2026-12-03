from decimal import Decimal

import pytest

from expense_tracker.exceptions import InvalidExpenseError
from expense_tracker.models import parse_amount


def test_parse_amount_rounds_to_two_places():
    assert parse_amount("10.456") == Decimal("10.46")


def test_parse_amount_rejects_text():
    with pytest.raises(InvalidExpenseError):
        parse_amount("abc")
