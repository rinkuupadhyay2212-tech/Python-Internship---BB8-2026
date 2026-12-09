subscribers = {"riya@example.com", "aman@example.com", "sara@example.com", "kabir@example.com"}
customers = {"aman@example.com", "kabir@example.com", "neha@example.com", "arjun@example.com"}

subscribers_only = subscribers.difference(customers)
customers_only_not_subscribed = customers.difference(subscribers)

print("\n4. Subscribers who never purchased:", subscribers_only)
print("   Customers who never subscribed:", customers_only_not_subscribed)