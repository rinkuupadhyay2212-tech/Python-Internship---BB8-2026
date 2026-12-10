call_count = 0

def track_calls():
    global call_count
    call_count += 1
    return call_count

track_calls()
track_calls()
track_calls()
track_calls()
print("1. Total calls made:", call_count)