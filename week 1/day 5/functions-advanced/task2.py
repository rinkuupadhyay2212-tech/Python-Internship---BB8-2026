def apply_discount(price, percent=10):
    discounted_price = price - (price * percent / 100)
    return discounted_price

print("\n2. Discounted Prices:")
print("   Default (10%):", apply_discount(1000))
print("   Keyword (25%):", apply_discount(1000, percent=25))