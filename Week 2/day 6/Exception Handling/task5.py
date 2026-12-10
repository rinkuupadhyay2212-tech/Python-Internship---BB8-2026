class OutOfRangeError(Exception):
    pass

def get_number_1_to_10():
    while True:
        user_input = input("\n5. Enter a number between 1 and 10: ")
        try:
            num = int(user_input)
            if num < 1 or num > 10:
                raise OutOfRangeError("Number must be between 1 and 10.")
            return num
        except ValueError:
            print("   Invalid input! Please enter a valid integer.")
        except OutOfRangeError as err:
            print("   Range Error:", err)

valid_num = get_number_1_to_10()
print("   Accepted valid number:", valid_num)