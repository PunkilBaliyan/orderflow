from decimal import Decimal

from expense_tracker.reports import build_report


def test_report_adds_money_exactly(sample_expenses):
    report = build_report(sample_expenses)
    assert report["total"] == Decimal("250.30")
    assert report["by_category"]["transport"] == Decimal("0.30")


def test_report_on_empty_list():
    report = build_report([])
    assert report["count"] == 0
    assert report["average"] == Decimal("0.00")
    assert report["largest"] is None


def test_timed_keeps_function_name():
    assert build_report.__name__ == "build_report"
