class Library:
    def __init__(self):
        self._books = []

    def add_book(self, title):
        self._books.append(title)
        print(f"   Added book: '{title}'")

    def remove_book(self, title):
        if title in self._books:
            self._books.remove(title)
            print(f"   Removed book: '{title}'")
        else:
            print(f"   Book not found: '{title}'")

    def list_books(self):
        return list(self._books)  # Returns a shallow copy so internal list stays protected

library = Library()
print("\n7. Library Operations:")
library.add_book("Clean Code")
library.add_book("Python Crash Course")
library.add_book("Design Patterns")
library.remove_book("Clean Code")

books_view = library.list_books()
books_view.append("External Tampered Book")  # Does not mutate internal _books
print("   Books in Library:", library.list_books())