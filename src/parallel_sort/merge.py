from parallel_sort.types import DecoratedItem


def merge(
    left: list[DecoratedItem], right: list[DecoratedItem], reverse: bool
) -> list[DecoratedItem]:
    # Runs are always adjacent slices of the input, so everything in `left` came before
    # everything in `right`. Taking from the left whenever the keys tie is therefore all
    # it takes to keep the sort stable — in both directions, and without comparing
    # positions. The comparison is inlined and the direction hoisted out of the loop:
    # this runs once per element pair and a helper call here costs more than the merge.
    merged: list[DecoratedItem] = []
    left_index = right_index = 0
    left_size, right_size = len(left), len(right)

    if reverse:
        while left_index < left_size and right_index < right_size:
            if left[left_index][0] >= right[right_index][0]:
                merged.append(left[left_index])
                left_index += 1
            else:
                merged.append(right[right_index])
                right_index += 1
    else:
        while left_index < left_size and right_index < right_size:
            if left[left_index][0] <= right[right_index][0]:
                merged.append(left[left_index])
                left_index += 1
            else:
                merged.append(right[right_index])
                right_index += 1

    merged.extend(left[left_index:])
    merged.extend(right[right_index:])
    return merged


def sort_run(items: list[DecoratedItem], reverse: bool) -> list[DecoratedItem]:
    if len(items) <= 1:
        return items

    middle: int = len(items) // 2
    return merge(
        sort_run(items[:middle], reverse),
        sort_run(items[middle:], reverse),
        reverse,
    )


def merge_all(runs: list[list[DecoratedItem]], reverse: bool) -> list[DecoratedItem]:
    merged: list[DecoratedItem] = []
    for run in runs:
        merged = merge(merged, run, reverse)
    return merged
