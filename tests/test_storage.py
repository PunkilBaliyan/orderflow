import pytest

from expense_tracker.exceptions import StorageError
from expense_tracker.storage import (
    load_expenses,
    read_csv_expenses,
    save_expenses,
    write_csv,
)


def test_save_then_load_gives_same_expesnses(tmp_path, sample_expenses):
    path = tmp_path / "expenses.json"
    save_expenses(sample_expenses, path)
    assert load_expenses(path) == sample_expenses


def test_load_missing_file_gives_empty_list(tmp_path):
    assert load_expenses(tmp_path / "nothing.json") == []


def test_load_corrupt_file_gives_empty_list(tmp_path):
    path = tmp_path / "expenses.json"
    path.write_text("{oops[", encoding="utf-8")
    assert load_expenses(path) == []


def test_save_leaves_no_tmp_file(tmp_path, sample_expenses):
    path = tmp_path / "expenses.json"
    save_expenses(sample_expenses, path)
    assert not (tmp_path / "expenses.json.tmp").exists()


def test_save_failure_raises_storage_error(tmp_path, sample_expenses):
    path = tmp_path / "expenses.json"
    (tmp_path / "expenses.json.tmp").mkdir()
    with pytest.raises(StorageError):
        save_expenses(sample_expenses, path)


def test_csv_import_skips_bad_rows(tmp_path):
    path = tmp_path / "in.csv"
    path.write_text(
        "date,amount,category,note\n"
        "2026-11-22,120.50,food,dinner\n"
        "2026-11-23,abc,food,bad amount\n"
        "2026-11-25,40\n"
        "2026-11-27,60,utilities,bill\n",
        encoding="utf-8",
    )
    expenses = list(read_csv_expenses(path))
    assert [e.note for e in expenses] == ["dinner", "bill"]


def test_csv_import_missing_column_raises(tmp_path):
    path = tmp_path / "in.csv"
    path.write_text("a,b\n1,2\n", encoding="utf-8")
    with pytest.raises(StorageError):
        list(read_csv_expenses(path))


def test_csv_export_then_import_keeps_amounts(tmp_path, sample_expenses):
    path = tmp_path / "out.csv"
    write_csv(sample_expenses, path)
    imported = list(read_csv_expenses(path))
    assert [e.amount for e in imported] == [e.amount for e in sample_expenses]


def test_load_unreadable_path_raises_storage_error(tmp_path):
    with pytest.raises(StorageError):
        load_expenses(tmp_path)


def test_write_csv_into_missing_folder_raises_storage_error(tmp_path, sample_expenses):
    with pytest.raises(StorageError):
        write_csv(sample_expenses, tmp_path / "no_such_folder" / "out.csv")
