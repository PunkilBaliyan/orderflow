import logging

import pytest

from expense_tracker.cli import main
from expense_tracker.repository import InMemoryRepository
from expense_tracker.services import ExpenseService


@pytest.fixture
def service():
    return ExpenseService(InMemoryRepository())


def test_add_prints_confirmation_and_returns_0(service, capsys):
    code = main(
        ["add", "--amount", "250", "--category", "food", "--date", "2026-11-20"],
        service,
    )
    assert code == 0
    assert "Added #1: 250.00 food on 2026-11-20" in capsys.readouterr().out


def test_add_bad_amount_returns_1_and_saves_nothing(service):
    code = main(["add", "--amount", "abc", "--category", "food"], service)
    assert code == 1
    assert service.list_expenses() == []


def test_list_shows_saved_expenses(service, capsys):
    service.add_expense("2026-11-20", "250", "food", "lunch")
    main(["list"], service)
    assert "lunch" in capsys.readouterr().out


def test_list_with_no_expenses(service, capsys):
    main(["list"], service)
    assert "No expenses found." in capsys.readouterr().out


def test_report_prints_total(service, capsys):
    service.add_expense("2026-11-20", "250", "food")
    main(["report"], service)
    assert "Total: 250.00" in capsys.readouterr().out


def test_import_csv_skips_bad_rows(service, tmp_path, capsys):
    path = tmp_path / "in.csv"
    path.write_text(
        "date,amount,category,note\n"
        "2026-11-22,120.50,food,dinner\n"
        "2026-11-23,abc,food,bad\n",
        encoding="utf-8",
    )
    assert main(["import-csv", str(path)], service) == 0
    assert "Imported 1 expenses." in capsys.readouterr().out


def test_import_missing_csv_returns_1(service, tmp_path):
    assert main(["import-csv", str(tmp_path / "nope.csv")], service) == 1


def test_export_csv_writes_a_file(service, tmp_path):
    service.add_expense("2026-11-20", "250", "food", "lunch")
    path = tmp_path / "out.csv"
    assert main(["export-csv", str(path)], service) == 0
    assert "lunch" in path.read_text(encoding="utf-8")


def test_main_logs_how_long_the_command_took(service, caplog):
    caplog.set_level(logging.DEBUG)
    main(["list"], service)
    assert "Command 'list' took" in caplog.text
