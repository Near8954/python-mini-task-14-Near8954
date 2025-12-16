import threading
from typing import List
from threading import Thread
from copy import deepcopy
import random
import time
import functools

stack = []

N = 500

produced = 0

lock = threading.Lock()

Consumer_n = 20


def print_time(func):
    @functools.wraps(func)
    def inner(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        end = time.time()
        print(f"Function {func.__name__} took {end - start} seconds.")
        return result
    return inner


def multiply_matrices(a: List[List[int]], b: List[List[int]]) -> List[List[int]]:
    size = len(a)
    result = [[0] * size for _ in range(size)]
    for i in range(size):
        for j in range(size):
            for k in range(size):
                result[i][j] += a[i][k] * b[k][j]
    return result


def matrix_power(matrix: List[List[int]], times: int) -> List[List[int]]:
    new_matrix = deepcopy(matrix)
    for _ in range(times - 1):
        new_matrix = multiply_matrices(new_matrix, matrix)
    return new_matrix


def producer(stack: List[tuple[int, int, int]]):
    global produced
    for i in range(N):
        lst = [(random.randint(1, 10), random.randint(
            1, 10), random.randint(1, 10)) for _ in range(20)]
        with lock:
            for item in lst:
                stack.append(item)
                print(f"Produced: {item}")
        produced += 1


def consumer(stack: List[tuple[int, int, int]]):
    global produced, N
    while stack or produced < N:
        if len(stack) == 0:
            continue
        with lock:
            if len(stack) == 0:
                continue
            item = stack.pop()
        matrix = [[item[1] ** (i+j) for i in range(item[0])]
                  for j in range(item[0])]
        result = matrix_power(matrix, item[2])
        sum_result = sum(sum(row) for row in result)
        with lock:
            print(f"Consumed: {item} -> Sum: {sum_result}")


@print_time
def run_program():
    producer_thread = Thread(target=producer, args=(stack,))
    consumers = [Thread(target=consumer, args=(stack,))
                 for _ in range(Consumer_n)]

    producer_thread.start()
    for consumer_thread in consumers:
        consumer_thread.start()

    producer_thread.join()
    for consumer_thread in consumers:
        consumer_thread.join()


if __name__ == "__main__":
    run_program()
