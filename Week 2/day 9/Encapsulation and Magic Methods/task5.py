class Stack:
    def __init__(self):
        self.__items = []

    def push(self, item):
        self.__items.append(item)

    def pop(self):
        if not self.__items:
            raise IndexError("Cannot pop from an empty stack.")
        return self.__items.pop()

    def __str__(self):
        return "Stack (bottom -> top): " + str(self.__items)

stack = Stack()
stack.push(10)
stack.push(20)
stack.push(30)
print("\n5. Stack (__str__, push, pop):")
print("  ", stack)
print("   Popped:", stack.pop())
print("  ", stack)