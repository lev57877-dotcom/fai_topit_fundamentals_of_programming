# Отчёт по лабораторной работе № 5. CourseTracker

## 1. Цель работы

Объединить основные механизмы Python в одном консольном приложении для управления учебным курсом: модели, коллекции, алгоритмы, итераторы, исключения, работу с файлами, тестирование и организацию проекта.

## 2. Диаграмма классов

```mermaid
classDiagram
    class Student {
        +str student_id
        +str full_name
        +str group
        +datetime registered_at
        +bool is_active
    }
    class Laboratory {
        +str laboratory_id
        +str title
        +str description
        +float max_score
        +date due_date
        +set tags
    }
    class Submission {
        +str student_id
        +str laboratory_id
        +int attempt
        +float score
        +datetime submitted_at
        +str comment
        +str status
    }
    class Course {
        +dict students
        +dict laboratories
        +list submissions
        +add_student()
        +add_laboratory()
        +submit()
        +get_student_statistics()
        +get_lab_statistics()
        +get_rating()
        +create_snapshot()
        +undo()
    }
    class SubmissionHistory {
        +__iter__()
    }
    class SubmissionIterator {
        +__iter__()
        +__next__()
    }
    class CourseTrackerCLI {
        +Course course
        +run()
    }
    CourseTrackerCLI --> Course
    Course o-- Student
    Course o-- Laboratory
    Course o-- Submission
    Submission ..> Student : student_id
    Submission ..> Laboratory : laboratory_id
    Course ..> SubmissionHistory : создаёт
    SubmissionHistory ..> SubmissionIterator : создаёт
```

## 3. Диаграмма зависимостей модулей

Стрелка означает «импортирует».

```mermaid
flowchart TD
    main[__main__] --> cli
    main --> logging_setup
    main --> exceptions
    cli --> storage
    cli --> import_export
    cli --> transactions
    cli --> memory
    cli --> models
    cli --> exceptions
    import_export --> storage
    import_export --> models
    import_export --> decorators
    import_export --> exceptions
    storage --> course
    storage --> models
    storage --> decorators
    storage --> exceptions
    course --> models
    course --> iterators
    course --> decorators
    course --> exceptions
    models --> exceptions
```

Циклических зависимостей нет. Прикладная логика не импортирует консольный интерфейс, поэтому тестируется отдельно от него.

## 4. Обоснование коллекций

| Коллекция | Где используется | Почему выбрана |
|---|---|---|
| `dict` | `students`, `laboratories` | поиск по идентификатору в среднем за O(1), ключи уникальны |
| `list` | `submissions` | сохраняет порядок попыток, добавление в конец за амортизированное O(1) |
| `set` | теги, проверка статуса и колонок CSV | уникальность значений, проверка принадлежности в среднем за O(1) |
| `list` как стек | история `undo` | `append` и `pop` работают с концом списка за O(1) |
| `tuple` | ключ сортировки по группе и имени, пара «место, статистика» | неизменяемый набор связанных значений |

## 5. Алгоритмы

Обозначения: S - число студентов, L — число лабораторных, M — число попыток.

### 5.1. Регистрация попытки

```text
SUBMIT(course, student_id, lab_id, score, comment)
 1  if student_id ∉ course.students
 2      error "Студент не найден"
 3  if course.students[student_id].is_active = FALSE
 4      error "Студент неактивен"
 5  if lab_id ∉ course.laboratories
 6      error "Лабораторная работа не найдена"
 7  count ← 0
 8  for each s in course.submissions
 9      if s.student_id = student_id and s.laboratory_id = lab_id
10          count ← count + 1
11  max ← course.laboratories[lab_id].max_score
12  if score < 0 or score > max
13      error "Недопустимый результат"
14  new ← Submission(student_id, lab_id, count + 1, score, comment)
15  APPEND(course.submissions, new)
16  return new
```

**Сложность.** Проверки занимают O(1) в среднем, цикл в строках 8–10 - O(M). Итого по времени **O(M)**. В псевдокоде нужна только O(1) дополнительной памяти. В реализации прежние попытки собираются во временный список, поэтому расход O(k), где k - их число.

В консоли команда выполняется внутри транзакции, которая копирует всё состояние. С учётом этого одна команда требует O(S + L + M) времени и памяти.

### 5.2. Построение рейтинга

```text
GET-RATING(course, n)
 1  if n ≤ 0
 2      error "Количество должно быть положительным"
 3  results ← пустой список
 4  for each student_id in course.students
 5      APPEND(results, GET-STATISTICS(course, student_id))
 6  SORT(results) по average по убыванию
 7  rating ← пустой список
 8  place ← 0
 9  previous ← NIL
10  for each r in results
11      if ROUND(r.average, 6) ≠ previous
12          place ← place + 1
13          previous ← ROUND(r.average, 6)
14      if place > n
15          break
16      APPEND(rating, (place, r))
17  return rating
```

**Сложность.** `GET-STATISTICS` для одного студента работает за O(M + L), для всех - O(S · (M + L)). Сортировка - O(S log S). Итого по времени **O(S · (M + L) + S log S)**, по памяти - **O(S · L + M)**.

Алгоритм можно ускорить: один раз сгруппировать попытки по студентам, тогда время составит O(M + S · L + S log S).

## 6. Текущее состояние и снимок

Снимок создаётся через `deepcopy`, поэтому у него собственные словари, список и объекты.

```mermaid
flowchart LR
    subgraph current[Текущее состояние]
        C[Course] --> D1[students: dict]
        C --> L1[submissions: list]
        D1 --> A1[Student s001]
        L1 --> P1[Submission 1]
    end
    subgraph snap[Снимок]
        X[snapshot: dict] --> D2[students: dict]
        X --> L2[submissions: list]
        D2 --> A2[копия Student s001]
        L2 --> P2[копия Submission 1]
    end
```

Словарь `laboratories` копируется так же. Изменение `Student s001` в курсе не меняет его копию в снимке. При восстановлении снимок копируется ещё раз, чтобы его можно было использовать повторно. Поверхностная копия не подошла бы: внутренние объекты остались бы общими.

## 7. Сравнение памяти списка и генератора

Замерен дополнительный пик памяти (`tracemalloc`) при обходе строк отчёта. Python 3.13, Linux; на другой системе числа будут отличаться.

| Число строк | Список, байт | Генератор, байт |
|---:|---:|---:|
| 100 | 19 028 | 912 |
| 1 000 | 190 798 | 950 |
| 10 000 | 1 923 120 | 956 |
| 100 000 | 19 378 930 | 962 |

Память списка растёт пропорционально числу строк, O(n). Генератор хранит только своё состояние и одну строку, поэтому расход почти постоянен, O(1). Недостаток генератора: он проходится только один раз и не даёт доступа по индексу.

Замеры получены на синтетических строках (команда `memory profile`). Команда `memory` сравнивает отчёт по реальным данным курса: при малом числе студентов разница невелика.

## 8. Иерархия исключений

```mermaid
classDiagram
    Exception <|-- CourseTrackerError
    CourseTrackerError <|-- ValidationError
    CourseTrackerError <|-- StorageError
```

- `CourseTrackerError` - общий предок ошибок приложения;
- `ValidationError` - нарушен инвариант или объект не найден;
- `StorageError` - файл состояния повреждён или имеет неверную структуру.

Консольный цикл перехватывает `CourseTrackerError`, ошибки разбора значений (`ValueError`, `TypeError`, `csv.Error`) и ошибки файлов (`OSError`), выводит сообщение и продолжает работу. Если файл состояния повреждён, приложение не запускается и не перезаписывает его.

## 9. Атомарное сохранение и транзакция

### Атомарное сохранение

1. Данные пишутся во временный файл `course.json.tmp` в той же папке.
2. Вызываются `flush` и `os.fsync`, чтобы данные попали на диск.
3. `os.replace` одной операцией заменяет основной файл временным.
4. Если возникла ошибка, блок `finally` удаляет временный файл, а основной остаётся прежним.

Так же выполняется экспорт.

### Транзакция

```python
@contextmanager
def transaction(course):
    snapshot = course._capture_state()

    try:
        yield course
    except Exception:
        course._restore_state(snapshot)
        raise
    else:
        if course._capture_state() != snapshot:
            course._undo_stack.append(snapshot)
```

При ошибке состояние восстанавливается, а исключение передаётся дальше. При успехе снимок попадает в стек `undo`, только если состояние действительно изменилось. Импорт выполняется в одной транзакции и отменяется целиком.

## 10. Тестовые сценарии

Всего 35 тестов, запуск: `python -m pytest -v`. На момент составления отчёта все проходят.

| № | Сценарий | Ожидаемый результат |
|---:|---|---|
| 1 | Создание студента | поля заполнены, студент активен |
| 2 | Пустой идентификатор или имя | `ValidationError` |
| 3 | Повторная регистрация идентификатора | `ValidationError` |
| 4 | Создание лабораторной работы | поля и теги сохранены |
| 5 | Балл вне диапазона, номер попытки 0 | `ValidationError` |
| 6 | Несколько попыток | номера 1 и 2, выбирается лучший балл |
| 7 | Средний балл по двум работам | среднее лучших результатов |
| 8 | Несданные работы | возвращается список идентификаторов |
| 9 | Максимум работы больше 100 | 150 из 200 принимается |
| 10 | Равные результаты в рейтинге | оба студента на первом месте |
| 11 | Повторный обход истории | одинаковый результат |
| 12 | Генераторы попыток | отбираются нужные записи |
| 13 | Специальные методы курса | работают `len`, `in`, `for` |
| 14 | Сохранение и загрузка, отсутствующий файл | данные совпадают или создаётся пустой курс |
| 15 | Повреждённый файл | `StorageError` |
| 16 | Независимость и восстановление снимка | снимок не меняется вместе с курсом |
| 17 | Ошибка внутри транзакции | изменения отменены |
| 18 | `undo` с историей и без неё | откат или `ValidationError` |
| 19 | Импорт с ошибочными строками | верные строки приняты, по остальным есть причины |

## 11. Найденные и исправленные дефекты

### Дефект 1. Ограничение в 100 баллов для любой работы

- **Проявление:** для работы с максимумом 200 баллов попытка на 150 отклонялась.
- **Причина:** в `Submission` верхняя граница 100 была записана константой.
- **Исправление:** максимум передаётся в модель через `InitVar max_score` из лабораторной работы, в том числе при загрузке из файла.
- **Проверка:** `test_score_limit_depends_on_laboratory`.

### Дефект 2. Потеря лидеров с равным результатом

- **Проявление:** при двух студентах с результатом 87.50 команда `top 1` показывала только одного.
- **Причина:** отсортированный список обрезался срезом `results[:count]`.
- **Исправление:** `top N` выбирает первые N мест, равные результаты делят место.
- **Проверка:** `test_rating_keeps_equal_leaders`.

## 12. Вывод: применение тем курса

| Тема | Где применена |
|---|---|
| Типы данных и коллекции | `dict`, `list`, `set`, `tuple` в `course.py` и `models.py` |
| Ссылочная модель и копирование | `deepcopy` в снимках и `undo` |
| Функции и алгоритмы | поиск, сортировка, статистика, рейтинг |
| Итераторы и генераторы | `SubmissionIterator`, `iter_report_rows`, чтение CSV |
| Объектная модель | dataclass-модели, `Course`, специальные методы |
| Декораторы | `log_operation` |
| Контекстные менеджеры | `transaction`, работа с файлами через `with` |
| Исключения | собственная иерархия, обработка в CLI |
| Файлы | JSON, CSV, атомарная запись |
| Тестирование и организация проекта | pytest, пакет из отдельных модулей, документация |

В результате получено многофайловое приложение, в котором интерфейс отделён от прикладной логики и хранения данных. Основные направления развития: редактирование и удаление записей, индекс попыток по студентам и ограничение истории `undo`.
