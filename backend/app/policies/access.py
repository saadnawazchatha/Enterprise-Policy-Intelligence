"""Serialize local Qdrant access across API threads and worker processes."""

from contextlib import contextmanager, ExitStack
from threading import Lock
from time import monotonic, sleep

from .catalog import exclusive


_guard = Lock()


class IndexBusy(RuntimeError):
    pass


@contextmanager
def locked(timeout=20):
    deadline = monotonic() + timeout

    if not _guard.acquire(timeout=timeout):
        raise IndexBusy("Index is busy. Retry shortly.")

    try:
        with ExitStack() as stack:
            while True:
                try:
                    stack.enter_context(exclusive())
                    break

                except SystemExit:
                    # The Sprint 7 helper raises on a conflicting lock.
                    if monotonic() >= deadline:
                        raise IndexBusy("Index is busy. Retry shortly.")

                    sleep(0.1)

            yield

    finally:
        _guard.release()