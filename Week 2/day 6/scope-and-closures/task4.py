def process_task():
    status = "pending"

    def finish_task():
        nonlocal status
        status = "completed"

    finish_task()
    print("\n4. Final status after inner call:", status)

process_task()