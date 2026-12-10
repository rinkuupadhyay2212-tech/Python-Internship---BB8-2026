def sum_to_n(n):
    if n <= 0:
        return 0
    if n == 1:
        return 1
    return n + sum_to_n(n - 1)

print("\n6. Recursive sum (1 to 10):", sum_to_n(10))