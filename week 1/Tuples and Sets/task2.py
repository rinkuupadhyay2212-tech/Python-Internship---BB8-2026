product = ("Wireless Mouse", 799, 15)
print("\n2. Original Product Tuple:", product)

try:
    product[1] = 899  # Tuples are immutable, so direct assignment raises TypeError
except TypeError as err:
    print("   Direct change error (TypeError):", err)

updated_product = (product[0], 899, product[2])
print("   Updated Product Tuple:", updated_product)