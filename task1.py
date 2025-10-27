import random
from collections import OrderedDict
import time

# ---------------------------Функції без кешування-----------------------------#


def range_sum_no_cache(array, left, right):
    total = sum(array[left : right + 1])
    return total


def update_no_cache(array, index, value):
    array[index] = value
    return array


# ---------------------------Функції з кешуванням-----------------------------#


class LRUCache:
    def __init__(self, capacity=1000):
        self.capacity = capacity
        self.ordered_dict = OrderedDict()
        self.hits = 0
        self.misses = 0

    def get(self, key):
        if key not in self.ordered_dict:
            self.misses += 1
            return -1
        self.hits += 1
        self.ordered_dict.move_to_end(key)
        return self.ordered_dict[key]

    def put(self, key, value):
        if key in self.ordered_dict:
            self.ordered_dict.move_to_end(key)
        self.ordered_dict[key] = value
        if len(self.ordered_dict) > self.capacity:
            self.ordered_dict.popitem(last=False)

    def invalidate_cache(self, index: int) -> None:
        to_delete = []
        for L, R in self.ordered_dict.keys():
            if L <= index <= R:
                to_delete.append((L, R))
        for key in to_delete:
            del self.ordered_dict[key]


def range_sum_with_cache(array, left: int, right: int, cache: LRUCache) -> int:
    key = (left, right)
    cached = cache.get(key)
    if cached != -1:
        return cached
    s = sum(array[left : right + 1])
    cache.put(key, s)
    return s


def update_with_cache(array, index: int, value: int, cache: LRUCache) -> None:
    array[index] = value
    cache.invalidate_cache(index)


# ------------------------------Генерація запитів--------------------------------#
def make_queries(n, q, hot_pool=30, p_hot=0.95, p_update=0.03):
    hot = [
        (random.randint(0, n // 2), random.randint(n // 2, n - 1))
        for _ in range(hot_pool)
    ]
    queries = []
    for _ in range(q):
        if random.random() < p_update:  # ~3% запитів — Update
            idx = random.randint(0, n - 1)
            val = random.randint(1, 100)
            queries.append(("Update", idx, val))
        else:  # ~97% — Range
            if random.random() < p_hot:  # 95% — «гарячі» діапазони
                left, right = random.choice(hot)
            else:  # 5% — випадкові діапазони
                left = random.randint(0, n - 1)
                right = random.randint(left, n - 1)
            queries.append(("Range", left, right))
    return queries


# ----------------------------------Виконання запитів-----------------------------------#


if __name__ == "__main__":
    n = 100000
    q = 50000
    k = 1000

    array = [random.randint(1, 100000) for _ in range(n)]
    queries = make_queries(n, q)

    print("Початок виконання запитів...")
    # Виконання без кешування
    start_time_no_cache = time.time()
    for query in queries:
        if query[0] == "Range":
            _, left, right = query
            range_sum_no_cache(array, left, right)
        else:
            _, index, value = query
            update_no_cache(array, index, value)
    end_time_no_cache = time.time()
    result_no_cache = end_time_no_cache - start_time_no_cache
    print(f"Час виконання без кешування: {result_no_cache.__format__('.2f')} секунд")

    # Виконання з кешуванням
    cache = LRUCache(capacity=k)
    start_time_cache = time.time()
    for query in queries:
        if query[0] == "Range":
            _, left, right = query
            range_sum_with_cache(array, left, right, cache)
        else:
            _, index, value = query
            update_with_cache(array, index, value, cache)
    end_time_cache = time.time()
    result_cache = end_time_cache - start_time_cache
    print(f"Час виконання з кешуванням: {result_cache.__format__('.2f')} секунд")

    if result_cache != 0:
        cache_speed = result_no_cache / result_cache
    else:
        cache_speed = 0

    print(f"Прискорення за рахунок кешування: {cache_speed:.2f} разів")
