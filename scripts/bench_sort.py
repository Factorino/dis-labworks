import argparse
from concurrent.futures import Executor, ProcessPoolExecutor, ThreadPoolExecutor
from multiprocessing import get_context
import random
import sys
from time import perf_counter
from typing import TYPE_CHECKING, Final

from parallel_sort import SortBackend, default_start_method, merge_sort


if TYPE_CHECKING:
    from parallel_sort.result import SortResult


_DEFAULT_SIZES: Final[tuple[int, ...]] = (10_000, 200_000, 1_000_000)
_DEFAULT_WORKERS: Final[tuple[int, ...]] = (1, 2, 5, 10)
_MS_IN_SECOND: Final[int] = 1000
_SEED: Final[int] = 42


def _pool(backend: SortBackend, workers: int) -> Executor | None:
    # The service keeps one pool for its whole lifetime, so measuring a freshly spawned
    # pool on every call would report startup cost instead of the algorithm.
    if backend is SortBackend.PROCESS:
        return ProcessPoolExecutor(
            max_workers=workers, mp_context=get_context(default_start_method())
        )
    if backend is SortBackend.THREAD:
        return ThreadPoolExecutor(max_workers=workers)
    return None


def _builtin_ms(data: list[int]) -> float:
    started_at: float = perf_counter()
    sorted(data)
    return (perf_counter() - started_at) * _MS_IN_SECOND


def _run(sizes: tuple[int, ...], workers_options: tuple[int, ...]) -> None:
    random.seed(_SEED)
    print(f"start method: {default_start_method()}\n")

    for size in sizes:
        data: list[int] = [random.randint(0, 10**9) for _ in range(size)]
        expected: list[int] = sorted(data)

        print(f"=== {size:,} items".replace(",", " "))
        baseline: float = merge_sort(data, backend=SortBackend.SEQUENTIAL).elapsed_ms
        print(f"  {'sequential merge sort':<32} {baseline:9.1f} ms")
        print(f"  {'builtin sorted() (C Timsort)':<32} {_builtin_ms(data):9.1f} ms")

        for backend in (SortBackend.THREAD, SortBackend.PROCESS):
            for workers in workers_options:
                pool: Executor | None = _pool(backend, workers)
                try:
                    result: SortResult[int] = merge_sort(
                        data,
                        workers=workers,
                        backend=backend,
                        executor=pool,
                        min_parallel_size=0,
                    )
                finally:
                    if pool is not None:
                        pool.shutdown()

                if result.items != expected:
                    print(f"  {backend} x{workers}: WRONG RESULT", file=sys.stderr)
                    raise SystemExit(1)

                label: str = f"{backend} x{workers}"
                speedup: float = baseline / result.elapsed_ms
                print(f"  {label:<32} {result.elapsed_ms:9.1f} ms   x{speedup:5.2f}")
        print()


def _int_list(raw: str) -> tuple[int, ...]:
    return tuple(int(part) for part in raw.split(","))


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark the parallel_sort library.")
    parser.add_argument("--sizes", type=_int_list, default=_DEFAULT_SIZES)
    parser.add_argument("--workers", type=_int_list, default=_DEFAULT_WORKERS)
    args: argparse.Namespace = parser.parse_args()

    _run(args.sizes, args.workers)


if __name__ == "__main__":
    main()
