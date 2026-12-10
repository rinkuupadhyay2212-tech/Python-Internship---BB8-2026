url = "https://jsonplaceholder.typicode.com/todos"
response = requests.get(url)

if response.status_code == 200:
    todos = response.json()
    for todo in todos[:5]:
        print(f"ID: {todo['id']} | Title: {todo['title']} | Completed: {todo['completed']}")