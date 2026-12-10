with open(story_file, "a", encoding="utf-8") as file:
    file.write("Date: 2026-07-22\n")

print("\n3. Appended date '2026-07-22' to 'my_story.txt'. Updated content:")
with open(story_file, "r", encoding="utf-8") as file:
    print(file.read().strip())