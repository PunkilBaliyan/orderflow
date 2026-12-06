"""Two ways to time code: a decorator for functions a contextmanager for blocks."""
import functools
import logging
import time
from collections.abc import Callable
from types import TracebackType
from typing import ParamSpec, TypeVar

logger = logging.getLogger(__name__)

P = ParamSpec("P")
R = TypeVar("R")
def timed(func: Callable[P, R]) -> Callable[P, R]:
    """Decorator: log how long the decorated function took."""
    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs)->R:
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed =time.perf_counter() - start
        logger.debug("%s took %.4fs", func.__name__,elapsed)
        return result
    return wrapper

class Timer:
    """Context manager : logs how long the with block took."""

    def __init__(self, label: str)-> None:
        self.label = label
        self.elapsed =0.0
        self._start =0.0

    def __enter__(self)-> "Timer":
        self._start = time.perf_counter()
        return self

    def __exit__(
            self,
            exc_type: type[BaseException] | None,
            exc_value: BaseException | None,
            traceback: TracebackType | None,
    ) -> None:
        self.elapsed = time.perf_counter()-self._start
        logger.debug("%s took %.4fs", self.label, self.elapsed)


