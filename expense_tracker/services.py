"""The program's rules. The service never touches files, only a repository."""

from collections.abc import Iterable
from dataclasses import replace

from expense_tracker.models import Expense, make_expense, next_id
from expense_tracker.reports import Report, build_report
from expense_tracker.repository import ExpenseRepository


class ExpenseService:
    """Add, list, import and summarise expenses using any repository."""


    def __init__(self, repository: ExpenseRepository) -> None:
        self.repository = repository


    def add_expense(
        self, raw_date: str, raw_amount: str, category: str, note: str = ""
    ) -> Expense:
        """Validate and save one new expenses: return it with its real id."""
        expense = make_expense(raw_date, raw_amount, category, note)
        expenses = self.repository.load_all()
        expense = replace(expense, id=next_id(expenses))
        expenses.append(expense)
        self.repository.save_all(expenses)
        return expense


    def list_expenses(self, category: str | None = None) -> list[Expense]:
        """Return all expenses, or only those in one category."""
        expenses = self.repository.load_all()
        if category is not None:
            expenses = [e for e in expenses if e.category == category]
        return expenses


    def import_expenses(self, new_expenses: Iterable[Expense]) -> int:
        """Save every incoming expense with a fresh id; return how many."""
        expenses = self.repository.load_all()
        count_before = len(expenses)
        for expense in new_expenses:
            expenses.append(replace(expense, id=next_id(expenses)))
        self.repository.save_all(expenses)
        return len(expenses) - count_before


    def report(self) -> Report:
        """Summarise all saved expenses."""
        return build_report(self.repository.load_all())
