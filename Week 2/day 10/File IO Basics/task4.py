if not input_file.exists():
    with open(input_file, "w", encoding="utf-8") as sample_in:
        sample_in.write("Sample input line 1.\nSample input line 2 for copying.\n")

with open(input_file, "r", encoding="utf-8") as src:
    content_to_copy = src.read()

with open(copy_file, "w", encoding="utf-8") as dst:
    dst.write(content_to_copy)
    print("\n4. Copied contents from 'input.txt' to 'copy.txt'.")