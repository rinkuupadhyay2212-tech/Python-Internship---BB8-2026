def get_item_at_index(items, index):
    try:
        return items[index]
    except IndexError:
        return None

sample_list = ["apple", "banana", "cherry"]
print("\n2. Safe List Indexing:")
print("   Index 1 ->", get_item_at_index(sample_list, 1))
print("   Index 10 ->", get_item_at_index(sample_list, 10))