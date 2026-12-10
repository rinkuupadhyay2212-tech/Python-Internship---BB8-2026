class Counter:
    total_created = 0

    def __init__(self):
        Counter.total_created += 1

    @classmethod
    def get_total_count(cls):
        return cls.total_created

counters = [Counter() for _ in range(5)]
print("\n2. Total Counter objects created:", Counter.get_total_count())