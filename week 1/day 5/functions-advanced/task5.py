numbers = [34, 89, 12, 104, 56, 73]
largest_num = reduce(lambda a, b: a if a > b else b, numbers)
print("\n5. Largest number (using reduce):", largest_num)