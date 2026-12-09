# Лабораторная работа № 4. Итераторы, генераторы и объектная модель Python

**Подготовил:** Тихонов Лев

---

## Цель работы
Понять механизмы, лежащие в основе цикла `for`, научиться создавать ленивые последовательности и проектировать собственные типы, поддерживающие стандартные протоколы Python.

---

## Задачи
- различать iterable и iterator;
- применять `iter()`, `next()` и протокол `StopIteration`;
- создавать собственные итераторы и генераторы;
- объяснять ленивое выполнение и одноразовость генератора;
- использовать list-, set- и dict-comprehension;
- проектировать классы с осмысленной ответственностью;
- применять композицию и наследование;
- использовать `dataclass`, `@property`, `@classmethod` и `@staticmethod`;
- реализовывать специальные методы Python Data Model;
- создавать пользовательский объект, совместимый со стандартными функциями Python.

---

## Задание 1. Протокол итерации



### 1.1 Исследование стартового кода

Запустить код, добавить четвёртый вызов `next()`, зафиксировать ошибку и закомментировать эту строку.

```python
values = [10, 20, 30]
iterator = iter(values)

print(iterator is values)
print(iter(iterator) is iterator)
print(next(iterator))
print(next(iterator))
print(next(iterator))
# print(next(iterator))
```

**Вывод программы:**

```text
False
True
10
20
30
```

**Вывод при четвёртом `next()`:**

```text
Traceback (most recent call last):
  File "task_1.py", line 9, in <module>
    print(next(iterator))
StopIteration
```

- `iterator is values` → `False`: `iter()` создаёт новый объект-итератор, а не возвращает сам список.
- `iter(iterator) is iterator` → `True`: итератор при вызове `iter()` возвращает сам себя.
- Каждый `next()` выдаёт следующий элемент.
- Когда элементы закончились, `next()` возбуждает `StopIteration`. Это сигнал конца данных.

### 1.2 Реализация функции `consume`

Собрать элементы любого iterable в список без цикла `for` и без `list()`, только через `iter()` и `next()`.

```python
def consume(iterable) -> list:
    iterator = iter(iterable)
    result = []
    while True:
        try:
            item = next(iterator)
        except StopIteration:
            break
        result.append(item)
    return result
```

**Как работает:**

1. `iter()` получает итератор из объекта.
2. В бесконечном цикле `next()` берёт по одному элементу и добавляет его в список.
3. Когда возникает `StopIteration`, цикл завершается через `break`.

Так устроен цикл `for` внутри Python.

### 1.4. Проверка функции `consume`

```python
print(consume([1, 2, 3]))
print(consume((1, 2, 3)))
print(consume("abc"))
print(consume(range(5)))

it = iter([1, 2, 3, 4, 5])
next(it)
next(it)
print(consume(it))
```

**Вывод программы:**

```text
[1, 2, 3]
[1, 2, 3]
['a', 'b', 'c']
[0, 1, 2, 3, 4]
[3, 4, 5]
```

Функция работает со списком, кортежем, строкой и `range`. Частично использованный итератор продолжает с того места, где остановился: первые два элемента уже забраны, поэтому получаем `[3, 4, 5]`.

### Повторный обход списка и итератора

```python
values = [1, 2, 3]
print(consume(values))
print(consume(values))

it = iter(values)
print(consume(it))
print(consume(it))
```

**Вывод программы:**

```text
[1, 2, 3]
[1, 2, 3]
[1, 2, 3]
[]
```

**Почему результаты отличаются:**

- Список при каждом вызове `iter()` создаёт **новый** итератор, который стоит в начале. Поэтому список можно обходить сколько угодно раз.
- Итератор при вызове `iter()` возвращает **сам себя**. После первого обхода он уже дошёл до конца и назад не перематывается, поэтому второй обход даёт `[]`. Итератор одноразовый.

### Практическое расширение

Написать свои аналоги `enumerate()` и `zip()`, которые работают с любыми iterable.

### `my_enumerate`

```python
def my_enumerate(iterable, start=0):
    iterator = iter(iterable)
    index = start
    while True:
        try:
            item = next(iterator)
        except StopIteration:
            return
        yield index, item
        index += 1
```

Это генератор: он по одному выдаёт пары `(индекс, элемент)`. При `StopIteration` он завершается через `return`.

### `my_zip`

```python
def my_zip(first, second):
    it1 = iter(first)
    it2 = iter(second)
    while True:
        try:
            a = next(it1)
            b = next(it2)
        except StopIteration:
            return
        yield a, b
```

Он берёт по элементу из каждого источника и выдаёт их парой. Как только один источник закончился, генератор завершается, то есть останавливается по самому короткому источнику.

### Проверка

```python
print(list(my_enumerate("aab")))
print(list(my_enumerate([[1], [2]], 1)))
print(list(my_zip([1, 2, 3], "ab")))
print(list(my_enumerate(x * x for x in range(4))))
print(list(my_zip((x for x in range(5)), "xyz")))
```

**Вывод программы:**

```text
[(0, 'a'), (1, 'a'), (2, 'b')]
[(1, [1]), (2, [2])]
[(1, 'a'), (2, 'b')]
[(0, 0), (1, 1), (2, 4), (3, 9)]
[(0, 'x'), (1, 'y'), (2, 'z')]
```

Обе функции работают со списками, строками и генераторами. `my_zip` останавливается на самом коротком источнике.

### Вопросы для анализа

**1. Что должен возвращать `iter()` для итерируемого объекта?**

Новый объект-итератор, который стоит в начале последовательности. У него есть методы `__next__()` и `__iter__()`.

**2. Что должен делать `next()` после исчерпания данных?**

Возбуждать исключение `StopIteration`, причём при каждом следующем вызове тоже.

**3. Почему итератор возвращает себя при вызове `iter(iterator)`?**

Чтобы итератор можно было использовать везде, где ожидается iterable: в `for`, `list()`, `zip()` и т.д. Все они сначала вызывают `iter()`, и итератор просто отдаёт себя.


## Задание 2. Собственный итератор


### 2.1 Реализация итератора

Создание класса, который хранит текущую позицию и по одному выдаёт числа.

```python
class StepRangeIterator:

    def __init__(self, start: int, stop: int, step: int) -> None:
        self.stop = stop
        self.step = step
        self.current = start

    def __iter__(self) -> "StepRangeIterator":
        return self

    def __next__(self) -> int:
        if self.step > 0 and self.current >= self.stop:
            raise StopIteration

        if self.step < 0 and self.current <= self.stop:
            raise StopIteration

        value = self.current
        self.current += self.step
        return value
```

1. `__init__` запоминает границу, шаг и начальную позицию `current`.
2. `__iter__` возвращает сам итератор.
3. `__next__` сначала проверяет, не достигнут ли конец:
   - при `step > 0` конец, когда `current >= stop`;
   - при `step < 0` конец, когда `current <= stop`.
4. Если конец не достигнут, возвращает текущее значение и сдвигает `current` на `step`.

### 2.2 Реализация итерируемого объекта

Создание класса, который хранит параметры диапазона, проверяет шаг и создаёт итераторы.

```python
class StepRange:

    def __init__(self, start: int, stop: int, step: int = 1) -> None:
        if step == 0:
            raise ValueError("Шаг не может быть равен нулю")

        self.start = start
        self.stop = stop
        self.step = step

    def __iter__(self) -> StepRangeIterator:
        return StepRangeIterator(self.start, self.stop, self.step)
```


- нулевой шаг отклоняется через `ValueError`;
- хранятся только три числа, список значений не создаётся;
- `__iter__` каждый раз возвращает **новый** итератор.

### Проверка работы

```python
print(list(StepRange(2, 11, 3)))

print(list(StepRange(0, 5, 1)))
print(list(StepRange(5, 0, -1)))
print(list(StepRange(0, 0, 1)))
print(list(StepRange(0, 5, -1)))

try:
    StepRange(0, 5, 0)
except ValueError as error:
    print("Ошибка:", error)

numbers = StepRange(2, 11, 3)
print(list(numbers))
print(list(numbers))
```

**Вывод программы:**

```text
[2, 5, 8]
[0, 1, 2, 3, 4]
[5, 4, 3, 2, 1]
[]
[]
Ошибка: Шаг не может быть равен нулю
[2, 5, 8]
[2, 5, 8]
```

**Вывод:**
- положительный и отрицательный шаги работают правильно;
- `StepRange(0, 0, 1)` пуст, потому что сразу `0 >= 0`;
- `StepRange(0, 5, -1)` пуст, потому что идти вниз от 0 до 5 невозможно;
- нулевой шаг отклоняется с понятным сообщением;
- повторный обход даёт тот же результат, так как каждый раз создаётся новый итератор.

### Два независимых итератора

```python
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
```

**Вывод программы:**

```text
старт: a.current = 0 b.current = 0
next(a) -> 0 | a.current = 3 b.current = 0
next(b) -> 0 | a.current = 3 b.current = 3
next(a) -> 3 | a.current = 6 b.current = 3
next(a) -> 6 | a.current = 9 b.current = 3
next(b) -> 3 | a.current = 9 b.current = 6
next(a) -> 9 | a.current = 12 b.current = 6
next(b) -> 6 | a.current = 12 b.current = 9
next(a) -> StopIteration: итератор a исчерпан, b.current = 9
```

### Схема состояния итераторов

| Шаг | Действие | Результат | `a.current` | `b.current` |
|---|---|---|---|---|
| 0 | создание `a` и `b` | — | 0 | 0 |
| 1 | `next(a)` | 0 | 3 | 0 |
| 2 | `next(b)` | 0 | 3 | 3 |
| 3 | `next(a)` | 3 | 6 | 3 |
| 4 | `next(a)` | 6 | 9 | 3 |
| 5 | `next(b)` | 3 | 9 | 6 |
| 6 | `next(a)` | 9 | 12 | 6 |
| 7 | `next(b)` | 6 | 12 | 9 |
| 8 | `next(a)` | `StopIteration` | 12 | 9 |

```text
r ──► StepRange { start = 0, stop = 10, step = 3 }
        │
        ├─ iter(r) ──► a: StepRangeIterator { current = 12 }  — исчерпан
        └─ iter(r) ──► b: StepRangeIterator { current = 9 }   — ещё работает
```

**Вывод:** у каждого итератора свой `current`. Когда двигается `a`, значение `b.current` не меняется, и наоборот. Итератор `a` уже закончился, а `b` ещё может выдать `9`.

Последний `next(a)` обёрнут в `try/except`: класс сообщает о конце через `raise StopIteration`, а при ручном вызове `next()` это исключение нужно поймать самому, иначе программа завершится с ошибкой.

### Практическое расширение

Добавить к `StepRange` методы `__len__()`, `__contains__()` и `__repr__()`. Проверка принадлежности должна выполняться вычислением, без полного перебора диапазона. После этого сравнить число операций при проверке через собственный `__contains__()` и через явный последовательный обход большого диапазона.

#### Методы `__len__`, `__contains__`, `__repr__`

```python
def __len__(self) -> int:
    if self.step > 0:
        count = (self.stop - self.start + self.step - 1) // self.step
    else:
        count = (self.start - self.stop - self.step - 1) // (-self.step)
    return max(0, count)

def __contains__(self, value: object) -> bool:
    if not isinstance(value, int):
        return False

    if self.step > 0:
        in_bounds = self.start <= value < self.stop
    else:
        in_bounds = self.stop < value <= self.start

    return in_bounds and (value - self.start) % self.step == 0

def __repr__(self) -> str:
    return f"StepRange({self.start}, {self.stop}, {self.step})"
```

- `__len__` считает количество элементов формулой, без перебора: расстояние от `start` до `stop` делится на шаг с округлением вверх. Для положительного шага это `(stop - start + step - 1) // step`, для отрицательного симметричная формула. `max(0, count)` превращает отрицательный результат у пустых диапазонов в `0`: Python не разрешает `__len__` возвращать отрицательное число;
- `__contains__` проверяет два условия. Первое: число лежит в границах диапазона (`start <= value < stop` для шага вверх, `stop < value <= start` для шага вниз). Второе: число попадает «на шаг», то есть `(value - start) % step == 0`. Любой элемент диапазона имеет вид `start + k * step`, поэтому разность `value - start` должна делиться на `step` без остатка. Проверка `isinstance` нужна, чтобы нецелое значение вроде строки просто давало `False`;
- `__repr__` возвращает строку, похожую на код создания объекта. Без неё `print(r)` показал бы адрес объекта в памяти.

Ни один из методов не перебирает элементы и не создаёт список, поэтому работают они за постоянное время.

#### Проверка методов

```python
r = StepRange(2, 11, 3)
print(repr(r), "->", list(r))
print("len:", len(r), len(StepRange(10, 0, -2)), len(StepRange(0, 5, -1)))
print("in:", 8 in r, 7 in r, 14 in r, 4 in StepRange(10, 0, -2))
```

**Вывод:**

```text
StepRange(2, 11, 3) -> [2, 5, 8]
len: 3 5 0
in: True False False True
```

**Вывод:**
- `repr` показывает, как создать такой же объект;
- длины совпадают с реальным числом элементов: `[2, 5, 8]` даёт 3, диапазон `10, 8, 6, 4, 2` даёт 5, пустой диапазон даёт 0;
- `8 in r` истинно, потому что 8 в границах и `(8 - 2) % 3 == 0`;
- `7 in r` ложно: число в границах, но не попадает на шаг (`5 % 3 == 2`);
- `14 in r` ложно: `(14 - 2) % 3 == 0`, но число вышло за границу `stop = 11`;
- `4 in StepRange(10, 0, -2)` истинно: проверка работает и с отрицательным шагом.

#### Сравнение числа операций

Проверить принадлежность последнего элемента диапазона двумя способами и сравнить, сколько сравнений делает каждый. Последний элемент выбран специально: это худший случай для перебора, ему приходится пройти весь диапазон.

```python
def contains_by_loop(numbers: StepRange, value: int) -> tuple[bool, int]:
    comparisons = 0
    for item in numbers:
        comparisons += 1
        if item == value:
            return True, comparisons
    return False, comparisons


def contains_by_formula(numbers: StepRange, value: int) -> tuple[bool, int]:
    comparisons = 3
    return value in numbers, comparisons
```

- `contains_by_loop` обходит диапазон по одному элементу, считает каждое сравнение и возвращает пару `(найдено, число сравнений)`;
- `contains_by_formula` использует собственный `__contains__`. Число сравнений у него всегда одинаково: две проверки границ и одна проверка остатка, всего три.

```python
small = StepRange(0, 1_000, 1)
medium = StepRange(0, 100_000, 1)
big = StepRange(0, 10_000_000, 1)
print("1 000:      формула", contains_by_formula(small, 999), " перебор", contains_by_loop(small, 999))
print("100 000:    формула", contains_by_formula(medium, 99_999), " перебор", contains_by_loop(medium, 99_999))
print("10 000 000: формула", contains_by_formula(big, 9_999_999), " перебор", contains_by_loop(big, 9_999_999))
```

**Вывод:**

```text
1 000:      формула (True, 3)  перебор (True, 1000)
100 000:    формула (True, 3)  перебор (True, 100000)
10 000 000: формула (True, 3)  перебор (True, 10000000)
```

| Размер диапазона | Сравнений через `__contains__` | Сравнений через перебор |
|---|---|---|
| 1 000 | 3 | 1 000 |
| 100 000 | 3 | 100 000 |
| 10 000 000 | 3 | 10 000 000 |

#### Доказательство, что перебор работает дольше

Число сравнений показывает объём работы, но не время. Чтобы подтвердить, что большее число операций действительно означает более долгую работу, время обоих способов измерено через `time.perf_counter()`. Для каждого размера замеряются обе проверки, а также вычисляется, во сколько раз перебор медленнее и во сколько раз его время выросло по сравнению с предыдущим размером.

```python
import time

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
```

**Вывод:**

```text
      1000: формула 0.0000054 с, перебор 0.0001008 с
            перебор медленнее в 19 раз
    100000: формула 0.0000020 с, перебор 0.0101800 с
            перебор медленнее в 4968 раз
            время перебора выросло в 101 раз
  10000000: формула 0.0000011 с, перебор 1.0901655 с
            перебор медленнее в 1038253 раз
            время перебора выросло в 107 раз
```

| Размер диапазона | Время `__contains__` | Время перебора | Перебор медленнее |
|---|---|---|---|
| 1 000 | 0.0000054 с | 0.0001008 с | в 19 раз |
| 100 000 | 0.0000020 с | 0.0101800 с | в 4 968 раз |
| 10 000 000 | 0.0000011 с | 1.0901655 с | в 1 038 253 раза |

Точные значения времени зависят от компьютера и меняются от запуска к запуску, но закономерность одна и та же.

**Почему перебор работает дольше:**
- на каждом из `n` элементов выполняется целая цепочка действий: вызов метода `__next__`, две проверки границы, сложение `current + step`, создание нового числа, возврат значения, сравнение `item == value` и увеличение счётчика. Для последнего элемента всё это повторяется 10 000 000 раз;
- формула выполняет несколько арифметических действий один раз: две проверки границ, вычитание и остаток от деления. Число действий не зависит от размера диапазона;
- вычисление через `__contains__` возможно только потому, что элементы `StepRange` подчиняются простому правилу `start + k * step`. Принадлежность проверяется арифметикой, а не поиском.

### Вопросы для анализа

**1. Почему состояние обхода лучше хранить в отдельном объекте?**
Тогда сам диапазон не меняется при обходе. Его можно обходить сколько угодно раз, а несколько итераторов работают независимо друг от друга.

**2. Что произойдёт, если `__iter__()` всегда будет возвращать один и тот же изменяемый итератор?**
Второй обход сразу окажется пустым, потому что итератор уже в конце. А два «разных» итератора на самом деле будут одним объектом и начнут забирать элементы друг у друга.

**3. Сколько памяти относительно числа элементов требует `StepRange`?**
O(1), то есть константу. Хранятся только три числа (`start`, `stop`, `step`), сколько бы элементов ни было в диапазоне. Значения вычисляются по одному в момент обхода


## Задание 3. Генераторы и ленивый конвейер


### Реализация генераторов

Создаем три генератора, каждый выдаёт данные через `yield`, без промежуточных списков.

```python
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
```

**Как работает:**
- `read_measurements` пропускает пустые строки (`line.strip()` у них пустой) и превращает остальные в `float`.
- `filter_range` пропускает только значения из закрытого диапазона, границы входят.
- `_moving_average` хранит окно в `deque(maxlen=window_size)`. Старые элементы выпадают сами. Среднее выдаётся, когда окно заполнено.
- `moving_average` — обычная функция-обёртка. Тело генератора не запускается до первого `next()`, поэтому проверку размера окна вынесли в обёртку: ошибка возникает сразу при вызове, а не позже.

### Сборка конвейера

```python
def build_pipeline(lines: Iterable[str]) -> Iterator[float]:
    numbers = read_measurements(lines)
    filtered = filter_range(numbers, 5.0, 50.0)
    return moving_average(filtered, 2)
```

Каждый генератор получает на вход предыдущий. При создании конвейера ничего не вычисляется. Значения считаются только по запросу, по одному, и проходят через все этапы по цепочке.

Схема для данных `["10.0", "", "12.5", "100.0", "11.5", "13.0", "9.5"]` (диапазон 5–50, окно 2):

### Проверка конвейера

```python
raw_lines = ["10.0", "", "12.5", "100.0", "11.5", "13.0", "9.5"]

pipeline = build_pipeline(raw_lines)
print("Первые два значения:", next(pipeline), next(pipeline))
print("Оставшиеся:", list(pipeline))
print("Исчерпанный генератор:", list(pipeline))
print("Новый конвейер:", list(build_pipeline(raw_lines)))

try:
    moving_average(raw_lines, 0)
except ValueError as error:
    print("Ошибка:", error)
print("Исходные данные:", raw_lines)
```

**Вывод программы:**

```text
Первые два значения: 11.25 12.0
Оставшиеся: [12.25, 11.25]
Исчерпанный генератор: []
Новый конвейер: [11.25, 12.0, 12.25, 11.25]
Ошибка: Размер окна должен быть положительным
Исходные данные: ['10.0', '', '12.5', '100.0', '11.5', '13.0', '9.5']
```

- два вызова `next()` забрали первые два значения, `list()` забрал остаток;
- исчерпанный генератор пуст: он одноразовый, назад не перематывается;
- чтобы обойти данные ещё раз, нужно создать новый конвейер, он снова выдаёт все четыре значения;
- некорректный размер окна отклоняется с понятным сообщением;
- исходный список не изменился, генераторы только читают его.

### Дополнительно

Создание списка, множества, словаря и генераторного выражение.

```python
print([x * x for x in range(1, 21) if x % 2 == 0])
print({len(word) for word in ["a", "", "bb", "cc", "dddd"] if word})
print({x: x * x for x in range(1, 11)})
print(sum(x * x for x in range(1, 1_000_001)))
```

**Вывод:**

```text
[4, 16, 36, 64, 100, 144, 196, 256, 324, 400]
{1, 2, 4}
{1: 1, 2: 4, 3: 9, 4: 16, 5: 25, 6: 36, 7: 49, 8: 64, 9: 81, 10: 100}
333333833333500000
```

- список квадратов чётных чисел: условие `if x % 2 == 0` оставляет только чётные;
- множество длин: условие `if word` отбрасывает пустые строки, повторяющиеся длины (`bb` и `cc`) хранятся один раз;
- словарь `число: квадрат` для чисел от 1 до 10;
- генераторное выражение (без квадратных скобок, внутри `sum`) считает сумму квадратов миллиона чисел, не создавая список.

**Различие между включением и генераторным выражением:**

| | Включение `[x * x for ...]` | Генераторное выражение `(x * x for ...)` |
|---|---|---|
| Время вычисления | все элементы считаются сразу, при создании | элементы считаются по одному, по запросу |
| Память | хранит все элементы, растёт вместе с данными | хранит только текущее состояние, почти не занимает памяти |
| Повторный обход | можно обходить много раз | одноразовое, после обхода пусто |
| Когда использовать | результат нужен целиком или многократно | данные нужно обработать один раз, особенно если их много |

### Практическое расширение

#### Генераторы `take`, `drop`, `batch`

```python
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
```

- `take` выдаёт первые `n` элементов и сразу завершается. Проверка стоит после `yield`, поэтому лишний элемент из источника не читается.
- `drop` просматривает элементы по очереди, первые `n` отбрасывает, остальные выдаёт.
- `batch` копит элементы в небольшой буфер размером не больше `size`. Когда буфер заполнился, он выдаётся, и начинается новый. Неполный остаток выдаётся в конце.
- Весь входной источник ни в одной из функций в список не превращается. Работают они с любыми iterable.

#### Пакеты из конвейера

```python
data = raw_lines * 3
packages = batch(take(8, drop(2, build_pipeline(data))), 3)
for number, package in enumerate(packages, 1):
    print(f"пакет {number}:", package)
```

**Вывод:**

```text
пакет 1: [12.25, 11.25, 9.75]
пакет 2: [11.25, 12.0, 12.25]
пакет 3: [11.25, 9.75]
```

**Как читается цепочка:**
1. `build_pipeline(data)` выдаёт 14 скользящих средних (данные утроены, чтобы значений хватало).
2. `drop(2, ...)` пропускает первые два.
3. `take(8, ...)` берёт следующие восемь.
4. `batch(..., 3)` режет их на пакеты по три. Последний пакет неполный.

#### Сравнение памяти через `tracemalloc`

Сравниваются два варианта одного и того же расчёта на 100 000 чисел:
- `lazy_total` — конвейер из генераторов, данные идут по одному;
- `eager_total` — на каждом этапе создаётся новый список из 100 000 элементов.

```python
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
```

`make_lines` лениво создаёт входные данные, чтобы источник не занимал память заранее. `peak_memory` запускает функцию под `tracemalloc` и возвращает пик памяти в байтах.

```python
_, lazy_peak = peak_memory(lazy_total, 100_000)
_, eager_peak = peak_memory(eager_total, 100_000)
print(f"Память, ленивый конвейер:  {lazy_peak / 1024:.1f} КБ")
print(f"Память, списки на этапах: {eager_peak / 1024:.1f} КБ")
```

**Вывод:**

```text
Память, ленивый конвейер:  2.3 КБ
Память, списки на этапах: 12005.6 КБ
```

| Вариант | Пик памяти |
|---|---|
| Ленивый конвейер | 2.3 КБ |
| Списки на каждом этапе | 12005.6 КБ |

**Вывод:** ленивый конвейер использует примерно в 5000 раз меньше памяти. Он хранит только текущий элемент и окно из трёх чисел, поэтому его память не зависит от объёма данных. Вариант со списками держит в памяти несколько списков по 100 000 элементов одновременно, и расход растёт вместе с данными.


## Задание 4. Модель предметной области


### Реализация класса `Submission`

Оформить сдачу как `dataclass` с полями `student_id`, `laboratory_id`, `attempt`, `score`, `comment` и проверить инварианты в `__post_init__()`.

```python
@dataclass
class Submission:
    student_id: str
    laboratory_id: str
    attempt: int
    score: float
    comment: str = ""

    def __post_init__(self) -> None:
        if self.student_id == "" or self.laboratory_id == "":
            raise ValueError("Идентификаторы не могут быть пустыми")
        if self.attempt <= 0:
            raise ValueError("Номер попытки должен быть положительным")
        if self.score < 0 or self.score > 100:
            raise ValueError("Результат должен быть от 0 до 100")
```

- `@dataclass` сам создаёт `__init__`, `__repr__` и `__eq__` по списку полей;
- поле `comment` имеет значение по умолчанию, поэтому стоит последним;
- `__post_init__` вызывается сразу после создания объекта и проверяет три инварианта: идентификаторы не пустые, попытка положительная, результат от 0 до 100;
- при нарушении выбрасывается `ValueError`, и объект не создаётся, поэтому существующий `Submission` всегда корректен.

### Реализация класса `Student`

Хранить идентификатор, имя и приватный список работ, посчитать средний балл и лучший результат, поддержать `len()`, обход и два текстовых представления.

```python
class Student:
    def __init__(self, student_id: str, name: str) -> None:
        if not Student.is_valid_student_id(student_id):
            raise ValueError("Некорректный идентификатор студента")
        self.student_id = student_id
        self.name = name
        self._submissions: list[Submission] = []

    @classmethod
    def from_full_name(cls, student_id: str, full_name: str) -> "Student":
        name = full_name.strip().title()
        return cls(student_id, name)

    @staticmethod
    def is_valid_student_id(student_id: str) -> bool:
        return student_id.isalnum()

    def add_submission(self, submission: Submission) -> None:
        self._submissions.append(submission)

    @property
    def submissions(self) -> tuple[Submission, ...]:
        return tuple(self._submissions)

    @property
    def average_score(self) -> float:
        if len(self._submissions) == 0:
            return 0.0
        total = 0
        for item in self._submissions:
            total += item.score
        return total / len(self._submissions)

    def best_score(self, laboratory_id: str) -> float:
        best = 0.0
        for item in self._submissions:
            if item.laboratory_id == laboratory_id and item.score > best:
                best = item.score
        return best

    def sorted_submissions(self) -> list[Submission]:
        return sorted(self._submissions, key=submission_sort_key)

    def __len__(self) -> int:
        return len(self._submissions)

    def __iter__(self) -> Iterator[Submission]:
        return iter(self._submissions)

    def __str__(self) -> str:
        return (
            f"{self.name} (ID: {self.student_id}), "
            f"работ: {len(self)}, средний балл: {self.average_score:.1f}"
        )

    def __repr__(self) -> str:
        return f"Student(student_id={self.student_id!r}, name={self.name!r})"
```

- `self._submissions` — внутренний список. Подчёркивание означает «снаружи не трогать»;
- свойство `submissions` возвращает кортеж-копию, поэтому изменить внутренний список снаружи нельзя;
- `average_score` — свойство, вызывается без скобок и всегда считается по актуальному списку; при отсутствии работ возвращает `0.0`, чтобы не делить на ноль;
- `best_score` ищет максимальный балл по нужной лабораторной, при отсутствии попыток возвращает `0.0`;
- `__len__` даёт число попыток, `__iter__` позволяет обходить работы циклом `for`;
- `__str__` — читаемая строка для человека, `__repr__` — однозначная строка для отладки, по ней видно, как создать такой же объект.

### Реализация класса `Course`

Хранить студентов по идентификатору, принимать сдачи, строить рейтинг и поддержать `in`, `len()` и обход.

```python
def get_average_score(student: Student) -> float:
    return student.average_score

class Course:
    def __init__(self) -> None:
        self._students: dict[str, Student] = {}

    def add_student(self, student: Student) -> None:
        if student.student_id in self._students:
            raise ValueError("Студент с таким идентификатором уже есть")
        self._students[student.student_id] = student

    def get_student(self, student_id: str) -> Student:
        return self._students[student_id]

    def submit(
        self,
        student_id: str,
        laboratory_id: str,
        score: float,
        comment: str = "",
    ) -> Submission:
        student = self.get_student(student_id)
        attempt = 1
        for item in student:
            if item.laboratory_id == laboratory_id:
                attempt += 1
        submission = Submission(student_id, laboratory_id, attempt, score, comment)
        student.add_submission(submission)
        return submission

    def top_students(self, limit: int = 3) -> list[Student]:
        ranked = sorted(self._students.values(), key=get_average_score, reverse=True)
        return ranked[:limit]

    def __contains__(self, student_id: str) -> bool:
        return student_id in self._students

    def __len__(self) -> int:
        return len(self._students)

    def __iter__(self) -> Iterator[Student]:
        return iter(self._students.values())
```

- внутри лежит словарь `{student_id: Student}`, поэтому поиск студента по идентификатору быстрый;
- `add_student` не даёт зарегистрировать двух студентов с одним идентификатором;
- `get_student` возвращает студента по идентификатору, для неизвестного идентификатора словарь выбросит `KeyError`;
- `submit` находит студента, сам вычисляет номер попытки (число прежних попыток по этой лабораторной плюс один), создаёт `Submission` и добавляет его студенту. Если данные некорректны, `Submission` не создастся, и у студента ничего не изменится;
- `top_students` сортирует студентов по среднему баллу по убыванию и берёт первые `limit` (по умолчанию 3). `sorted` создаёт новый список и словарь не меняет;
- `__contains__` проверяет наличие идентификатора, `__len__` возвращает число студентов, `__iter__` обходит самих студентов.

### Альтернативный конструктор, статический метод, сравнение и сортировка

Добавить `Student.from_full_name()`, статический метод проверки идентификатора, сравнение `Submission` по содержимому и сортировку работ без изменения исходного порядка.

```python
def submission_sort_key(submission: Submission) -> tuple[int, float]:
    return (submission.attempt, submission.score)


class Student:
    @classmethod
    def from_full_name(cls, student_id: str, full_name: str) -> "Student":
        name = full_name.strip().title()
        return cls(student_id, name)

    @staticmethod
    def is_valid_student_id(student_id: str) -> bool:
        return student_id.isalnum()

    def sorted_submissions(self) -> list[Submission]:
        return sorted(self._submissions, key=submission_sort_key)
```

- `@classmethod` получает класс `cls` и создаёт объект через `cls(...)`. Имя очищается от лишних пробелов по краям и приводится к виду «Иван Петров»;
- `@staticmethod` не использует ни `self`, ни `cls`, это обычная функция внутри класса. Идентификатор корректен, если он непустой и состоит только из букв и цифр. Эта проверка используется в `__init__`;
- сравнение `Submission` по содержимому не потребовало кода: `@dataclass` создаёт `__eq__`, который сравнивает все поля. Оператор `==` сравнивает содержимое, а `is` проверяет, один ли это объект;
- `sorted_submissions` использует `sorted`, который возвращает **новый** список, а не `list.sort`, который менял бы список на месте. Ключ сортировки — кортеж `(попытка, результат)`: сначала по номеру попытки, при равных попытках по результату.

### Демонстрационный сценарий

```python
if __name__ == "__main__":
    # Создание курса, студентов и сдач
    course = Course()
    course.add_student(Student("1", "Анна Петрова"))
    course.add_student(Student.from_full_name("2", "  борис сидоров "))
    course.submit("1", "lab_01", 90)
    course.submit("1", "lab_01", 95, "Исправила")
    course.submit("2", "lab_01", 70)

    # len(), in и обход
    print("len(course):", len(course))
    print("'1' in course:", "1" in course)
    print("'99' in course:", "99" in course)
    for student in course:
        print(student)

    anna = course.get_student("1")
    print("len(anna):", len(anna))
    for item in anna:
        print(item)
    print("Средний балл:", anna.average_score)
    print("Лучший по lab_01:", anna.best_score("lab_01"))
    print(repr(anna))

    print("Лучший студент:", course.top_students(1)[0].name)

    # Некорректные данные
    try:
        course.submit("1", "lab_01", 150)
    except ValueError as error:
        print("Ошибка:", error)

    # Защита внутреннего списка
    try:
        anna.submissions.append("мусор")
    except AttributeError as error:
        print("Ошибка:", error)

    # Статический метод
    print(Student.is_valid_student_id("101"), Student.is_valid_student_id(""))

    # Сравнение и сортировка
    first = Submission("1", "lab_01", 1, 90)
    second = Submission("1", "lab_01", 1, 90)
    print("first == second:", first == second)

    other = Student("3", "Олег Орлов")
    other.add_submission(Submission("3", "lab_01", 2, 85))
    other.add_submission(Submission("3", "lab_02", 1, 70))
    other.add_submission(Submission("3", "lab_01", 1, 60))
    for item in other.sorted_submissions():
        print("Отсортировано:", item.laboratory_id, item.attempt, item.score)
    for item in other:
        print("Исходный порядок:", item.laboratory_id, item.attempt, item.score)
```

**Вывод программы:**

```text
len(course): 2
'1' in course: True
'99' in course: False
Анна Петрова (ID: 1), работ: 2, средний балл: 92.5
Борис Сидоров (ID: 2), работ: 1, средний балл: 70.0
len(anna): 2
Submission(student_id='1', laboratory_id='lab_01', attempt=1, score=90, comment='')
Submission(student_id='1', laboratory_id='lab_01', attempt=2, score=95, comment='Исправила')
Средний балл: 92.5
Лучший по lab_01: 95
Student(student_id='1', name='Анна Петрова')
Лучший студент: Анна Петрова
Ошибка: Результат должен быть от 0 до 100
Ошибка: 'tuple' object has no attribute 'append'
True False
first == second: True
Отсортировано: lab_01 1 60
Отсортировано: lab_02 1 70
Отсортировано: lab_01 2 85
Исходный порядок: lab_01 2 85
Исходный порядок: lab_02 1 70
Исходный порядок: lab_01 1 60
```

- курс создан, студенты зарегистрированы, у Анны вторая сдача `lab_01` автоматически получила `attempt=2`;
- `len`, `in` и `for` работают с объектами `Course` и `Student`;
- рейтинг, средний балл и лучший результат считаются верно: `(90 + 95) / 2 = 92.5`;
- некорректный балл 150 отклонён, попытка изменить внутренний список через кортеж не удалась;
- `from_full_name` привёл имя `"  борис сидоров "` к виду «Борис Сидоров»;
- два `Submission` с одинаковым содержимым равны;
- отсортированный список упорядочен по попытке и баллу, а исходный порядок работ не изменился.

### Анализ архитектуры

#### Диаграмма классов

```mermaid
classDiagram
    class Submission {
        +str student_id
        +str laboratory_id
        +int attempt
        +float score
        +str comment
        +__post_init__()
    }
    class Student {
        +str student_id
        +str name
        -list _submissions
        +submissions
        +average_score
        +from_full_name(student_id, full_name)$
        +is_valid_student_id(student_id)$
        +add_submission(submission)
        +best_score(laboratory_id)
        +sorted_submissions()
        +__len__()
        +__iter__()
        +__str__()
        +__repr__()
    }
    class Course {
        -dict _students
        +add_student(student)
        +get_student(student_id)
        +submit(student_id, laboratory_id, score, comment)
        +top_students(limit)
        +__contains__(student_id)
        +__len__()
        +__iter__()
    }
    Course "1" *-- "0..*" Student : содержит
    Student "1" *-- "0..*" Submission : содержит
```

#### Где используется композиция

Композиция — отношение «содержит» (has-a). В модели два таких отношения:
- `Course` содержит студентов в словаре `_students`;
- `Student` содержит свои сдачи в списке `_submissions`.

Содержащий объект управляет жизнью вложенных: `Course` решает, кого зарегистрировать, `Student` решает, какие работы добавить, и наружу отдаёт только копию.

#### Почему наследование между `Student` и `Submission` было бы некорректным

- Наследование выражает отношение «является» (is-a), а студент не является сдачей работы. Это разные сущности с разными данными и обязанностями.
- У студента много сдач, а наследование дало бы связь «один студент — одна сдача».
- Студент унаследовал бы чужие поля (`laboratory_id`, `attempt`, `score`), которые для него не имеют смысла.
- Объект `Student` нельзя подставить вместо `Submission`, значит, принцип подстановки нарушен.


#### Какие инварианты защищает каждый класс

| Класс | Инварианты |
|---|---|
| `Submission` | идентификаторы не пустые; номер попытки положительный; результат от 0 до 100 |
| `Student` | идентификатор корректный (непустая строка из букв и цифр); внутренний список работ нельзя изменить снаружи (наружу отдаётся кортеж) |
| `Course` | идентификаторы студентов уникальны; сдача создаётся только для зарегистрированного студента; номер попытки вычисляется автоматически |

#### Стандартные функции с созданными объектами

```python
print(len(course))        # 2, вызывается Course.__len__
print("1" in course)      # True, вызывается Course.__contains__
print("99" in course)     # False
for student in course:    # вызывается Course.__iter__
    print(student)        # вызывается Student.__str__

print(len(anna))          # 2, вызывается Student.__len__
for item in anna:         # вызывается Student.__iter__
    print(item)           # вызывается Submission.__repr__, созданный dataclass
```

Благодаря специальным методам объекты ведут себя как встроенные коллекции: `len()`, `in` и `for` работают без специальных вызовов.

## Задание 5. Расширяемый журнал учебного курса

#### Базовый класс `CourseEvent`

```python
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Callable, Iterator

from task_4 import Submission


class CourseEvent(ABC):
    def __init__(self) -> None:
        self.created_at = datetime.now()

    @property
    @abstractmethod
    def student_id(self) -> str:
        ...

    @abstractmethod
    def describe(self) -> str:
        ...
```

- `ABC` делает класс абстрактным: объект `CourseEvent()` создать нельзя, это шаблон с общим интерфейсом;
- `@abstractmethod` помечает то, что каждый наследник обязан реализовать: свойство `student_id` и метод `describe()`. Порядок декораторов у свойства важен: сверху `@property`, снизу `@abstractmethod`;
- поле `created_at` общее для всех событий, поэтому оно создаётся в конструкторе родителя через `datetime.now()`.

#### Наследники

```python
class SubmissionEvent(CourseEvent):
    def __init__(self, submission: Submission) -> None:
        super().__init__()
        self.submission = submission

    @property
    def student_id(self) -> str:
        return self.submission.student_id

    @property
    def score(self) -> float:
        return self.submission.score

    def describe(self) -> str:
        return (
            f"сдана работа {self.submission.laboratory_id}, "
            f"попытка {self.submission.attempt}, балл {self.submission.score}"
        )


class AttendanceEvent(CourseEvent):
    def __init__(self, student_id: str, lesson: str, present: bool = True) -> None:
        super().__init__()
        self._student_id = student_id
        self.lesson = lesson
        self.present = present

    @property
    def student_id(self) -> str:
        return self._student_id

    def describe(self) -> str:
        if self.present:
            return f"занятие «{self.lesson}»: присутствует"
        return f"занятие «{self.lesson}»: отсутствует"


class CommentEvent(CourseEvent):
    def __init__(self, student_id: str, text: str) -> None:
        super().__init__()
        self._student_id = student_id
        self.text = text

    @property
    def student_id(self) -> str:
        return self._student_id

    def describe(self) -> str:
        return f"комментарий: {self.text}"
```

- скобки `(CourseEvent)` означают наследование: каждое событие **является** `CourseEvent`;
- `super().__init__()` вызывает конструктор родителя, иначе в наследнике не появился бы `created_at`;
- каждый класс хранит только свои данные: сдача хранит объект `Submission`, посещение хранит занятие и отметку о присутствии, комментарий хранит текст;
- `SubmissionEvent` использует `Submission` из задания 4 (композиция): идентификатор студента и балл берутся из него, а не дублируются;
- `student_id` в наследниках реализован как свойство над приватным `_student_id`, потому что родитель объявил его свойством;
- каждый класс по-своему реализует `describe()`.

#### Проверка

```python
try:
    CourseEvent()
except TypeError as error:
    print("Ошибка:", error)
```

```text
Ошибка: Can't instantiate abstract class CourseEvent without an implementation for abstract methods 'describe', 'student_id'
```

Абстрактный класс нельзя создать, Python сам перечисляет нереализованные методы. Наследники реализуют их все, поэтому создаются без ошибок.

### Класс `CourseJournal`

Хранить события в порядке добавления и поддержать `len()`, обход, доступ по индексу и срезу, `__str__`, `__repr__`, генераторы выборок и метод `summary()`, не раскрывающий внутренний список.

```python
class CourseJournal:
    def __init__(self) -> None:
        self._events: list[CourseEvent] = []

    def add(self, event: CourseEvent) -> None:
        self._events.append(event)

    def events_for_student(self, student_id: str) -> Iterator[CourseEvent]:
        for event in self._events:
            if event.student_id == student_id:
                yield event

    def events_by_type(self, event_type: type) -> Iterator[CourseEvent]:
        for event in self._events:
            if isinstance(event, event_type):
                yield event

    def summary(self) -> dict:
        by_type = {}
        for event in self._events:
            name = type(event).__name__
            if name in by_type:
                by_type[name] += 1
            else:
                by_type[name] = 1
        return {"total": len(self._events), "by_type": by_type}

    def __len__(self) -> int:
        return len(self._events)

    def __iter__(self) -> Iterator[CourseEvent]:
        return iter(self._events)

    def __getitem__(self, index):
        return self._events[index]

    def __str__(self) -> str:
        return f"Журнал событий курса: {len(self)} шт."

    def __repr__(self) -> str:
        return f"CourseJournal(events={len(self)})"
```

- события хранятся в приватном списке `_events`, метод `add` добавляет в конец, поэтому порядок добавления сохраняется;
- `__len__` и `__iter__` позволяют использовать `len(journal)` и `for event in journal`;
- `__getitem__` возвращает `self._events[index]`. Одна строка обслуживает и индекс, и срез: при `journal[1:3]` в `index` приходит объект среза, а список возвращает новую копию части событий;
- `events_for_student` и `events_by_type` являются генераторами: они отдают события по одному через `yield` и не строят промежуточных списков. Для выборки по типу используется `isinstance`;
- `summary` строит и возвращает **новый** словарь с общим числом событий и числом событий каждого типа, ссылку на `_events` он не отдаёт;
- `__str__` показывает читаемую строку, `__repr__` показывает однозначную отладочную строку.

### Временная шкала и `ScoreView`

Написать `render_timeline(events)`, которая вызывает `describe()` у каждого события без цепочки `isinstance`, и класс `ScoreView`, который лениво обходит только результаты событий сдачи и допускает повторный обход.

```python
def render_timeline(events) -> str:
    lines = []
    for event in events:
        time_text = event.created_at.strftime("%H:%M:%S")
        lines.append(f"[{time_text}] студент {event.student_id}: {event.describe()}")
    return "\n".join(lines)


class ScoreView:
    def __init__(self, journal: CourseJournal) -> None:
        self._journal = journal

    def __iter__(self) -> Iterator[float]:
        for event in self._journal:
            if isinstance(event, SubmissionEvent):
                yield event.score
```

- функция вызывает `describe()` у каждого события и не проверяет его тип. Это полиморфизм: вызов один и тот же, а текст у каждого типа события свой;
- она принимает любой iterable: журнал целиком, срез или генератор;
- благодаря общему интерфейсу новый тип события не требует изменений функции.

- `__iter__` написан как генератор (внутри есть `yield`), поэтому каждый вызов `iter()` создаёт новый генератор, начинающий с начала. Из-за этого повторный обход работает;
- класс является итерируемым объектом, а не итератором: у него нет `__next__`;
- баллы не копируются в список заранее, объект хранит только ссылку на журнал и вычисляет значения по ходу обхода;
- проверка `isinstance(event, SubmissionEvent)` пропускает посещения и комментарии.

### Практическое расширение

Добавить тип `DeadlineEvent`, не изменяя `render_timeline()`, и класс `FilteredJournalView`, который принимает журнал и предикат и лениво показывает только подходящие события. Показать фильтрацию через именованную функцию и `lambda`, а также повторный обход.

```python
class DeadlineEvent(CourseEvent):
    def __init__(self, student_id: str, laboratory_id: str, deadline: str) -> None:
        super().__init__()
        self._student_id = student_id
        self.laboratory_id = laboratory_id
        self.deadline = deadline

    @property
    def student_id(self) -> str:
        return self._student_id

    def describe(self) -> str:
        return f"срок сдачи {self.laboratory_id}: до {self.deadline}"


class FilteredJournalView:
    def __init__(self, journal: CourseJournal, predicate: Callable) -> None:
        self._journal = journal
        self._predicate = predicate

    def __iter__(self) -> Iterator[CourseEvent]:
        for event in self._journal:
            if self._predicate(event):
                yield event
```

- `DeadlineEvent` — ещё один наследник `CourseEvent` со своим `describe()`. Остальной код при этом не меняется: `render_timeline` общается с событиями только через общий интерфейс, поэтому новый тип подходит автоматически;
- `FilteredJournalView` устроен как `ScoreView`: хранит журнал и функцию-условие (предикат), а `__iter__` является генератором. События проверяются по одному в момент обхода, копия журнала не создаётся, повторный обход работает;
- предикат — это функция, принимающая событие и возвращающая `True` или `False`. Передать её можно именованной функцией или `lambda`.

### Демонстрационный сценарий

```python
if __name__ == "__main__":
    # Журнал: 3 студента, 11 событий разных типов
    journal = CourseJournal()
    journal.add(AttendanceEvent("1", "Лекция 1"))
    journal.add(AttendanceEvent("2", "Лекция 1"))
    journal.add(AttendanceEvent("3", "Лекция 1", present=False))
    journal.add(SubmissionEvent(Submission("1", "lab_01", 1, 60)))
    journal.add(SubmissionEvent(Submission("2", "lab_01", 1, 85)))
    journal.add(CommentEvent("1", "Нужно доработать"))
    journal.add(SubmissionEvent(Submission("1", "lab_01", 2, 95)))
    journal.add(SubmissionEvent(Submission("3", "lab_01", 1, 70)))
    journal.add(CommentEvent("3", "Приходите на консультацию"))
    journal.add(AttendanceEvent("2", "Лекция 2"))
    journal.add(DeadlineEvent("1", "lab_02", "20.12.2026"))

    try:
        CourseEvent()
    except TypeError as error:
        print("Ошибка:", error)

    print("\nЖурнал:", len(journal), journal, repr(journal))
    print("Summary:", journal.summary())

    print("\nСобытия студента 1:")
    for event in journal.events_for_student("1"):
        print(" ", event.describe())

    print("\nСобытия типа CommentEvent:")
    for event in journal.events_by_type(CommentEvent):
        print(" ", event.student_id, event.describe())

    print("\nСрез journal[3:7]:")
    for event in journal[3:7]:
        print(" ", event.describe())

    print("\nВременная шкала:")
    print(render_timeline(journal))

    scores = ScoreView(journal)
    print("\nБаллы:", list(scores), list(scores))
    print("max:", max(scores), "min:", min(scores), "sum:", sum(scores))

    # Практическое расширение
    print("\n# Практическое расширение")
    print("DeadlineEvent в шкале без изменения render_timeline:")
    print(render_timeline(journal.events_by_type(DeadlineEvent)))

    def is_comment(event):
        return isinstance(event, CommentEvent)

    comments = FilteredJournalView(journal, is_comment)
    student_two = FilteredJournalView(journal, lambda event: event.student_id == "2")

    print("\nКомментарии (именованная функция):")
    print(render_timeline(comments))
    print("\nСтудент 2 (lambda), первый обход:", len(list(student_two)))
    print("Студент 2 (lambda), второй обход: ", len(list(student_two)))
```

**Вывод:**

```text
Ошибка: Can't instantiate abstract class CourseEvent without an implementation for abstract methods 'describe', 'student_id'

Журнал: 11 Журнал событий курса: 11 шт. CourseJournal(events=11)
Summary: {'total': 11, 'by_type': {'AttendanceEvent': 4, 'SubmissionEvent': 4, 'CommentEvent': 2, 'DeadlineEvent': 1}}

События студента 1:
  занятие «Лекция 1»: присутствует
  сдана работа lab_01, попытка 1, балл 60
  комментарий: Нужно доработать
  сдана работа lab_01, попытка 2, балл 95
  срок сдачи lab_02: до 20.12.2026

События типа CommentEvent:
  1 комментарий: Нужно доработать
  3 комментарий: Приходите на консультацию

Срез journal[3:7]:
  сдана работа lab_01, попытка 1, балл 60
  сдана работа lab_01, попытка 1, балл 85
  комментарий: Нужно доработать
  сдана работа lab_01, попытка 2, балл 95

Временная шкала:
[14:18:34] студент 1: занятие «Лекция 1»: присутствует
[14:18:34] студент 2: занятие «Лекция 1»: присутствует
[14:18:34] студент 3: занятие «Лекция 1»: отсутствует
[14:18:34] студент 1: сдана работа lab_01, попытка 1, балл 60
[14:18:34] студент 2: сдана работа lab_01, попытка 1, балл 85
[14:18:34] студент 1: комментарий: Нужно доработать
[14:18:34] студент 1: сдана работа lab_01, попытка 2, балл 95
[14:18:34] студент 3: сдана работа lab_01, попытка 1, балл 70
[14:18:34] студент 3: комментарий: Приходите на консультацию
[14:18:34] студент 2: занятие «Лекция 2»: присутствует
[14:18:34] студент 1: срок сдачи lab_02: до 20.12.2026

Баллы: [60, 85, 95, 70] [60, 85, 95, 70]
max: 95 min: 60 sum: 310

# Практическое расширение
DeadlineEvent в шкале без изменения render_timeline:
[14:18:34] студент 1: срок сдачи lab_02: до 20.12.2026

Комментарии (именованная функция):
[14:18:34] студент 1: комментарий: Нужно доработать
[14:18:34] студент 3: комментарий: Приходите на консультацию

Студент 2 (lambda), первый обход: 3
Студент 2 (lambda), второй обход:  3
```

- в журнале 11 событий четырёх типов для трёх студентов, у студента 1 две попытки сдачи `lab_01` (баллы 60 и 95);
- выборка по студенту, выборка по типу и срез `journal[3:7]` работают и не изменяют журнал;
- временная шкала содержит события всех типов, включая `DeadlineEvent`, без изменений в `render_timeline`;
- `ScoreView` даёт одинаковый результат при двух обходах, а `max`, `min` и `sum` работают с ним напрямую;
- `FilteredJournalView` фильтрует и через именованную функцию, и через `lambda`, повторный обход возвращает те же 3 события;
- время в квадратных скобках зависит от момента запуска, остальной вывод от него не зависит.

### Сравнение механизмов расширения поведения

| Механизм | Суть | Где использован | Почему |
|---|---|---|---|
| Наследование | отношение «является» | `SubmissionEvent`, `AttendanceEvent`, `CommentEvent` и `DeadlineEvent` наследуют `CourseEvent` | у всех событий общий интерфейс (`student_id`, `describe()`) и общее поле `created_at`; новый тип добавляется без изменения существующего кода |
| Композиция | отношение «содержит» | `CourseJournal` содержит события, `SubmissionEvent` содержит `Submission`, `ScoreView` и `FilteredJournalView` содержат журнал | объект собирается из готовых частей, а не наследует чужое поведение; журнал не является событием, а представление не является журналом |
| Протоколы Python | «умеет вести себя как» | `__len__`, `__iter__`, `__getitem__` у журнала; `__iter__` у `ScoreView` и `FilteredJournalView` | объекты работают со стандартным синтаксисом и функциями: `len()`, `for`, срезы, `max`, `sum`; `render_timeline` принимает любой iterable |

**Пояснение:**
- **наследование** выбрано для событий, потому что они действительно образуют семейство однотипных объектов с общим поведением. Благодаря этому работает полиморфизм: `render_timeline` вызывает `describe()` и не знает конкретных типов;
- **композиция** выбрана там, где одно содержит другое. Наследование журнала от списка или представления от журнала было бы неверным: они не являются версиями друг друга, а используют друг друга;
- **протоколы** позволяют не привязывать код к конкретным классам. Функции достаточно, чтобы объект можно было обойти циклом (утиная типизация), поэтому одна и та же `render_timeline` работает и с журналом, и со срезом, и с генератором.
