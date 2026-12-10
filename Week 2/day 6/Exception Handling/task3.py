class InvalidAgeError(Exception):
    pass

def register_user(age):
    if age < 0 or age > 120:
        raise InvalidAgeError(f"Invalid age ({age}): Age must be between 0 and 120.")
    return f"User registered successfully with age {age}."

print("\n3. Register User Validation:")
try:
    print("  ", register_user(22))
    print("  ", register_user(150))
except InvalidAgeError as err:
    print("   Custom Exception Caught:", err)