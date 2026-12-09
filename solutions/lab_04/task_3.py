import tracemalloc
from collections import deque
from typing import Callable, Iterable, Iterator


def read_measurements(lines: Iterable[str]) -> Iterator[float]:
    for line in lines:
        if line.strip():
            yield float(line)


def filter_range(values: Iterable[float], minimum: float, maximum: float) -> Iterator[float]:
    for value in values:
        if minimum <= value <= maximum:
            yield value


def _moving_average(values: Iterable[float], window_size: int) -> Iterator[float]:
    window = deque(maxlen=window_size)  # хранит только последние window_size элементов
    for value in values:
        window.append(value)
        if len(window) == window_size:
            yield sum(window) / window_size


def moving_average(values: Iterable[float], window_size: int) -> Iterator[float]:
    if window_size <= 0:
        raise ValueError("Размер окна должен быть положительным")
    return _moving_average(values, window_size)


def build_pipeline(lines: Iterable[str]) -> Iterator[float]:
    numbers = read_measurements(lines)
    filtered = filter_range(numbers, 5.0, 50.0)
    return moving_average(filtered, 2)


# Практическое расширение

def take(n: int, iterable: Iterable) -> Iterator:
    if n <= 0:
        return
    count = 0
    for item in iterable:
        yield item
        count += 1
        if count == n:
            return


def drop(n: int, iterable: Iterable) -> Iterator:
    for index, item in enumerate(iterable):
        if index >= n:
            yield item


def _batch(iterable: Iterable, size: int) -> Iterator[list]:
    buffer = []
    for item in iterable:
        buffer.append(item)
        if len(buffer) == size:
            yield buffer
            buffer = []
    if buffer:
        yield buffer


def batch(iterable: Iterable, size: int) -> Iterator[list]:
    if size <= 0:
        raise ValueError("Размер пакета должен быть положительным")
    return _batch(iterable, size)


# Сравнение памяти

def make_lines(count: int) -> Iterator[str]:
    for i in range(count):
        yield str(i % 100)


def lazy_total(count: int) -> float:
    lines = make_lines(count)
    numbers = read_measurements(lines)
    filtered = filter_range(numbers, 0, 1000)
    averages = moving_average(filtered, 3)
    return sum(averages)


def eager_total(count: int) -> float:
    lines = list(make_lines(count))
    numbers = [float(line) for line in lines if line.strip()]
    filtered = [v for v in numbers if 0 <= v <= 1000]
    averages = [sum(filtered[i:i + 3]) / 3 for i in range(len(filtered) - 2)]
    return sum(averages)


def peak_memory(func: Callable[[int], float], count: int) -> tuple[float, int]:
    tracemalloc.start()
    result = func(count)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return result, peak


if __name__ == "__main__":
    raw_lines = ["10.0", "", "12.5", "100.0", "11.5", "13.0", "9.5"]

    # Конвейер: next(), остаток, повторный обход, новый конвейер
    pipeline = build_pipeline(raw_lines)
    print("Первые два значения:", next(pipeline), next(pipeline))
    print("Оставшиеся:", list(pipeline))
    print("Исчерпанный генератор:", list(pipeline))
    print("Новый конвейер:", list(build_pipeline(raw_lines)))

    # Некорректное окно и неизменность исходных данных
    try:
        moving_average(raw_lines, 0)
    except ValueError as error:
        print("Ошибка:", error)
    print("Исходные данные:", raw_lines)

    # Дополнительно
    print("\nДополнительно")
    print([x * x for x in range(1, 21) if x % 2 == 0])
    print({len(word) for word in ["a", "", "bb", "cc", "dddd"] if word})
    print({x: x * x for x in range(1, 11)})
    print(sum(x * x for x in range(1, 1_000_001)))

    # Практическое расширение
    print("\nПрактическое расширение")
    data = raw_lines * 3
    packages = batch(take(8, drop(2, build_pipeline(data))), 3)
    for number, package in enumerate(packages, 1):
        print(f"пакет {number}:", package)

    _, lazy_peak = peak_memory(lazy_total, 100_000)
    _, eager_peak = peak_memory(eager_total, 100_000)
    print(f"Память, ленивый конвейер:  {lazy_peak / 1024:.1f} КБ")
    print(f"Память, списки на этапах: {eager_peak / 1024:.1f} КБ")
