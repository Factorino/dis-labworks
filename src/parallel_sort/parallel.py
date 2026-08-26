from collections.abc import Callable, Generator, Sequence
from concurrent.futures import Executor, ProcessPoolExecutor, ThreadPoolExecutor
from contextlib import contextmanager
from multiprocessing import get_all_start_methods, get_context
from time import perf_counter
from typing import Any, Final

from parallel_sort.backends import SortBackend
from parallel_sort.errors import InvalidWorkerCountError
from parallel_sort.merge import merge_all, sort_run
from parallel_sort.result import MergeRound, SortResult
from parallel_sort.types import DecoratedItem


# Below this many items the pool costs more than the sort saves — spawning workers for a
# handful of records is pure overhead, so the parallel backends quietly step aside.
DEFAULT_MIN_PARALLEL_SIZE: Final[int] = 10_000

_PREFERRED_START_METHODS: Final[tuple[str, ...]] = ("forkserver", "spawn")
_MS_IN_SECOND: Final[int] = 1000
_MERGE_ARITY: Final[int] = 2

type _Task = tuple[list[list[DecoratedItem]], bool]


def merge_sort[T](
    items: Sequence[T],
    *,
    key: Callable[[T], Any] | None = None,
    reverse: bool = False,
    workers: int = 1,
    backend: SortBackend = SortBackend.SEQUENTIAL,
    executor: Executor | None = None,
    min_parallel_size: int = DEFAULT_MIN_PARALLEL_SIZE,
    mp_start_method: str | None = None,
) -> SortResult[T]:
    _validate_workers(workers)

    started_at: float = perf_counter()

    # Decorate-sort-undecorate: workers receive plain (key, position) pairs, so neither the
    # items nor the key function ever has to be picklable — and equal keys stay stable.
    decorated: list[DecoratedItem] = [
        (item if key is None else key(item), position) for position, item in enumerate(items)
    ]

    effective: SortBackend = _effective_backend(
        backend, workers, len(decorated), min_parallel_size
    )

    if effective is SortBackend.SEQUENTIAL:
        ordered: list[DecoratedItem] = sort_run(decorated, reverse)
        rounds: tuple[MergeRound, ...] = (MergeRound(workers=1, parts=1),)
    else:
        ordered, rounds = _sort_in_parallel(
            decorated,
            reverse=reverse,
            workers=workers,
            backend=effective,
            executor=executor,
            mp_start_method=mp_start_method,
        )

    return SortResult(
        items=[items[position] for _, position in ordered],
        elapsed_ms=(perf_counter() - started_at) * _MS_IN_SECOND,
        workers=workers,
        backend=effective,
        requested_backend=backend,
        rounds=rounds,
    )


def _validate_workers(workers: int) -> None:
    if workers < 1:
        raise InvalidWorkerCountError(workers)


def _effective_backend(
    backend: SortBackend, workers: int, size: int, min_parallel_size: int
) -> SortBackend:
    if backend is SortBackend.SEQUENTIAL or workers == 1 or size < min_parallel_size:
        return SortBackend.SEQUENTIAL
    return backend


def _sort_in_parallel(
    decorated: list[DecoratedItem],
    *,
    reverse: bool,
    workers: int,
    backend: SortBackend,
    executor: Executor | None,
    mp_start_method: str | None,
) -> tuple[list[DecoratedItem], tuple[MergeRound, ...]]:
    runs: list[list[DecoratedItem]] = _split(decorated, workers)
    rounds: list[MergeRound] = []

    with (
        _sort_scope(
            backend, workers=workers, executor=executor, mp_start_method=mp_start_method
        ) as sort_pool,
        _merge_scope(backend, workers=workers, sort_pool=sort_pool) as merge_pool,
    ):
        # First wave: every worker sorts its own slice, exactly `workers` tasks wide. This
        # is the part that actually wins from processes — the slices are independent, so
        # each one is pure CPU work with a single hand-off in and out.
        runs = list(sort_pool.map(_sort_task, [([run], reverse) for run in runs]))
        rounds.append(MergeRound(workers=len(runs), parts=len(runs)))

        # Then merge pairwise; each wave halves the number of runs, so the task count
        # falls away round by round until a single run is left.
        while len(runs) > 1:
            groups: list[list[list[DecoratedItem]]] = _pair_up(runs)
            carried: list[list[DecoratedItem]] = runs[len(groups) * _MERGE_ARITY :]
            merged: list[list[DecoratedItem]] = list(
                merge_pool.map(_merge_task, [(group, reverse) for group in groups])
            )
            runs = merged + carried
            rounds.append(MergeRound(workers=len(groups), parts=len(runs)))

    return runs[0] if runs else [], tuple(rounds)


def _split(decorated: list[DecoratedItem], workers: int) -> list[list[DecoratedItem]]:
    # Exactly `workers` runs (or one per item, whichever is fewer) so the first wave is
    # as wide as the caller asked for; sizes differ by at most one element.
    count: int = min(workers, len(decorated))
    if count <= 1:
        return [decorated]

    size, remainder = divmod(len(decorated), count)
    runs: list[list[DecoratedItem]] = []
    start: int = 0
    for index in range(count):
        stop: int = start + size + (1 if index < remainder else 0)
        runs.append(decorated[start:stop])
        start = stop

    return runs


def _pair_up(runs: list[list[DecoratedItem]]) -> list[list[list[DecoratedItem]]]:
    return [
        runs[start : start + _MERGE_ARITY]
        for start in range(0, len(runs) - len(runs) % _MERGE_ARITY, _MERGE_ARITY)
    ]


@contextmanager
def _sort_scope(
    backend: SortBackend,
    *,
    workers: int,
    executor: Executor | None,
    mp_start_method: str | None,
) -> Generator[Executor]:
    if executor is not None:
        # Borrowed from the caller — its lifetime is theirs to manage.
        yield executor
        return

    if backend is SortBackend.PROCESS:
        with ProcessPoolExecutor(
            max_workers=workers,
            mp_context=get_context(mp_start_method or default_start_method()),
        ) as pool:
            yield pool
        return

    with ThreadPoolExecutor(max_workers=workers) as pool:
        yield pool


@contextmanager
def _merge_scope(
    backend: SortBackend, *, workers: int, sort_pool: Executor
) -> Generator[Executor]:
    # Merging stays in threads even when the sorting ran in processes. Runs share memory
    # here, whereas handing them to a process pickles the whole dataset in and back out on
    # every round: measured on 1M items in 5 runs that turns a 655 ms merge phase into
    # 1345 ms, wiping out most of what the parallel sort saves. Threads keep the round
    # structure the assignment asks for ("слили в N потоков") at shared-memory cost.
    if backend is not SortBackend.PROCESS:
        yield sort_pool
        return

    with ThreadPoolExecutor(max_workers=workers) as pool:
        yield pool


def default_start_method() -> str:
    # Never `fork`: the pool is built inside a service that already holds an event loop,
    # database connections and HTTP clients, and forking that is a deadlock waiting to
    # happen. CPython only made forkserver the Linux default in 3.14.
    available: list[str] = get_all_start_methods()
    for method in _PREFERRED_START_METHODS:
        if method in available:
            return method
    return available[0]


def _sort_task(task: _Task) -> list[DecoratedItem]:
    runs, reverse = task
    return sort_run(runs[0], reverse)


def _merge_task(task: _Task) -> list[DecoratedItem]:
    runs, reverse = task
    return merge_all(runs, reverse)
