nums = [45, 12, 89, 34, 89, 67, 23]
largest = float('-inf')
second_largest = float('-inf')

for n in nums:
    if n > largest:
        second_largest = largest
        largest = n
    elif n > second_largest and n != largest:
        second_largest = n

print("\n6. Second largest number:", second_largest)