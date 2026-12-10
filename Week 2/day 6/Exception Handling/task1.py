def safe_division(a, b):
    try:
        return a / b
    except ZeroDivisionError:
        print("   Error: Cannot divide by zero.")
        return None
    except TypeError:
        print("   Error: Both arguments must be numeric values.")
        return None

print("1. Safe Division:")
print("   10 / 2 ->", safe_division(10, 2))
print("   10 / 0 ->", safe_division(10, 0))
print("   10 / 'a' ->", safe_division(10, "a"))