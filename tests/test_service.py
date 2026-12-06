from decimal import Decimal

import pytest

from expense_tracker.exceptions import InvalidExpenseError
from expense_tracker.repository import InMemoryRepository
from expense_tracker.services import ExpenseService


@pytest.fixture
def service():
    return ExpenseService(InMemoryRepository())


def test_add_expense_gives_ids_1_then_2(service):
    first = service.add_expense("2026-11-20", "250", "food", "lunch")
    second = service.add_expense("2026-11-21", "40", "transport")
    assert (first.id, second.id) == (1, 2)
    assert len(service.list_expenses()) == 2


def test_add_invalid_expense_saves_nothing(service):
    with pytest.raises(InvalidExpenseError):
        service.add_expense("2026-11-20", "abc", "food")
    assert service.list_expenses() == []


def test_list_expenses_can_filter_by_category(service):
    service.add_expense("2026-11-20", "250", "food")
    service.add_expense("2026-11-21", "40", "transport")
    result = service.list_expenses("food")
    assert [e.category for e in result] == ["food"]


def test_import_expenses_continues_the_ids(service, sample_expenses):
    service.add_expense("2026-11-19", "5", "food")
    count = service.import_expenses(sample_expenses)
    assert count == 3
    assert [e.id for e in service.list_expenses()] == [1, 2, 3, 4]


def test_report_uses_saved_expenses(service):
    service.add_expense("2026-11-20", "0.10", "transport")
    service.add_expense("2026-11-21", "0.20", "transport")
    assert service.report().total == Decimal("0.30")
