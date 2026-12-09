import time


class StepRangeIterator:
    """Итератор, хранящий текущую позицию обхода StepRange."""

    def __init__(self, start: int, stop: int, step: int) -> None:
        """Запоминает границу, шаг и начальную позицию."""
        self.stop = stop
        self.step = step
        self.current = start

    def __iter__(self) -> "StepRangeIterator":
        """Итератор возвращает сам себя."""
        return self

    def __next__(self) -> int:
        """Возвращает следующее число или возбуждает StopIteration."""
        if self.step > 0 and self.current >= self.stop:
            raise StopIteration

        if self.step < 0 and self.current <= self.stop:
            raise StopIteration

        value = self.current
        self.current += self.step
        return value


class StepRange:
    """Последовательность целых чисел с произвольным ненулевым шагом."""

    def __init__(self, start: int, stop: int, step: int = 1) -> None:
        """Проверяет шаг и сохраняет параметры диапазона."""
        if step == 0:
            raise ValueError("Шаг не может быть равен нулю")

        self.start = start
        self.stop = stop
        self.step = step

    def __iter__(self) -> StepRangeIterator:
        """Каждый раз создает новый независимый итератор."""
        return StepRangeIterator(self.start, self.stop, self.step)

    def __len__(self) -> int:
        """Вычисляет количество элементов по формуле, без перебора."""
        if self.step > 0:
            count = (self.stop - self.start + self.step - 1) // self.step
        else:
            count = (self.start - self.stop - self.step - 1) // (-self.step)
        return max(0, count)

    def __contains__(self, value: object) -> bool:
        """Проверяет принадлежность числа вычислением, без перебора."""
        if not isinstance(value, int):
            return False

        if self.step > 0:
            in_bounds = self.start <= value < self.stop
        else:
            in_bounds = self.stop < value <= self.start

        return in_bounds and (value - self.start) % self.step == 0

    def __repr__(self) -> str:
        """Возвращает строку, похожую на код создания объекта."""
        return f"StepRange({self.start}, {self.stop}, {self.step})"


def contains_by_loop(numbers: StepRange, value: int) -> tuple[bool, int]:
    """Ищет value перебором и возвращает (найдено, число сравнений)."""
    comparisons = 0
    for item in numbers:
        comparisons += 1
        if item == value:
            return True, comparisons
    return False, comparisons


def contains_by_formula(numbers: StepRange, value: int) -> tuple[bool, int]:
    """Проверяет value через __contains__ и возвращает (найдено, число сравнений)."""
    comparisons = 3
    return value in numbers, comparisons


if __name__ == "__main__":
    print("Пример из условия:")
    print(list(StepRange(2, 11, 3)))

    print("\nПроверка случаев:")
    print(list(StepRange(0, 5, 1)))
    print(list(StepRange(5, 0, -1)))
    print(list(StepRange(0, 0, 1)))
    print(list(StepRange(0, 5, -1)))

    print("\nНулевой шаг:")
    try:
        StepRange(0, 5, 0)
    except ValueError as error:
        print("Ошибка:", error)

    print("\nПовторный обход:")
    numbers = StepRange(2, 11, 3)
    print(list(numbers))
    print(list(numbers))

    print("\nДва независимых итератора:")
    r = StepRange(0, 10, 3)
    a = iter(r)
    b = iter(r)
    print("старт:", "a.current =", a.current, "b.current =", b.current)

    print("next(a) ->", next(a), "| a.current =", a.current, "b.current =", b.current)
    print("next(b) ->", next(b), "| a.current =", a.current, "b.current =", b.current)
    print("next(a) ->", next(a), "| a.current =", a.current, "b.current =", b.current)
    print("next(a) ->", next(a), "| a.current =", a.current, "b.current =", b.current)
    print("next(b) ->", next(b), "| a.current =", a.current, "b.current =", b.current)
    print("next(a) ->", next(a), "| a.current =", a.current, "b.current =", b.current)
    print("next(b) ->", next(b), "| a.current =", a.current, "b.current =", b.current)

    try:
        next(a)
    except StopIteration:
        print("next(a) -> StopIteration: итератор a исчерпан, b.current =", b.current)

    # Практическое расширение
    print("\nПрактическое расширение:")
    r = StepRange(2, 11, 3)
    print(repr(r), "->", list(r))
    print("len:", len(r), len(StepRange(10, 0, -2)), len(StepRange(0, 5, -1)))
    print("in:", 8 in r, 7 in r, 14 in r, 4 in StepRange(10, 0, -2))

    print("\nСравнение числа сравнений (ищем последний элемент):")
    small = StepRange(0, 1_000, 1)
    medium = StepRange(0, 100_000, 1)
    big = StepRange(0, 10_000_000, 1)
    print("1 000:      формула", contains_by_formula(small, 999), " перебор", contains_by_loop(small, 999))
    print("100 000:    формула", contains_by_formula(medium, 99_999), " перебор", contains_by_loop(medium, 99_999))
    print("10 000 000: формула", contains_by_formula(big, 9_999_999), " перебор", contains_by_loop(big, 9_999_999))

    print("\nЗамер времени (ищем последний элемент):")
    previous_loop_time = None
    for size in [1_000, 100_000, 10_000_000]:
        numbers = StepRange(0, size, 1)
        target = size - 1

        start_time = time.perf_counter()
        contains_by_formula(numbers, target)
        formula_time = time.perf_counter() - start_time

        start_time = time.perf_counter()
        contains_by_loop(numbers, target)
        loop_time = time.perf_counter() - start_time

        print(f"{size:>10}: формула {formula_time:.7f} с, перебор {loop_time:.7f} с")
        print(f"            перебор медленнее в {loop_time / formula_time:.0f} раз")
        if previous_loop_time is not None:
            print(f"            время перебора выросло в {loop_time / previous_loop_time:.0f} раз")
        previous_loop_time = loop_time