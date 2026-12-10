def require_positive(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        all_values = list(args) + list(kwargs.values())
        if any(not isinstance(val, (int, float)) or isinstance(val, bool) or val <= 0 for val in all_values):
            print("   Error: All arguments must be positive numbers (> 0).")
            return None
        return func(*args, **kwargs)
    return wrapper

@require_positive
def calculate_rectangle_area(length, width):
    return length * width

print("\n8. require_positive test:")
print("   Valid (5, 4) -> Area:", calculate_rectangle_area(5, 4))
print("   Invalid (-2, 4) ->", calculate_rectangle_area(-2, 4))