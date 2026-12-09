todo_list = []

def add_task(task):
    todo_list.append(task)
    print(f"   Added: '{task}'")

def remove_task(task):
    if task in todo_list:
        todo_list.remove(task)
        print(f"   Removed: '{task}'")
    else:
        print(f"   Task not found: '{task}'")

def show_tasks():
    print("   Current To-Do List:", todo_list)

print("\n8. To-Do List Manager:")
add_task("Complete Day 3 Python tasks")
add_task("Push code to GitHub")
add_task("Revise list comprehensions")
add_task("Practice tuples and sets")
add_task("Submit internship form")
show_tasks()

remove_task("Revise list comprehensions")
remove_task("Submit internship form")
show_tasks()