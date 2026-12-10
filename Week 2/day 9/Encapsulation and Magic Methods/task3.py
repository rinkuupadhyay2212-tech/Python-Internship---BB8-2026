class Inventory:
    def __init__(self, items=None):
        self._items = list(items) if items is not None else []

    def add_item(self, item):
        self._items.append(item)

    def __len__(self):
        return len(self._items)

    def __getitem__(self, index):
        return self._items[index]

inv = Inventory(["Laptop", "Mouse", "Keyboard", "Monitor"])
print("\n3. Inventory (__len__ & __getitem__):")
print("   Total items (len):", len(inv))
print("   First item (inv[0]):", inv[0])
print("   Third item (inv[2]):", inv[2])