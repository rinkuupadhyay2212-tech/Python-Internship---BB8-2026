class Timer:
    def __enter__(self):
        self.start = time.perf_counter()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.end = time.perf_counter()
        elapsed = self.end - self.start
        print(f"\n7. Timer Context Manager: Elapsed time = {elapsed:.6f} seconds")
        return False

with Timer():
    total = 0
    for _ in range(1_000_000):
        total += 1