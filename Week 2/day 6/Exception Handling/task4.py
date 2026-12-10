def read_file_safely(filename):
    try:
        with open(filename, "r", encoding="utf-8") as file:
            return file.read()
    except FileNotFoundError:
        return "File not found"

print("\n4. Safe File Read:")
print("   Missing file ->", read_file_safely("non_existent_file_123.txt"))