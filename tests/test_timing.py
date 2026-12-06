import logging

import pytest

from expense_tracker.timing import Timer, timed


def test_timer_logs_how_long_the_block_took(caplog):
    caplog.set_level(logging.DEBUG)
    with Timer("my block"):
        pass
    assert "my block took" in caplog.text


def test_timer_keeps_the_elapsed_seconds():
    with Timer("x") as timer:
        pass
    assert timer.elapsed >= 0


def test_timer_still_logs_when_the_block_fails(caplog):
    caplog.set_level(logging.DEBUG)
    with pytest.raises(ValueError):
        with Timer("failing block"):
            raise ValueError("boom")
    assert "failing block took" in caplog.text


def test_timed_returns_the_function_result():
    @timed
    def add(a, b):
        return a + b

    assert add(2, 3) == 5


def test_timed_passes_keyword_arguments_through():
    @timed
    def power(base, exponent):
        return base**exponent

    assert power(2, exponent=3) == 8


def test_timed_keeps_name_and_docstring():
    @timed
    def greet():
        """Say hello."""

    assert greet.__name__ == "greet"
    assert greet.__doc__ == "Say hello."


def test_timed_logs_the_duration(caplog):
    caplog.set_level(logging.DEBUG)

    @timed
    def work():
        return 1

    work()
    assert "work took" in caplog.text
