print("\n2. Reading 'my_story.txt' line by line:")
with open(story_file, "r", encoding="utf-8") as file:
    for index, line in enumerate(file, start=1):
        clean_line = line.rstrip("\n")
        print(f"   Line {index}: {clean_line} | Length: {len(clean_line)} chars")