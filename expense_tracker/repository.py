from pathlib import Path
from typing import Protocol

from expense_tracker.models import Expense
from expense_tracker.storage import DATA_FILE, load_expenses, save_expenses


# rulebook or protocol for both testing and actual saving of data
# cli.py depends on this not the actual repository classes
class ExpenseRepository(Protocol):
    """Anything with thses two methods can be uses as a repository."""

    def load_all(self) -> list[Expense]: ...

    def save_all(self, expenses: list[Expense]) -> None: ...


# used for actual operations
class JsonRepository:
    """Keeps expesnes in a JSON file on disk."""

    def __init__(self, path: Path = DATA_FILE) -> None:
        self.path = path

    def load_all(self) -> list[Expense]:
        """Read every expense from the JSON file."""
        return load_expenses(self.path)

    def save_all(self, expenses: list[Expense]) -> None:
        """Replace the file's contents with the expenses."""
        save_expenses(expenses, self.path)


# used for testing
class InMemoryRepository:
    """Keeps expenses in a list. Nothing touches the disk (ideal for tests)."""

    def __init__(self) -> None:
        self._expenses: list[
            Expense
        ] = []  # underscore here in front of expenses mean that nobody
        # outside the class should be able to touch it

    def load_all(self) -> list[Expense]:
        """Return a copy, so callers cannot change the stored list."""
        return list(self._expenses)

    def save_all(self, expenses: list[Expense]) -> None:
        """Replace the stored expenses with a copy of these."""
        self._expenses = list(expenses)
