def timer(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.perf_counter()
        result = func(*args, **kwargs)
        end_time = time.perf_counter()
        print(f"\n7. '{func.__name__}' took {end_time - start_time:.6f} seconds")
        return result
    return wrapper

@timer
def sum_one_to_million():
    return sum(range(1, 1000001))

million_sum = sum_one_to_million()
print("   Sum from 1 to 1,000,000:", million_sum)