with open(story_file, "r", encoding="utf-8") as file:
    full_text = file.read()
    words = full_text.split()
    word_count = len(words)

print(f"\n5. Total word count in 'my_story.txt': {word_count}")