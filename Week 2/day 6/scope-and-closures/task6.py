def make_validator(min_value):
    def validate(number):
        return number >= min_value

    return validate

min_18 = make_validator(18)
min_100 = make_validator(100)

print("\n6. Validators Test:")
print("   min_18(20):", min_18(20))
print("   min_18(15):", min_18(15))
print("   min_100(120):", min_100(120))
print("   min_100(85):", min_100(85))