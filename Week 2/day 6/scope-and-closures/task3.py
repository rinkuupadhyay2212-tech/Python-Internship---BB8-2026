def make_counter(start):
    count = start

    def increment():
        nonlocal count
        count += 1
        return count

    return increment

counter_a = make_counter(0)
counter_b = make_counter(50)

# Call counter_a 3 times and counter_b 2 times
counter_a()
counter_a()
last_a = counter_a()

counter_b()
last_b = counter_b()

print("\n3. Independent Counters:")
print("   Counter A (called 3 times from 0):", last_a)
print("   Counter B (called 2 times from 50):", last_b)