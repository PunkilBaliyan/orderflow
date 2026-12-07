import pytest

from expense_tracker.repository import InMemoryRepository, JsonRepository


@pytest.fixture(params=["memory", "json"])
def repository(request, tmp_path):
    """Runs every test below twice: once per repository."""
    if request.param == "memory":
        return InMemoryRepository()
    return JsonRepository(tmp_path / "expense.json")


def test_new_repository_is_empty(repository):
    assert repository.load_all() == []


def test_save_all_then_load_all(repository, sample_expenses):
    repository.save_all(sample_expenses)
    assert repository.load_all() == sample_expenses


def test_save_all_replaces_old_contents(repository, sample_expenses):
    repository.save_all(sample_expenses)
    repository.save_all(sample_expenses[:1])
    assert repository.load_all() == sample_expenses[:1]


def test_changing_loaded_list_does_not_change_repository(repository, sample_expenses):
    repository.save_all(sample_expenses)
    loaded = repository.load_all()
    loaded.clear()
    assert repository.load_all() == sample_expenses
