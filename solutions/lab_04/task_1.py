values = [10, 20, 30]
iterator = iter(values)

print(iterator is values)
print(iter(iterator) is iterator)
print(next(iterator))
print(next(iterator))
print(next(iterator))
# print(next(iterator))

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

# тесты
if __name__ == "__main__":
    print(consume([1, 2, 3]))
    print(consume((1, 2, 3)))
    print(consume("abc"))
    print(consume(range(5)))

    it = iter([1, 2, 3, 4, 5])
    next(it)
    next(it)
    print(consume(it))

    # Повторный обход списка и итератора
    values = [1, 2, 3]
    print(consume(values))
    print(consume(values))

    it = iter(values)
    print(consume(it))
    print(consume(it))

# Практическое расширение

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



if __name__ == "__main__":
    print(list(my_enumerate("aab")))
    print(list(my_enumerate([[1], [2]], 1)))
    print(list(my_zip([1, 2, 3], "ab")))


